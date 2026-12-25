import sqlite3
from pathlib import Path

import pandas as pd


class ETLPipeline:
    """Простой ETL-пайплайн: Extract, Transform, Load."""

    def __init__(self):
        self.raw_data = None
        self.transformed_data = None

    def extract(self, file_path):
        """Извлекаем исходные данные из CSV."""
        print("🔍 Извлекаем данные...")
        self.raw_data = pd.read_csv(file_path)
        return self.raw_data

    def transform(self):
        """Преобразуем и очищаем данные."""
        if self.raw_data is None:
            raise ValueError("Сначала необходимо выполнить extract().")

        print("🔄 Преобразуем данные...")
        self.transformed_data = self.raw_data.copy()
        self.transformed_data["experience_years"] = (
            2024 - pd.to_datetime(self.transformed_data["join_date"]).dt.year
        )

        def salary_category(salary):
            if salary < 50000:
                return "Низкая"
            if salary < 60000:
                return "Средняя"
            return "Высокая"

        self.transformed_data["salary_category"] = (
            self.transformed_data["salary"].apply(salary_category)
        )
        self.transformed_data["name"] = self.transformed_data["name"].str.strip()
        print(f"   ✅ Преобразовано {len(self.transformed_data)} записей")
        return self.transformed_data

    def load(self, db_path="employees.db"):
        """Загружаем обработанные данные в SQLite."""
        if self.transformed_data is None:
            raise ValueError("Сначала необходимо выполнить transform().")

        print("💾 Загружаем данные в базу...")
        db_path = Path(db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(db_path) as conn:
            self.transformed_data.to_sql(
                "employees", conn, if_exists="replace", index=False
            )
        print("   ✅ Данные успешно загружены!")

    def run_pipeline(self, input_file, db_path="employees.db"):
        """Запускаем весь ETL-процесс."""
        self.extract(input_file)
        self.transform()
        self.load(db_path)
        return self.transformed_data


if __name__ == "__main__":
    pipeline = ETLPipeline()
    pipeline.run_pipeline("data/raw_data.csv")
    print("🎉 ETL процесс завершен!")
