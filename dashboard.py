from flask import Flask, render_template, jsonify
from data_quality_framework import DataQualityFramework
from datetime import datetime

app = Flask(__name__)


@app.route("/")
def dashboard():
    dq = DataQualityFramework()
    report = dq.generate_report()
    dq.create_visualizations()

    return render_template("dashboard.html", report=report)


@app.route("/api/metrics")
def api_metrics():
    dq = DataQualityFramework()
    report = dq.generate_report()
    return jsonify(report)


@app.route("/api/alerts")
def api_alerts():
    dq = DataQualityFramework()
    report = dq.generate_report()

    return jsonify({
        "alerts": report["alerts"],
        "timestamp": datetime.now().isoformat()
    })


if __name__ == "__main__":
    print("Запускаем дашборд качества данных...")
    print("Откройте http://localhost:5000 в браузере")
    app.run(host="0.0.0.0", port=5000, debug=False)
