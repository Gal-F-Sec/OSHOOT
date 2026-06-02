<p align="center">
  <pre>
  ██████╗ ███████╗██╗  ██╗ ██████╗  ██████╗ ████████╗
 ██╔═══██╗██╔════╝██║  ██║██╔═══██╗██╔═══██╗╚══██╔══╝
 ██║   ██║███████╗███████║██║   ██║██║   ██║   ██║   
 ██║   ██║╚════██║██╔══██║██║   ██║██║   ██║   ██║   
 ╚██████╔╝███████║██║  ██║╚██████╔╝╚██████╔╝   ██║   
  ╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝  ╚═════╝   ╚═╝   
  </pre>
</p>

<p align="center">
  <b>OSHOOT v4.0 — Open Source Intelligence Framework</b><br>
  <i>"One shot, one kill. The target never sees it coming."</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-red?style=flat-square&logo=python"/>
  <img src="https://img.shields.io/badge/Platform-Kali%20Linux-red?style=flat-square&logo=linux"/>
  <img src="https://img.shields.io/badge/License-MIT-red?style=flat-square"/>
  <img src="https://img.shields.io/badge/Type-OSINT%20Framework-red?style=flat-square"/>
</p>

---

## What is OSHOOT?

OSHOOT is a Python-based OSINT (Open Source Intelligence) reconnaissance framework designed for **authorized security research**. It aggregates multiple intelligence vectors — social media, email breaches, phone data, IP geolocation, Shodan, WHOIS, and more — into a single command-line interface with cross-vector correlation and automatic report generation.

---

## Features

| Module | Description |
|--------|-------------|
| 📧 Email OSINT | Domain validation, breach checking (HaveIBeenPwned), paste exposure |
| 📱 Phone OSINT | Carrier, country, timezone via phonenumbers library |
| 🌐 IP OSINT | Geolocation, VPN/proxy detection, Shodan deep scan |
| 👤 Username Hunt | 14 social platforms, async concurrent scanning, content fingerprinting |
| 🔍 Full Name | Auto-generates 30+ username patterns with birth year variants |
| 💬 WhatsApp | Check if phone number is registered |
| ✈️ Telegram | Profile lookup — title, description, subscriber count |
| 🏠 Israeli Sources | Yad2, Drushim, Ynet, Mako, Haaretz, Walla |
| 🔗 WHOIS/DNS | Domain registration details, registrar, DNS records |
| 📊 Correlations | Cross-vector identity correlation engine |
| 🎯 Identity Score | 0–100 score estimating profile identity confidence |
| 📄 Reports | Auto-generated JSON + styled HTML reports |
| 🔎 Google Dorks | 40+ targeted dorks with clipboard copy & auto-open |

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/oshoot.git
cd oshoot
pip install -r requirements.txt
```

### Optional API Keys (for full functionality)

```bash
# HaveIBeenPwned — free at https://haveibeenpwned.com/API/Key
export HIBP_API_KEY="your_key_here"

# Shodan — free at https://shodan.io
export SHODAN_API_KEY="your_key_here"
```

Add these to your `~/.bashrc` or `~/.zshrc` to persist them.

---

## Usage

```bash
python oshoot.py
```

Select from the menu:

```
INVESTIGATION
[1]  Email Investigation
[2]  Phone Investigation
[3]  IP Investigation
[4]  Full Name + Country
[5]  Username Investigation

ADVANCED
[6]  WhatsApp Number Check
[7]  Telegram Username Lookup
[8]  Shodan IP Deep Scan
[9]  WHOIS / Domain Investigation
[10] Israeli Sources Search
[11] Auto-Open Google Dorks

ANALYSIS
[12] Cross-Vector Correlation
[13] Identity Score

REPORTS
[14] Generate Full Report (JSON + HTML)
[15] Extract Emails (Paste or File)
```

---

## Workflow Example

```
1. Run [2] Phone → get carrier + country
2. Run [6] WhatsApp → confirm number active
3. Run [5] Username → find social profiles
4. Run [1] Email → check breach exposure
5. Run [12] Correlation → connect all findings
6. Run [14] Report → export HTML + JSON
```

---

## Legal Disclaimer

> **OSHOOT is intended for educational purposes and authorized security research only.**
> Usage of this tool against any target without explicit written permission is **illegal** and may violate local, national, and international laws.
> The author assumes no responsibility for any misuse or damage caused by this tool.
> Always obtain proper authorization before conducting any reconnaissance activity.

---

## Requirements

See `requirements.txt` — Python 3.8+

---

## Author

Built for the security research community.  
Contributions welcome — open a PR or issue.

## Screenshots

### Main Menu

![Main Menu](screenshots/main_menu.png)

### Email Investigation

![Email Investigation](screenshots/email_investigation.png)

### Report Generation

![Report Generation](screenshots/report_generation.png)
