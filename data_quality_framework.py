import sqlite3
import os
from datetime import datetime

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


class DataQualityFramework:
    def __init__(self, db_path="employees.db"):
        self.db_path = db_path
        self.metrics = {}
        self.alerts = []
        self.data = None

    def load_data(self):
        """Загрузка данных из SQLite."""
        with sqlite3.connect(self.db_path) as connection:
            self.data = pd.read_sql_query(
                "SELECT * FROM employees", connection
            )
        return self.data

    def check_completeness(self):
        """Проверка заполненности столбцов."""
        if self.data is None:
            self.load_data()

        results = {}

        for column in self.data.columns:
            missing = int(self.data[column].isna().sum())
            total = len(self.data)
            completeness = (
                (total - missing) / total * 100 if total else 0
            )

            status = "PASS" if completeness >= 95 else "FAIL"

            results[column] = {
                "completeness": round(completeness, 2),
                "missing": missing,
                "status": status
            }

            if status == "FAIL":
                self.alerts.append(
                    f"Низкая заполненность столбца {column}: "
                    f"{completeness:.2f}%"
                )

        self.metrics["completeness"] = results
        return results

    def check_accuracy(self):
        """Проверка корректности значений."""
        if self.data is None:
            self.load_data()

        checks = {
            "age": self.data["age"].between(18, 70),
            "salary": self.data["salary"] > 0,
            "department": self.data["department"].isin(
                ["IT", "HR", "Finance"]
            )
        }

        results = {}

        for column, valid_rows in checks.items():
            accuracy = (
                valid_rows.sum() / len(self.data) * 100
                if len(self.data) else 0
            )

            status = "PASS" if accuracy >= 98 else "FAIL"

            results[column] = {
                "accuracy": round(accuracy, 2),
                "status": status
            }

            if status == "FAIL":
                self.alerts.append(
                    f"Ошибка точности данных в столбце {column}: "
                    f"{accuracy:.2f}%"
                )

        self.metrics["accuracy"] = results
        return results

    def check_consistency(self):
        """Проверка согласованности данных."""
        if self.data is None:
            self.load_data()

        experience_errors = int(
            (self.data["experience_years"] < 0).sum()
        )

        expected_categories = pd.Series(
            index=self.data.index,
            dtype="object"
        )

        expected_categories[self.data["salary"] < 50000] = "Низкая"

        expected_categories[
            (self.data["salary"] >= 50000)
            & (self.data["salary"] < 60000)
        ] = "Средняя"

        expected_categories[self.data["salary"] >= 60000] = "Высокая"

        category_errors = int(
            (self.data["salary_category"] != expected_categories).sum()
        )

        results = {
            "experience_errors": experience_errors,
            "salary_category_errors": category_errors,
            "status": (
                "PASS"
                if experience_errors == 0 and category_errors == 0
                else "FAIL"
            )
        }

        if results["status"] == "FAIL":
            self.alerts.append(
                "Обнаружены несогласованные данные: "
                f"опыт — {experience_errors}, "
                f"категория зарплаты — {category_errors}"
            )

        self.metrics["consistency"] = results
        return results

    def detect_data_drift(self, reference_data=None):
        """Обнаружение изменений в распределении данных."""
        if self.data is None:
            self.load_data()

        if reference_data is None:
            reference_data = self.data.copy()

        results = {}

        for column, threshold in [
            ("age", 5),
            ("salary", 10000)
        ]:
            current_mean = float(self.data[column].mean())
            reference_mean = float(reference_data[column].mean())
            difference = abs(current_mean - reference_mean)

            status = "PASS" if difference < threshold else "FAIL"

            results[column] = {
                "current_mean": round(current_mean, 2),
                "reference_mean": round(reference_mean, 2),
                "difference": round(difference, 2),
                "status": status
            }

            if status == "FAIL":
                self.alerts.append(
                    f"Обнаружен дрейф данных в столбце {column}"
                )

        current_distribution = (
            self.data["department"].value_counts(normalize=True)
        )
        reference_distribution = (
            reference_data["department"].value_counts(normalize=True)
        )

        departments = set(current_distribution.index) | set(
            reference_distribution.index
        )

        distribution_difference = sum(
            abs(
                current_distribution.get(department, 0)
                - reference_distribution.get(department, 0)
            )
            for department in departments
        )

        status = (
            "PASS" if distribution_difference < 0.3 else "FAIL"
        )

        results["department_distribution"] = {
            "difference": round(float(distribution_difference), 4),
            "status": status
        }

        if status == "FAIL":
            self.alerts.append(
                "Обнаружен дрейф распределения отделов"
            )

        self.metrics["drift"] = results
        return results

    def generate_report(self):
        """Формирование общего отчёта."""
        self.alerts = []

        self.check_completeness()
        self.check_accuracy()
        self.check_consistency()
        self.detect_data_drift()

        statuses = []

        for result in self.metrics["completeness"].values():
            statuses.append(result["status"])

        for result in self.metrics["accuracy"].values():
            statuses.append(result["status"])

        statuses.append(self.metrics["consistency"]["status"])

        for result in self.metrics["drift"].values():
            statuses.append(result["status"])

        total_checks = len(statuses)
        passed_checks = statuses.count("PASS")
        failed_checks = statuses.count("FAIL")

        overall_score = (
            passed_checks / total_checks * 100
            if total_checks else 0
        )

        return {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "overall_score": round(overall_score, 2),
            "total_checks": total_checks,
            "passed_checks": passed_checks,
            "failed_checks": failed_checks,
            "alerts": self.alerts.copy(),
            "metrics": self.metrics.copy()
        }

    def create_visualizations(self):
        """Создание графиков качества данных."""
        if self.data is None:
            self.load_data()

        if "completeness" not in self.metrics:
            self.check_completeness()

        os.makedirs("static", exist_ok=True)

        # График заполненности столбцов
        completeness = self.metrics["completeness"]

        columns = list(completeness.keys())
        values = [
            completeness[column]["completeness"]
            for column in columns
        ]

        plt.figure(figsize=(10, 5))
        plt.bar(columns, values)
        plt.title("Полнота данных по столбцам")
        plt.ylabel("Заполненность, %")
        plt.ylim(0, 105)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("static/completeness.png")
        plt.close()

        # Распределение возраста
        plt.figure(figsize=(8, 5))
        plt.hist(self.data["age"], bins=10, edgecolor="black")
        plt.title("Распределение возраста сотрудников")
        plt.xlabel("Возраст")
        plt.ylabel("Количество сотрудников")
        plt.tight_layout()
        plt.savefig("static/age_distribution.png")
        plt.close()

        # Средняя зарплата по отделам
        salary_by_department = (
            self.data.groupby("department")["salary"].mean()
        )

        plt.figure(figsize=(8, 5))
        plt.bar(
            salary_by_department.index,
            salary_by_department.values
        )
        plt.title("Средняя зарплата по отделам")
        plt.xlabel("Отдел")
        plt.ylabel("Средняя зарплата")
        plt.tight_layout()
        plt.savefig("static/salary_by_department.png")
        plt.close()

        print("Графики сохранены в папке static/")


if __name__ == "__main__":
    framework = DataQualityFramework()
    report = framework.generate_report()

    print("\n=== ОТЧЁТ О КАЧЕСТВЕ ДАННЫХ ===")
    print(f"Дата: {report['timestamp']}")
    print(f"Общая оценка: {report['overall_score']}%")
    print(f"Всего проверок: {report['total_checks']}")
    print(f"Успешных: {report['passed_checks']}")
    print(f"Неуспешных: {report['failed_checks']}")

    print("\n=== УВЕДОМЛЕНИЯ ===")
    if report["alerts"]:
        for alert in report["alerts"]:
            print("ВНИМАНИЕ:", alert)
    else:
        print("Проблем с качеством данных не обнаружено.")

    framework.create_visualizations()
