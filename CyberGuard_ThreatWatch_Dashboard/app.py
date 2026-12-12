import json
import os
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import Flask, jsonify, render_template

app = Flask(__name__)

LOG_FILE = Path(os.environ.get("SURICATA_EVE", "/var/log/suricata/eve.json"))
INTERFACE = os.environ.get("MONITOR_INTERFACE", "eth0")


def parse_timestamp(value):
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed
    except (ValueError, TypeError):
        return None


def collect_alerts():
    alerts = []
    errors = []
    if not LOG_FILE.exists():
        return alerts, f"Log file not found: {LOG_FILE}"
    try:
        with LOG_FILE.open("r", encoding="utf-8", errors="replace") as handle:
            for line_number, line in enumerate(handle, start=1):
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if event.get("event_type") != "alert":
                    continue
                alert = event.get("alert") or {}
                timestamp = parse_timestamp(event.get("timestamp"))
                alerts.append({
                    "timestamp": timestamp.isoformat() if timestamp else event.get("timestamp", "Unknown"),
                    "sort_time": timestamp.timestamp() if timestamp else 0,
                    "src_ip": event.get("src_ip", "Unknown"),
                    "dest_ip": event.get("dest_ip", "Unknown"),
                    "proto": event.get("proto", "Unknown"),
                    "sid": alert.get("signature_id", "Unknown"),
                    "rev": alert.get("rev", "Unknown"),
                    "signature": alert.get("signature", "Unknown"),
                    "severity": alert.get("severity", None),
                    "category": alert.get("category", "Unclassified"),
                    "action": alert.get("action", "Unknown"),
                })
    except OSError as exc:
        return [], f"Could not read log file: {exc}"
    alerts.sort(key=lambda item: item["sort_time"], reverse=True)
    return alerts, None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/data")
def api_data():
    alerts, error = collect_alerts()
    now = datetime.now(timezone.utc)
    day_ago = now - timedelta(hours=24)
    recent = [
        item for item in alerts
        if (parse_timestamp(item["timestamp"]) or datetime.min.replace(tzinfo=timezone.utc)) >= day_ago
    ]

    rules = Counter(str(item["sid"]) for item in alerts)
    protocols = Counter(item["proto"] for item in recent)
    sources = Counter(item["src_ip"] for item in recent)
    severity_counts = Counter(
        "High" if item["severity"] == 1 else "Medium" if item["severity"] == 2 else "Low"
        for item in recent
    )

    # Last 10 hours, grouped into hourly buckets.
    timeline = []
    for offset in range(9, -1, -1):
        start = (now - timedelta(hours=offset)).replace(minute=0, second=0, microsecond=0)
        end = start + timedelta(hours=1)
        count = 0
        for item in recent:
            stamp = parse_timestamp(item["timestamp"])
            if stamp and start <= stamp < end:
                count += 1
        timeline.append({"label": start.astimezone().strftime("%H:%M"), "count": count})

    return jsonify({
        "generated_at": now.astimezone().isoformat(timespec="seconds"),
        "log_path": str(LOG_FILE),
        "interface": INTERFACE,
        "log_error": error,
        "historical_alerts": len(alerts),
        "recent_alerts": len(recent),
        "active_rules": len(rules),
        "protocols": [{"name": k, "count": v} for k, v in protocols.most_common()],
        "sources": [{"ip": k, "count": v} for k, v in sources.most_common(5)],
        "severity": {
            "High": severity_counts.get("High", 0),
            "Medium": severity_counts.get("Medium", 0),
            "Low": severity_counts.get("Low", 0),
        },
        "timeline": timeline,
        "events": alerts[:30],
    })


if __name__ == "__main__":
    # Local-only development server. Do not expose this unauthenticated app to the internet.
    app.run(host="127.0.0.1", port=5000, debug=False)
