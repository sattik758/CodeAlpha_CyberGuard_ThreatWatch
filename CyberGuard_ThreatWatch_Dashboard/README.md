# CyberGuard ThreatWatch Dashboard

A local Flask-based dashboard for monitoring and visualizing Suricata alert events from EVE JSON logs.

## Features

- Displays historical and recent Suricata alerts.
- Shows alert severity, protocols and top source IPs.
- Visualizes alert activity over the last 10 hours.
- Displays recent alert events and signature information.
- Automatically refreshes dashboard data every 10 seconds.
- Uses a custom CyberGuard logo and a subtle world-map background.

## Technology

- Python 3
- Flask 3.x
- Suricata EVE JSON
- HTML, CSS and JavaScript
- Chart.js

## Requirements

- Python 3
- Flask (installed through `requirements.txt`)
- Suricata configured to generate EVE JSON logs
- Windows with WSL2 Ubuntu, or a Linux environment

## Installation

### Windows PowerShell

Navigate to the dashboard directory:

```powershell
cd D:\CyberGuard_ThreatWatch_Dashboard
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### Ubuntu / WSL2

Navigate to the dashboard directory:

```bash
cd ~/network-ids-analyzer/CyberGuard_ThreatWatch_Dashboard
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

The dashboard supports two environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `SURICATA_EVE` | `/var/log/suricata/eve.json` | Path to the Suricata EVE JSON log |
| `MONITOR_INTERFACE` | `eth0` | Interface label displayed by the dashboard |

### Windows PowerShell with WSL2 Suricata

If Suricata runs inside Ubuntu WSL2 and the dashboard runs in Windows, configure:

```powershell
$env:SURICATA_EVE='\\wsl.localhost\Ubuntu\var\log\suricata\eve.json'
$env:MONITOR_INTERFACE='eth0'
```

### Ubuntu / WSL2

The default log path is:

```text
/var/log/suricata/eve.json
```

For a different log location:

```bash
export SURICATA_EVE="/path/to/eve.json"
export MONITOR_INTERFACE="eth0"
```

## Running the Dashboard

From the activated virtual environment:

```bash
python app.py
```

Open the dashboard in your browser:

http://127.0.0.1:5000

Dashboard API:

http://127.0.0.1:5000/api/data

## How It Works

1. Suricata monitors network traffic and generates EVE JSON events.
2. The Flask backend reads the configured EVE JSON log.
3. Alert events are parsed and organized into dashboard metrics.
4. The frontend requests updated data from the API every 10 seconds.
5. The dashboard displays the available alert information.

## Important Limitations

- The dashboard reads existing Suricata EVE JSON logs; it does not capture packets itself.
- It does not block or prevent malicious traffic. It is not an IPS.
- Alert severity represents the configured Suricata severity, not a confirmed assessment of maliciousness.
- The Active Rules metric counts unique signature IDs found in available alert records. It does not report the number of rules currently loaded by Suricata.
- The interface value is a configurable display label; the application does not independently verify the active network interface.
- This is a local development prototype, not a production SOC platform.
- Chart.js and web fonts are loaded from public CDNs and require internet access for those external assets.

## Security Notes

The Flask development server binds to `127.0.0.1` with debug mode disabled.

Keep the dashboard local. Do not expose this unauthenticated development application to a public network without appropriate authentication, authorization, TLS and deployment hardening.

## Visual Theme

The interface uses an original SOC-inspired visual design with a CyberGuard logo, dark overlays and a subtle pixelated world-map background.

The sidebar logo is located at `static/cyberguard-logo.webp`, and the page background is located at `static/world-map-bg.webp`. Styling and visual refinements are maintained in `static/style.css`.

## Project Structure

```text
CyberGuard_ThreatWatch_Dashboard/
├── app.py
├── requirements.txt
├── README.md
├── static/
│   ├── app.js
│   ├── style.css
│   ├── cyberguard-logo.webp
│   ├── world-map-bg.webp
│   └── world-grid.png
└── templates/
    └── index.html
```
