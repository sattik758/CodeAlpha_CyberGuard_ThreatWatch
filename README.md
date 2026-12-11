# Network Intrusion Detection System (IDS)

A beginner-friendly network intrusion detection project using Suricata and Python.

## Overview

This project monitors network traffic on a Linux network interface using Suricata. Custom rules detect IPv4 ICMP Echo Requests and repeated ICMP activity.

A Python-based analyzer processes Suricata EVE JSON logs and generates statistical reports.

## Technologies

- Ubuntu on WSL2
- Suricata 8.0.3
- Python 3
- JSON
- Linux networking

## Features

- Network monitoring on eth0
- ICMP Echo Request detection
- Threshold-based ICMP detection
- EVE JSON analysis
- Rule-wise alert statistics
- Protocol and source IP analysis
- One-hour alert filtering
- JSON report generation
- Incident investigation documentation

## Detection Rules

### Rule 1: ICMP Echo Request
- SID: 1000001
- Revision: 2
- Detects IPv4 ICMP Echo Requests.

### Rule 2: ICMP High Rate
- SID: 1000002
- Revision: 1
- Detects 10 ICMP Echo Requests from the same source within 10 seconds.

## Project Structure

    network-ids-analyzer/
    ├── alert_analyzer.py
    ├── README.md
    ├── .gitignore
    └── rules/
        └── local.rules
    └── reports/
        ├── alert_report.json
        └── incidents/
            └── incident-001.md

## Running the Analyzer

Run:

    python3 alert_analyzer.py

Input log: /var/log/suricata/eve.json

Generated report: reports/alert_report.json

## Testing

ICMP testing was performed using controlled traffic from the local WSL environment.

## Limitations

- Monitoring is limited to the configured WSL network interface.
- Current custom detection focuses on ICMP.
- Alerts do not automatically block traffic.
- Threshold alerts do not independently confirm malicious activity.
- This is a learning prototype, not a production IDS.

## Future Improvements

- TCP and DNS detection rules
- Improved alert classification
- Interactive dashboard
- PCAP-based testing
- Enhanced incident investigation

## Disclaimer

For educational purposes and authorized network monitoring only.
