
import json
import smtplib
from email.message import EmailMessage
from pathlib import Path


class NotificationSystem:
    def __init__(self, config_path="config.json"):
        self.config_path = Path(config_path)
        self.config = self.load_config()

    def load_config(self):
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as file:
                return json.load(file)

        return {
            "email": {
                "enabled": False,
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender": "",
                "password": "",
                "recipient": ""
            }
        }

    def send_console_notification(self, alerts):
        print("\n=== УВЕДОМЛЕНИЯ О КАЧЕСТВЕ ДАННЫХ ===")

        if not alerts:
            print("Проблем с качеством данных не обнаружено.")
            return

        for alert in alerts:
            print(f"⚠️ ВНИМАНИЕ: {alert}")

    def send_email_notification(self, alerts):
        email_config = self.config.get("email", {})

        if not email_config.get("enabled", False):
            print("Email-уведомления отключены.")
            return

        if not alerts:
            print("Нет проблем для отправки по электронной почте.")
            return

        message = EmailMessage()
        message["Subject"] = "Уведомление о качестве данных"
        message["From"] = email_config["sender"]
        message["To"] = email_config["recipient"]

        message.set_content(
            "Обнаружены проблемы с качеством данных:\n\n"
            + "\n".join(str(alert) for alert in alerts)
        )

        try:
            with smtplib.SMTP(
                email_config["smtp_server"],
                email_config["smtp_port"]
            ) as server:
                server.starttls()
                server.login(
                    email_config["sender"],
                    email_config["password"]
                )
                server.send_message(message)

            print("Email-уведомление успешно отправлено.")

        except Exception as error:
            print(f"Ошибка отправки email: {error}")

    def send_notifications(self, alerts):
        self.send_console_notification(alerts)
        self.send_email_notification(alerts)


if __name__ == "__main__":
    notification_system = NotificationSystem()

    # Демонстрация работы системы уведомлений
    example_alerts = [
        "Пример: обнаружено пропущенное значение",
        "Пример: обнаружено несоответствие категории зарплаты"
    ]

    notification_system.send_notifications(example_alerts)
