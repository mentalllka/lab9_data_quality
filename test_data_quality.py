
import os
import pytest

from data_quality_framework import DataQualityFramework


class TestDataQualityFramework:

    @pytest.fixture(autouse=True)
    def setup(self):
        self.framework = DataQualityFramework(db_path="employees.db")
        self.data = self.framework.load_data()

    def test_data_loading(self):
        """Проверка загрузки данных из SQLite."""
        assert self.data is not None
        assert len(self.data) > 0
        assert "name" in self.data.columns
        assert "age" in self.data.columns
        assert "salary" in self.data.columns
        assert "department" in self.data.columns

    def test_completeness_check(self):
        """Проверка полноты данных."""
        results = self.framework.check_completeness()

        assert len(results) > 0

        for column, result in results.items():
            assert 0 <= result["completeness"] <= 100
            assert result["missing"] >= 0
            assert result["status"] in ["PASS", "FAIL"]

    def test_accuracy_check(self):
        """Проверка точности данных."""
        results = self.framework.check_accuracy()

        assert "age" in results
        assert "salary" in results
        assert "department" in results

        for result in results.values():
            assert 0 <= result["accuracy"] <= 100
            assert result["status"] in ["PASS", "FAIL"]

    def test_consistency_check(self):
        """Проверка согласованности данных."""
        results = self.framework.check_consistency()

        assert "experience_errors" in results
        assert "salary_category_errors" in results
        assert results["experience_errors"] >= 0
        assert results["salary_category_errors"] >= 0
        assert results["status"] in ["PASS", "FAIL"]

    def test_drift_detection(self):
        """Проверка обнаружения дрейфа данных."""
        results = self.framework.detect_data_drift()

        assert "age" in results
        assert "salary" in results
        assert "department_distribution" in results

        for result in results.values():
            assert result["status"] in ["PASS", "FAIL"]

    def test_report_generation(self):
        """Проверка формирования общего отчёта."""
        report = self.framework.generate_report()

        assert "timestamp" in report
        assert "overall_score" in report
        assert "total_checks" in report
        assert "passed_checks" in report
        assert "failed_checks" in report
        assert "alerts" in report
        assert "metrics" in report

        assert 0 <= report["overall_score"] <= 100
        assert report["total_checks"] > 0
        assert (
            report["passed_checks"] + report["failed_checks"]
            == report["total_checks"]
        )

    def test_visualizations_creation(self):
        """Проверка создания графиков."""
        self.framework.generate_report()
        self.framework.create_visualizations()

        expected_files = [
            "static/completeness.png",
            "static/age_distribution.png",
            "static/salary_by_department.png"
        ]

        for file_path in expected_files:
            assert os.path.exists(file_path)
            assert os.path.getsize(file_path) > 0


if __name__ == "__main__":
    pytest.main(["-v", __file__])
