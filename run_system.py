
import threading
import time

from data_quality_framework import DataQualityFramework
from notifications import NotificationSystem
from dashboard import app


def run_dashboard():
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )


def run_monitoring():
    framework = DataQualityFramework()
    notification_system = NotificationSystem()

    print("=== СИСТЕМА МОНИТОРИНГА КАЧЕСТВА ДАННЫХ ===")

    try:
        while True:
            print("\nПроверка качества данных...")

            report = framework.generate_report()
            framework.create_visualizations()

            print("\n=== ОТЧЁТ ===")
            print(f"Дата: {report['timestamp']}")
            print(f"Общая оценка: {report['overall_score']}%")
            print(f"Всего проверок: {report['total_checks']}")
            print(f"Успешных: {report['passed_checks']}")
            print(f"Неуспешных: {report['failed_checks']}")

            notification_system.send_notifications(
                report["alerts"]
            )

            print("\nСледующая проверка через 60 секунд.")
            time.sleep(60)

    except KeyboardInterrupt:
        print("\nМониторинг остановлен.")


if __name__ == "__main__":
    dashboard_thread = threading.Thread(
        target=run_dashboard,
        daemon=True
    )
    dashboard_thread.start()

    run_monitoring()
