import json
from collections import Counter
from pathlib import Path
from datetime import datetime, timedelta

LOG_FILE = "/var/log/suricata/eve.json"
REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)

now = datetime.now().astimezone()
cutoff = now - timedelta(hours=1)

total_alerts = 0
recent_alerts = 0

all_rules = Counter()
recent_rules = Counter()
recent_protocols = Counter()
recent_sources = Counter()

with open(LOG_FILE, "r") as file:
    for line in file:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue

        if event.get("event_type") != "alert":
            continue

        total_alerts += 1

        alert = event.get("alert", {})

        rule_key = (
            alert.get("signature_id"),
            alert.get("rev"),
            alert.get("signature", "Unknown")
        )

        all_rules[rule_key] += 1

        timestamp = datetime.fromisoformat(event["timestamp"])

        if timestamp >= cutoff:
            recent_alerts += 1
            recent_rules[rule_key] += 1

            recent_protocols[event.get("proto", "Unknown")] += 1
            recent_sources[event.get("src_ip", "Unknown")] += 1

report = {
    "generated_at": now.isoformat(),
    "analysis_window": "Last 1 hour",
    "historical_total_alerts": total_alerts,
    "recent_total_alerts": recent_alerts,
    "historical_rule_statistics": [
        {
            "sid": sid,
            "revision": rev,
            "signature": signature,
            "count": count
        }
        for (sid, rev, signature), count in all_rules.most_common()
    ],
    "recent_rule_statistics": [
        {
            "sid": sid,
            "revision": rev,
            "signature": signature,
            "count": count
        }
        for (sid, rev, signature), count in recent_rules.most_common()
    ],
    "recent_protocol_distribution": dict(recent_protocols),
    "recent_top_source_ips": dict(recent_sources.most_common(5))
}

print("\n========== NETWORK IDS REPORT ==========")

print("Historical Alerts:", total_alerts)
print("Alerts in Last 1 Hour:", recent_alerts)

print("\nRecent Rule Statistics:")

for rule in report["recent_rule_statistics"]:
    print(
        f"SID {rule['sid']} | "
        f"Rev {rule['revision']} | "
        f"{rule['signature']} | "
        f"Count: {rule['count']}"
    )

print("\nRecent Protocol Distribution:")

for protocol, count in recent_protocols.most_common():
    print(f"{protocol}: {count}")

print("\nRecent Top Source IPs:")

for ip, count in recent_sources.most_common(5):
    print(f"{ip}: {count}")

report_file = REPORT_DIR / "alert_report.json"

with open(report_file, "w") as file:
    json.dump(report, file, indent=4)

print("\nReport saved to:", report_file)
print("========================================")
