import re
import os
import json
import socket
import asyncio
import aiohttp
import requests
import webbrowser
import phonenumbers
import whois
import pyperclip
from datetime import datetime
from urllib.parse import quote_plus
from asyncio import Semaphore
from phonenumbers import geocoder, carrier, timezone
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.rule import Rule
from rich.align import Align
from rich import box

console = Console()
REPORT  = {}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}
EMAIL_REGEX = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"

# ═══════════════════════════════════════════════════════
#  BANNER
# ═══════════════════════════════════════════════════════

BANNER = """
[bold red]
  ██████╗ ███████╗██╗  ██╗ ██████╗  ██████╗ ████████╗
 ██╔═══██╗██╔════╝██║  ██║██╔═══██╗██╔═══██╗╚══██╔══╝
 ██║   ██║███████╗███████║██║   ██║██║   ██║   ██║   
 ██║   ██║╚════██║██╔══██║██║   ██║██║   ██║   ██║   
 ╚██████╔╝███████║██║  ██║╚██████╔╝╚██████╔╝   ██║   
  ╚═════╝ ╚══════╝╚═╝  ╚═╝ ╚═════╝  ╚═════╝   ╚═╝   
[/bold red]"""

BULLET_ART = """[bold red]
        .
       /|\\
      / | \\
     /  |  \\
    /   |   \\
   /  OSHOOT \\
  /____________\\
       ||||
       ||||
[/bold red]"""

QUOTE = '[bold white]"[italic]One shot, one kill. The target never sees it coming.[/italic]"[/bold white]'

VERSION = "v4.0"

def print_banner():
    console.print(BANNER)
    console.print(Align.center(QUOTE))
    console.print("")
    console.print(Align.center(f"[bold yellow]{'─' * 60}[/bold yellow]"))
    console.print(Align.center(f"[bold white]OSHOOT  {VERSION}  —  A COMPLETE OSINT TOOL  |  [bold red]CODED BY GAL-F-SEC[/bold red][/bold white]"))
    console.print(Align.center(f"[bold yellow]{'─' * 60}[/bold yellow]"))
    console.print("")
    console.print(f"[bold green][+]VERSION:OSHOOT-{VERSION}[/bold green]                    [bold cyan]CURRENT-DATE: {datetime.now().strftime('%d/%m/%Y')}[/bold cyan]")
    console.print(f"[bold green]|GitHub  :[/bold green][white]Gal-F-Sec[/white]                            [bold cyan]DATE-FORMAT: EUROPE[/bold cyan]")
    console.print(f"[bold green]|LinkedIn:[/bold green][white]linkedin.com/in/gal-finkelshtein-5b8b203ab[/white]  [bold cyan]CLI-LANGUAGE: ENGLISH[/bold cyan]")
    console.print("")
    console.print(f"[bold yellow]{'─' * 60}[/bold yellow]")
    console.print("")


# ═══════════════════════════════════════════════════════
#  SOCIAL SITES + COUNTRY MAP
# ═══════════════════════════════════════════════════════

SOCIAL_SITES = {
    "LinkedIn":  "https://www.linkedin.com/in/{username}",
    "Instagram": "https://www.instagram.com/{username}/",
    "Facebook":  "https://www.facebook.com/{username}",
    "X_Twitter": "https://x.com/{username}",
    "VK":        "https://vk.com/{username}",
    "GitHub":    "https://github.com/{username}",
    "Reddit":    "https://www.reddit.com/user/{username}",
    "TikTok":    "https://www.tiktok.com/@{username}",
    "Pinterest": "https://www.pinterest.com/{username}/",
    "Telegram":  "https://t.me/{username}",
    "Snapchat":  "https://www.snapchat.com/add/{username}",
    "Discord":   "https://discord.com/users/{username}",
    "Twitch":    "https://www.twitch.tv/{username}",
    "YouTube":   "https://www.youtube.com/@{username}",
}

COUNTRY_SOCIAL_MAP = {
    "israel": ["LinkedIn", "Instagram", "Facebook", "X_Twitter", "GitHub", "Telegram", "TikTok", "YouTube"],
    "russia": ["VK", "Instagram", "Facebook", "X_Twitter", "Telegram", "TikTok"],
    "usa":    ["LinkedIn", "Instagram", "Facebook", "X_Twitter", "GitHub", "Reddit", "TikTok", "Pinterest", "Twitch", "YouTube"],
    "uk":     ["LinkedIn", "Instagram", "Facebook", "X_Twitter", "GitHub", "TikTok", "YouTube"],
    "global": list(SOCIAL_SITES.keys())
}

# ═══════════════════════════════════════════════════════
#  ISRAELI SPECIFIC SOURCES
# ═══════════════════════════════════════════════════════

ISRAELI_SOURCES = {
    "Yad2":      "https://www.yad2.co.il/s/?q={query}",
    "Drushim":   "https://www.drushim.co.il/search/?q={query}",
    "Jobmaster": "https://www.jobmaster.co.il/search/?q={query}",
    "Walla":     "https://search.walla.co.il/?e=1&q={query}",
    "Ynet":      "https://www.ynet.co.il/search/?q={query}",
    "Mako":      "https://www.mako.co.il/search?q={query}",
    "Haaretz":   "https://www.haaretz.co.il/st/c/search/?query={query}",
}

# ═══════════════════════════════════════════════════════
#  CONTENT FINGERPRINTING
# ═══════════════════════════════════════════════════════

SITE_SIGNATURES = {
    "Instagram": {
        "not_found": ["Sorry, this page isn't available", "Page Not Found"],
        "found":     ['"edge_followed_by"', '"ProfilePage"', '"userInteractionCount"']
    },
    "GitHub": {
        "not_found": ["Not Found", "This is not the web page you are looking for"],
        "found":     ["contribution activity", "repositories", "pinned"]
    },
    "Reddit": {
        "not_found": ["Sorry, nobody on Reddit goes by that name", "page not found"],
        "found":     ["karma", "cake day", "u/"]
    },
    "TikTok": {
        "not_found": ["Couldn't find this account", "wasn't found"],
        "found":     ['"uniqueId"', "follower", "following"]
    },
    "X_Twitter": {
        "not_found": ["This account doesn't exist", "User not found"],
        "found":     ['"screen_name"', "Tweets", "Following"]
    },
    "Twitch": {
        "not_found": ["Sorry. Unless you've got a time machine"],
        "found":     ["channel", "followers", "stream"]
    },
    "YouTube": {
        "not_found": ["404", "This page isn't available"],
        "found":     ["subscribers", "videos", "channel"]
    },
    "Pinterest": {
        "not_found": ["Sorry! We couldn't find that page"],
        "found":     ["pins", "followers", "following"]
    },
    "Snapchat": {
        "not_found": ["No results found"],
        "found":     ["Added me on Snapchat", "snapchat.com/add"]
    },
    "VK": {
        "not_found": ["DELETED", "deactivated", "Page not found"],
        "found":     ["vk.com/wall", "friends", "photo"]
    },
    "Telegram": {
        "not_found": ["If you have Telegram"],
        "found":     ["tgme_page_title", "View in Telegram"]
    }
}


def smart_analyze(status_code, content, site_name):
    if status_code == 404:
        return "NOT FOUND"
    if status_code == 403:
        return "BLOCKED (403)"
    if status_code == 429:
        return "RATE LIMITED (429)"
    if status_code in [301, 302]:
        return "REDIRECT"
    if status_code == 200:
        sig = SITE_SIGNATURES.get(site_name, {})
        for phrase in sig.get("not_found", []):
            if phrase.lower() in content.lower():
                return "NOT FOUND"
        for phrase in sig.get("found", []):
            if phrase.lower() in content.lower():
                return "FOUND"
        return "POSSIBLY FOUND"
    return f"UNKNOWN ({status_code})"


# ═══════════════════════════════════════════════════════
#  ASYNC HTTP ENGINE
# ═══════════════════════════════════════════════════════

async def check_url_async(session, url, site_name, semaphore):
    async with semaphore:
        try:
            async with session.get(url, headers=HEADERS,
                                   timeout=aiohttp.ClientTimeout(total=12),
                                   allow_redirects=True) as response:
                content = await response.text(errors="replace")
                result  = smart_analyze(response.status, content, site_name)
                emails  = extract_emails_from_text(content)
                return site_name, {
                    "url": url, "status_code": response.status,
                    "result": result, "emails_found": emails, "email_count": len(emails)
                }
        except asyncio.TimeoutError:
            return site_name, {"url": url, "status_code": "-", "result": "TIMEOUT",
                               "emails_found": [], "email_count": 0}
        except Exception as e:
            return site_name, {"url": url, "status_code": "-", "result": "ERROR",
                               "error": str(e), "emails_found": [], "email_count": 0}


async def run_social_scan_async(username, sites):
    semaphore = Semaphore(5)
    connector = aiohttp.TCPConnector(ssl=False)
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [
            check_url_async(session, SOCIAL_SITES[site].format(username=username), site, semaphore)
            for site in sites if site in SOCIAL_SITES
        ]
        results = await asyncio.gather(*tasks)
    return dict(results)


def run_async(coro):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            raise RuntimeError
        return loop.run_until_complete(coro)
    except RuntimeError:
        return asyncio.run(coro)


def check_url(url, site_name=""):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10, allow_redirects=True)
        result = smart_analyze(response.status_code, response.text, site_name)
        return {"url": url, "status_code": response.status_code, "result": result}
    except Exception as e:
        return {"url": url, "status_code": "-", "result": "ERROR", "error": str(e)}


# ═══════════════════════════════════════════════════════
#  EMAIL UTILITIES
# ═══════════════════════════════════════════════════════

def extract_emails_from_text(text):
    emails = re.findall(EMAIL_REGEX, text)
    return sorted(list(set(emails)))


def extract_public_emails_from_url(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=10, allow_redirects=True)
        emails = extract_emails_from_text(response.text)
        return {"url": url, "status_code": response.status_code,
                "emails_found": emails, "count": len(emails)}
    except Exception as e:
        return {"url": url, "status_code": "-", "emails_found": [], "count": 0, "error": str(e)}


# ═══════════════════════════════════════════════════════
#  BREACH CHECKING — HaveIBeenPwned
# ═══════════════════════════════════════════════════════

def check_email_breaches(email):
    api_key = os.getenv("HIBP_API_KEY")
    if not api_key:
        return {"checked": False,
                "note": "Set HIBP_API_KEY env variable (free at haveibeenpwned.com/API/Key)"}
    url     = f"https://haveibeenpwned.com/api/v3/breachedaccount/{quote_plus(email)}"
    headers = {**HEADERS, "hibp-api-key": api_key, "User-Agent": "OSHOOT"}
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            breaches = r.json()
            return {
                "checked": True, "breached": True, "count": len(breaches),
                "breach_names":   [b["Name"] for b in breaches],
                "breach_domains": [b.get("Domain", "N/A") for b in breaches],
                "data_classes":   list({c for b in breaches for c in b.get("DataClasses", [])})
            }
        elif r.status_code == 404:
            return {"checked": True, "breached": False, "count": 0}
        elif r.status_code == 401:
            return {"checked": False, "note": "Invalid HIBP API key"}
        else:
            return {"checked": False, "note": f"HIBP status {r.status_code}"}
    except Exception as e:
        return {"checked": False, "error": str(e)}


def check_email_pastes(email):
    api_key = os.getenv("HIBP_API_KEY")
    if not api_key:
        return {"checked": False, "note": "Requires HIBP_API_KEY"}
    url     = f"https://haveibeenpwned.com/api/v3/pasteaccount/{quote_plus(email)}"
    headers = {**HEADERS, "hibp-api-key": api_key, "User-Agent": "OSHOOT"}
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            pastes = r.json()
            return {"checked": True, "found_in_pastes": True, "count": len(pastes),
                    "sources": [p.get("Source", "Unknown") for p in pastes]}
        elif r.status_code == 404:
            return {"checked": True, "found_in_pastes": False, "count": 0}
        else:
            return {"checked": False, "note": f"Status {r.status_code}"}
    except Exception as e:
        return {"checked": False, "error": str(e)}


# ═══════════════════════════════════════════════════════
#  SHODAN
# ═══════════════════════════════════════════════════════

def shodan_lookup(ip):
    api_key = os.getenv("SHODAN_API_KEY")
    if not api_key:
        return {"checked": False,
                "note": "Set SHODAN_API_KEY env variable (free at shodan.io)"}
    try:
        url = f"https://api.shodan.io/shodan/host/{ip}?key={api_key}"
        r   = requests.get(url, timeout=15)
        if r.status_code == 200:
            data = r.json()
            return {
                "checked":     True,
                "ip":          data.get("ip_str"),
                "org":         data.get("org"),
                "country":     data.get("country_name"),
                "city":        data.get("city"),
                "open_ports":  data.get("ports", []),
                "hostnames":   data.get("hostnames", []),
                "os":          data.get("os"),
                "vulns":       list(data.get("vulns", {}).keys()),
                "tags":        data.get("tags", []),
                "last_update": data.get("last_update"),
                "services": [
                    {"port": s.get("port"), "product": s.get("product",""),
                     "version": s.get("version",""), "banner": s.get("data","")[:120]}
                    for s in data.get("data", [])[:10]
                ]
            }
        elif r.status_code == 404:
            return {"checked": True, "note": "IP not found in Shodan"}
        else:
            return {"checked": False, "note": f"Shodan status {r.status_code}"}
    except Exception as e:
        return {"checked": False, "error": str(e)}


# ═══════════════════════════════════════════════════════
#  WHOIS / DNS
# ═══════════════════════════════════════════════════════

def domain_whois(domain):
    try:
        w = whois.whois(domain)
        return {
            "checked":         True,
            "domain":          domain,
            "registrar":       str(w.registrar),
            "creation_date":   str(w.creation_date),
            "expiration_date": str(w.expiration_date),
            "updated_date":    str(w.updated_date),
            "name_servers":    w.name_servers,
            "status":          str(w.status),
            "emails":          w.emails if isinstance(w.emails, list) else [w.emails] if w.emails else [],
            "name":            str(w.name),
            "org":             str(w.org),
            "country":         str(w.country),
        }
    except Exception as e:
        return {"checked": False, "domain": domain, "error": str(e)}


def dns_lookup(domain):
    results = {}
    try:
        results["A"] = socket.gethostbyname(domain)
    except:
        results["A"] = "N/A"
    try:
        import subprocess
        mx = subprocess.check_output(["host", "-t", "MX", domain], timeout=5).decode()
        results["MX"] = mx.strip()
    except:
        results["MX"] = "N/A"
    return results


# ═══════════════════════════════════════════════════════
#  WHATSAPP
# ═══════════════════════════════════════════════════════

def check_whatsapp(phone):
    clean = re.sub(r"[^0-9]", "", phone)
    if clean.startswith("0"):
        clean = clean[1:]
    url = f"https://wa.me/{clean}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10, allow_redirects=True)
        content = r.text.lower()
        if r.status_code == 200 and ("open_url" in content or "whatsapp" in content):
            return {"checked": True, "phone_clean": clean, "url": url,
                    "likely_registered": True, "note": "Number appears registered on WhatsApp"}
        else:
            return {"checked": True, "phone_clean": clean, "url": url,
                    "likely_registered": False, "note": "Number not found on WhatsApp"}
    except Exception as e:
        return {"checked": False, "error": str(e)}


# ═══════════════════════════════════════════════════════
#  TELEGRAM
# ═══════════════════════════════════════════════════════

def telegram_lookup(username):
    url = f"https://t.me/{username}"
    try:
        r       = requests.get(url, headers=HEADERS, timeout=10)
        content = r.text
        result  = {"username": username, "url": url, "status_code": r.status_code}
        if "tgme_page_title" in content:
            title = re.search(r'<div class="tgme_page_title"[^>]*>(.*?)</div>', content)
            desc  = re.search(r'<div class="tgme_page_description"[^>]*>(.*?)</div>', content, re.DOTALL)
            subs  = re.search(r'(\d[\d\s]*)\s*(subscribers|members|followers)', content, re.IGNORECASE)
            result["found"]       = True
            result["result"]      = "FOUND"
            result["title"]       = re.sub(r"<[^>]+>", "", title.group(1)).strip() if title else "N/A"
            result["description"] = re.sub(r"<[^>]+>", "", desc.group(1)).strip()[:200] if desc else "N/A"
            result["subscribers"] = subs.group(0).strip() if subs else "N/A"
        elif r.status_code == 404 or "If you have Telegram" in content:
            result["found"]  = False
            result["result"] = "NOT FOUND"
        else:
            result["found"]  = False
            result["result"] = "UNKNOWN"
        return result
    except Exception as e:
        return {"username": username, "url": url, "found": False, "error": str(e)}


# ═══════════════════════════════════════════════════════
#  ISRAELI SOURCES
# ═══════════════════════════════════════════════════════

def israeli_sources_search(query):
    results = {}
    for source, url_template in ISRAELI_SOURCES.items():
        url = url_template.format(query=quote_plus(query))
        results[source] = {"url": url, "query": query}
    return results


def generate_israeli_dorks(query, city=None):
    dorks = []
    def add(title, q):
        dorks.append({"title": title, "query": q,
                      "url": "https://www.google.com/search?q=" + quote_plus(q)})
    add("Yad2 — מודעות",         f'site:yad2.co.il "{query}"')
    add("Drushim — קורות חיים",   f'site:drushim.co.il "{query}"')
    add("Jobmaster — קורות חיים", f'site:jobmaster.co.il "{query}"')
    add("Walla — חדשות",          f'site:walla.co.il "{query}"')
    add("Ynet — חדשות",           f'site:ynet.co.il "{query}"')
    add("Mako — חדשות",           f'site:mako.co.il "{query}"')
    add("Haaretz — חדשות",        f'site:haaretz.co.il "{query}"')
    add("כל האתרים ב-IL",         f'site:il "{query}"')
    add("מסמכים ישראליים",        f'"{query}" site:il filetype:pdf')
    add("LinkedIn Israel",        f'site:linkedin.com/in "{query}" "israel"')
    add("Facebook Israel",        f'site:facebook.com "{query}" "ישראל"')
    if city:
        add(f"שם + עיר ({city})", f'"{query}" "{city}"')
        add(f"Yad2 + עיר",        f'site:yad2.co.il "{query}" "{city}"')
    return dorks


# ═══════════════════════════════════════════════════════
#  IDENTITY SCORING
# ═══════════════════════════════════════════════════════

def calculate_identity_score(report: dict) -> dict:
    score    = 0
    evidence = []

    social = report.get("username", {}).get("social_results", {})
    found  = [p for p, d in social.items() if "FOUND" in d.get("result", "")]
    if len(found) >= 5:
        score += 30; evidence.append(f"+30  Username on {len(found)} platforms")
    elif len(found) >= 3:
        score += 20; evidence.append(f"+20  Username on {len(found)} platforms")
    elif len(found) >= 1:
        score += 10; evidence.append(f"+10  Username on {len(found)} platform(s)")

    if report.get("email", {}).get("valid_format"):
        score += 10; evidence.append("+10  Valid email address")
    if report.get("email", {}).get("breaches", {}).get("breached"):
        score += 15; evidence.append("+15  Email found in breach databases")

    if report.get("phone", {}).get("valid"):
        score += 10; evidence.append("+10  Valid phone number")
    if report.get("whatsapp", {}).get("likely_registered"):
        score += 10; evidence.append("+10  WhatsApp registered")
    if report.get("telegram", {}).get("found"):
        score += 10; evidence.append("+10  Telegram profile found")
    if report.get("ip", {}).get("status") == "success":
        score += 5;  evidence.append("+5   IP geolocated")

    fn_hits = sum(
        1 for scan in report.get("full_name_country", {}).get("social_scan", {}).values()
        for d in scan.get("social_results", {}).values()
        if "FOUND" in d.get("result", "")
    )
    if fn_hits >= 3:
        score += 10; evidence.append(f"+10  {fn_hits} name-pattern profile hits")

    score = min(score, 100)

    if   score >= 80: band = "[red]VERY HIGH[/red]   (80-100) — Strong identity confirmation"
    elif score >= 60: band = "[yellow]HIGH[/yellow]        (60-79)  — Good multi-platform evidence"
    elif score >= 40: band = "[cyan]MEDIUM[/cyan]      (40-59)  — Some evidence found"
    elif score >= 20: band = "[green]LOW[/green]         (20-39)  — Minimal evidence"
    else:             band = "[white]VERY LOW[/white]    (<20)    — Insufficient data"

    return {"score": score, "band": band, "evidence": evidence}


# ═══════════════════════════════════════════════════════
#  CROSS-CORRELATION ENGINE
# ═══════════════════════════════════════════════════════

def correlate_findings(report: dict) -> dict:
    correlations     = []
    confidence_score = 0

    phone_country = report.get("phone", {}).get("country_region", "")
    ip_country    = report.get("ip", {}).get("country", "")
    if phone_country and ip_country:
        if phone_country.lower() in ip_country.lower() or ip_country.lower() in phone_country.lower():
            correlations.append({"type": "LOCATION_MATCH", "vectors": ["phone", "ip"],
                "detail": f"Phone '{phone_country}' matches IP '{ip_country}'", "confidence": "HIGH"})
            confidence_score += 30
        else:
            correlations.append({"type": "LOCATION_MISMATCH", "vectors": ["phone", "ip"],
                "detail": f"Phone: {phone_country}  |  IP: {ip_country} — possible VPN/travel",
                "confidence": "MEDIUM"})
            confidence_score += 10

    social          = report.get("username", {}).get("social_results", {})
    found_platforms = [p for p, d in social.items() if "FOUND" in d.get("result", "")]
    if len(found_platforms) >= 2:
        correlations.append({"type": "MULTI_PLATFORM", "vectors": ["username"],
            "detail": f"Confirmed on {len(found_platforms)} platforms: {', '.join(found_platforms)}",
            "confidence": "HIGH" if len(found_platforms) >= 4 else "MEDIUM"})
        confidence_score += 15 * len(found_platforms)

    all_emails = set()
    for d in social.values():
        all_emails.update(d.get("emails_found", []))
    if all_emails:
        correlations.append({"type": "PUBLIC_EMAIL_EXPOSURE", "vectors": ["social"],
            "detail": f"Public emails found: {', '.join(all_emails)}", "confidence": "HIGH"})
        confidence_score += 25

    input_email = report.get("email", {}).get("input", "")
    if input_email and input_email in all_emails:
        correlations.append({"type": "EMAIL_CROSS_MATCH", "vectors": ["email", "social"],
            "detail": f"Input email '{input_email}' found on social profiles", "confidence": "VERY HIGH"})
        confidence_score += 40

    breaches = report.get("email", {}).get("breaches", {})
    if breaches.get("breached"):
        correlations.append({"type": "BREACH_EXPOSURE", "vectors": ["email"],
            "detail": f"Email in {breaches['count']} breaches: {', '.join(breaches.get('breach_names',[])[:5])}",
            "confidence": "HIGH"})
        confidence_score += 35

    if report.get("whatsapp", {}).get("likely_registered"):
        correlations.append({"type": "WHATSAPP_CONFIRMED", "vectors": ["phone"],
            "detail": f"Phone confirmed on WhatsApp: {report['whatsapp'].get('phone_clean')}",
            "confidence": "HIGH"})
        confidence_score += 20

    if report.get("telegram", {}).get("found"):
        tg = report["telegram"]
        correlations.append({"type": "TELEGRAM_CONFIRMED", "vectors": ["telegram"],
            "detail": f"@{tg.get('username')}  |  {tg.get('title','N/A')}  |  {tg.get('subscribers','N/A')} subs",
            "confidence": "HIGH"})
        confidence_score += 20

    if report.get("shodan", {}).get("open_ports"):
        sh = report["shodan"]
        correlations.append({"type": "SHODAN_EXPOSURE", "vectors": ["ip"],
            "detail": f"Open ports: {sh['open_ports']}  |  Vulns: {len(sh.get('vulns',[]))}",
            "confidence": "HIGH"})
        confidence_score += 15

    fn_found = []
    for uname, scan_data in report.get("full_name_country", {}).get("social_scan", {}).items():
        for platform, pdata in scan_data.get("social_results", {}).items():
            if "FOUND" in pdata.get("result", ""):
                fn_found.append(f"{platform}:{uname}")
    if fn_found:
        correlations.append({"type": "NAME_PATTERN_MATCH", "vectors": ["full_name"],
            "detail": f"Hits: {', '.join(fn_found[:6])}{'...' if len(fn_found) > 6 else ''}",
            "confidence": "MEDIUM"})
        confidence_score += 20

    if   confidence_score >= 100: band = "[red]VERY HIGH[/red]  — Strong multi-vector match"
    elif confidence_score >= 60:  band = "[yellow]HIGH[/yellow]       — Multiple corroborated signals"
    elif confidence_score >= 30:  band = "[cyan]MEDIUM[/cyan]     — Some corroboration"
    else:                         band = "[green]LOW[/green]        — Limited signals"

    return {
        "correlations":       correlations,
        "total_correlations": len(correlations),
        "confidence_score":   confidence_score,
        "confidence_band":    band,
        "summary":            f"{len(correlations)} correlations  —  score: {confidence_score}"
    }


# ═══════════════════════════════════════════════════════
#  GOOGLE DORKS  (with clipboard copy support)
# ═══════════════════════════════════════════════════════

def generate_google_dorks(first_name=None, last_name=None, country=None,
                           city=None, username=None, email=None, phone=None, ip=None):
    dorks = []
    def add(title, query):
        dorks.append({"title": title, "query": query,
                      "url": "https://www.google.com/search?q=" + quote_plus(query)})

    full_name = f"{first_name} {last_name}" if first_name and last_name else None

    if full_name:
        add("LinkedIn — full name",  f'site:linkedin.com/in "{full_name}" "{country}"')
        add("Facebook — full name",  f'site:facebook.com "{full_name}" "{country}"')
        add("Instagram — full name", f'site:instagram.com "{full_name}"')
        add("X/Twitter — full name", f'site:x.com "{full_name}"')
        add("VK — full name",        f'site:vk.com "{full_name}"')
        add("Telegram — full name",  f'site:t.me "{full_name}"')
        add("News / Press",          f'"{full_name}" site:news.google.com OR inurl:news')
        add("Documents",             f'"{full_name}" filetype:pdf OR filetype:doc OR filetype:xls')
        add("Israel — site:il",      f'"{full_name}" site:il')
        if city:
            add("Full name + city",  f'"{full_name}" "{city}"')
            add("LinkedIn + city",   f'site:linkedin.com/in "{full_name}" "{city}"')

    if username:
        add("Username — exact",      f'"{username}"')
        add("Username — email leak", f'"{username}" "@gmail.com" OR "@outlook.com" OR "@hotmail.com"')
        add("Username — social",     f'"{username}" site:instagram.com OR site:x.com OR site:facebook.com OR site:linkedin.com')
        add("Username — GitHub",     f'site:github.com "{username}"')
        add("Username — Reddit",     f'site:reddit.com "{username}"')
        add("Username — Telegram",   f'site:t.me "{username}"')
        add("Username — documents",  f'"{username}" filetype:pdf OR filetype:doc')
        add("Username — paste",      f'"{username}" site:pastebin.com OR site:ghostbin.com')

    if email:
        add("Email — exact",         f'"{email}"')
        add("Email — documents",     f'"{email}" filetype:pdf OR filetype:doc OR filetype:xls')
        add("Email — profiles",      f'"{email}" site:linkedin.com OR site:github.com OR site:facebook.com')
        add("Email — paste sites",   f'"{email}" site:pastebin.com OR site:ghostbin.com')
        add("Email — Israel",        f'"{email}" site:il')

    if phone:
        add("Phone — exact",         f'"{phone}"')
        add("Phone — documents",     f'"{phone}" filetype:pdf OR filetype:doc')
        add("Phone — classifieds",   f'"{phone}" site:yad2.co.il OR site:olx.co.il')
        add("Phone — Israel",        f'"{phone}" site:il')

    if ip:
        add("IP — exact",            f'"{ip}"')
        add("IP — logs",             f'"{ip}" filetype:log OR filetype:txt OR filetype:pdf')
        add("IP — abuse/shodan",     f'"{ip}" site:abuseipdb.com OR site:shodan.io')

    return dorks


# ═══════════════════════════════════════════════════════
#  PRINT HELPERS  —  Styled Tables
# ═══════════════════════════════════════════════════════

def section_header(title):
    console.print("")
    console.print(Rule(f"[bold yellow]  {title}  [/bold yellow]", style="red"))
    console.print("")


def print_simple_table(title, data):
    section_header(title)
    table = Table(box=box.DOUBLE_EDGE, border_style="red", show_header=True,
                  header_style="bold yellow", title_style="bold white")
    table.add_column("Field",  style="cyan",  min_width=22)
    table.add_column("Value",  style="white", min_width=40)
    for key, value in data.items():
        if key == "google_dorks":
            table.add_row(key, f"{len(value)} dorks generated")
        elif key in ("breaches", "pastes"):
            table.add_row(key, json.dumps(value, ensure_ascii=False)[:120])
        else:
            table.add_row(str(key), str(value)[:200])
    console.print(table)


def print_social_table(username, country, results):
    section_header(f"SOCIAL SCAN  ›  {username}  ›  {country.upper()}")
    table = Table(box=box.DOUBLE_EDGE, border_style="red", show_header=True,
                  header_style="bold yellow")
    table.add_column("Platform",     style="cyan",   min_width=14)
    table.add_column("Result",       style="white",  min_width=20)
    table.add_column("Status",       style="yellow", min_width=8,  justify="center")
    table.add_column("Emails Found", style="green",  min_width=30)
    table.add_column("URL",          style="blue",   min_width=40)

    for platform, data in results.items():
        result = data.get("result", "UNKNOWN")
        emails = data.get("emails_found", [])

        if "FOUND" in result and "NOT" not in result:
            result_styled = f"[bold green]{result}[/bold green]"
        elif "NOT FOUND" in result:
            result_styled = f"[red]{result}[/red]"
        elif "POSSIBLY" in result:
            result_styled = f"[yellow]{result}[/yellow]"
        else:
            result_styled = f"[dim]{result}[/dim]"

        table.add_row(
            platform,
            result_styled,
            str(data.get("status_code", "-")),
            ", ".join(emails) if emails else "—",
            data.get("url", "")
        )
    console.print(table)


def print_dorks_table(dorks, auto_open=False):
    section_header("GOOGLE DORKS")

    table = Table(box=box.DOUBLE_EDGE, border_style="red", show_header=True,
                  header_style="bold yellow")
    table.add_column("#",     style="cyan",  width=4,  justify="right")
    table.add_column("Title", style="white", min_width=28)
    table.add_column("Query", style="yellow", min_width=45)

    for i, dork in enumerate(dorks, 1):
        table.add_row(str(i), dork["title"], dork["query"])

    console.print(table)

    # Copy menu
    console.print("\n[bold cyan]Options:[/bold cyan]")
    console.print("  [C] Copy a dork URL to clipboard by number")
    console.print("  [A] Copy ALL dork URLs to clipboard")
    console.print("  [O] Open dorks in browser")
    console.print("  [Enter] Skip")
    choice = input("Choice: ").strip().upper()

    if choice == "C":
        num = input("Enter dork number: ").strip()
        if num.isdigit() and 1 <= int(num) <= len(dorks):
            url = dorks[int(num) - 1]["url"]
            try:
                pyperclip.copy(url)
                console.print(f"[green]Copied to clipboard:[/green] {url}")
            except:
                console.print(f"[yellow]URL:[/yellow] {url}")

    elif choice == "A":
        all_urls = "\n".join(d["url"] for d in dorks)
        try:
            pyperclip.copy(all_urls)
            console.print(f"[green]Copied {len(dorks)} URLs to clipboard![/green]")
        except:
            console.print("[yellow]pyperclip not available — printing URLs:[/yellow]")
            for d in dorks:
                console.print(d["url"])

    elif choice == "O":
        limit = input(f"How many to open? (max {len(dorks)}, default 5): ").strip()
        limit = int(limit) if limit.isdigit() else 5
        for dork in dorks[:limit]:
            webbrowser.open(dork["url"])
        console.print(f"[green]Opened {limit} dorks in browser[/green]")


def print_correlations_table(correlation_data):
    section_header(f"CROSS-VECTOR CORRELATIONS  ›  Score: {correlation_data['confidence_score']}")
    table = Table(box=box.DOUBLE_EDGE, border_style="red", show_header=True,
                  header_style="bold yellow")
    table.add_column("Type",       style="cyan",  min_width=24)
    table.add_column("Vectors",    style="white", min_width=18)
    table.add_column("Detail",     style="white", min_width=50)
    table.add_column("Confidence", min_width=12,  justify="center")
    for c in correlation_data.get("correlations", []):
        conf = c["confidence"]
        if conf == "VERY HIGH":
            conf_styled = "[bold red]VERY HIGH[/bold red]"
        elif conf == "HIGH":
            conf_styled = "[yellow]HIGH[/yellow]"
        elif conf == "MEDIUM":
            conf_styled = "[cyan]MEDIUM[/cyan]"
        else:
            conf_styled = "[dim]LOW[/dim]"
        table.add_row(c["type"], ", ".join(c.get("vectors",[])), c["detail"], conf_styled)
    console.print(table)
    console.print(f"\n[bold]Band:[/bold] {correlation_data['confidence_band']}")


def print_breach_table(breach_data):
    section_header("BREACH CHECK  —  HaveIBeenPwned")
    if not breach_data.get("checked"):
        console.print(f"[yellow]{breach_data.get('note', 'Not checked')}[/yellow]")
        return
    table = Table(box=box.DOUBLE_EDGE, border_style="red", show_header=True,
                  header_style="bold yellow")
    table.add_column("Field",  style="cyan",  min_width=20)
    table.add_column("Value",  style="white", min_width=50)
    status = "[bold red]BREACHED ⚠️[/bold red]" if breach_data.get("breached") else "[bold green]CLEAN ✓[/bold green]"
    table.add_row("Status", status)
    table.add_row("Count",  str(breach_data.get("count", 0)))
    if breach_data.get("breach_names"):
        table.add_row("Breaches",   ", ".join(breach_data["breach_names"]))
    if breach_data.get("data_classes"):
        table.add_row("Data Types", ", ".join(breach_data["data_classes"]))
    console.print(table)


def print_shodan_table(data):
    section_header("SHODAN  —  IP INTELLIGENCE")
    if not data.get("checked"):
        console.print(f"[yellow]{data.get('note','Not checked')}[/yellow]")
        return
    table = Table(box=box.DOUBLE_EDGE, border_style="red", show_header=True,
                  header_style="bold yellow")
    table.add_column("Field", style="cyan",  min_width=20)
    table.add_column("Value", style="white", min_width=50)
    for k in ["ip","org","country","city","os","open_ports","hostnames","vulns","tags","last_update"]:
        if k in data:
            table.add_row(k, str(data[k]))
    console.print(table)

    if data.get("services"):
        svc_table = Table(title="Exposed Services", box=box.SIMPLE_HEAVY,
                          border_style="red", header_style="bold yellow")
        svc_table.add_column("Port",    style="cyan",   width=8)
        svc_table.add_column("Product", style="white",  width=20)
        svc_table.add_column("Version", style="yellow", width=15)
        svc_table.add_column("Banner",  style="dim",    width=60)
        for svc in data["services"]:
            svc_table.add_row(str(svc.get("port","")), svc.get("product",""),
                              svc.get("version",""), svc.get("banner","")[:60])
        console.print(svc_table)


def print_identity_score(isc):
    section_header(f"IDENTITY SCORE  ›  {isc['score']} / 100")
    table = Table(box=box.DOUBLE_EDGE, border_style="red", show_header=True,
                  header_style="bold yellow")
    table.add_column("Band",     style="white", min_width=55)
    table.add_column("Evidence", style="cyan",  min_width=40)
    table.add_row(isc["band"], "\n".join(isc["evidence"]))
    console.print(table)


def print_whois_table(data):
    section_header(f"WHOIS  —  {data.get('domain','')}")
    if not data.get("checked"):
        console.print(f"[yellow]{data.get('error','Failed')}[/yellow]")
        return
    table = Table(box=box.DOUBLE_EDGE, border_style="red", show_header=True,
                  header_style="bold yellow")
    table.add_column("Field", style="cyan",  min_width=22)
    table.add_column("Value", style="white", min_width=50)
    for k in ["registrar","creation_date","expiration_date","name_servers","emails","name","org","country"]:
        if k in data:
            table.add_row(k, str(data[k])[:200])
    console.print(table)


def print_israeli_sources_table(results, query):
    section_header(f"ISRAELI SOURCES  —  {query}")
    table = Table(box=box.DOUBLE_EDGE, border_style="red", show_header=True,
                  header_style="bold yellow")
    table.add_column("Source", style="cyan",  min_width=14)
    table.add_column("URL",    style="blue",  min_width=60)
    for source, data in results.items():
        table.add_row(source, data["url"])
    console.print(table)


# ═══════════════════════════════════════════════════════
#  HTML REPORT
# ═══════════════════════════════════════════════════════

def generate_html_report(report: dict, filepath: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sections  = ""

    def section(title, content_html):
        return f'<div class="section"><h2>{title}</h2>{content_html}</div>'

    def kv_table(data: dict, skip_keys=None):
        skip_keys = skip_keys or []
        rows = "".join(
            f"<tr><td class='key'>{k}</td><td>{str(v)[:300]}</td></tr>"
            for k, v in data.items() if k not in skip_keys
        )
        return f"<table>{rows}</table>"

    if "email" in report:
        e = report["email"]
        b = e.get("breaches", {})
        badge = (f"<span class='badge red'>⚠️ {b.get('count',0)} BREACHES: "
                 f"{', '.join(b.get('breach_names',[])[:5])}</span>"
                 if b.get("breached") else "<span class='badge green'>✅ CLEAN</span>")
        sections += section("📧 Email", kv_table(e, ["google_dorks","breaches"]) + badge)

    if "phone" in report:
        sections += section("📱 Phone", kv_table(report["phone"], ["google_dorks"]))

    if "whatsapp" in report:
        wa   = report["whatsapp"]
        icon = "✅" if wa.get("likely_registered") else "❌"
        sections += section("💬 WhatsApp",
            f"<p>{icon} {wa.get('note','')}</p>"
            f"<p>URL: <a href='{wa.get('url','')}' target='_blank'>{wa.get('url','')}</a></p>")

    if "telegram" in report:
        sections += section("✈️ Telegram", kv_table(report["telegram"]))

    if "ip" in report:
        sections += section("🌐 IP", kv_table(report["ip"], ["google_dorks"]))

    if "shodan" in report:
        sh = report["shodan"]
        if sh.get("checked") and sh.get("open_ports"):
            sections += section("🔍 Shodan", kv_table(sh, ["services"]))

    if "username" in report:
        rows = ""
        for platform, d in report["username"].get("social_results", {}).items():
            result = d.get("result","")
            color  = "green" if ("FOUND" in result and "NOT" not in result) else "red" if "NOT FOUND" in result else "orange"
            rows  += f"<tr><td>{platform}</td><td class='{color}'>{result}</td><td><a href='{d.get('url','')}' target='_blank'>🔗</a></td></tr>"
        sections += section("👤 Social Scan",
            f"<table><tr><th>Platform</th><th>Result</th><th>Link</th></tr>{rows}</table>")

    if "correlations" in report:
        corr = report["correlations"]
        rows = "".join(
            f"<tr><td>{c['type']}</td><td>{c['detail']}</td><td class='badge'>{c['confidence']}</td></tr>"
            for c in corr.get("correlations", [])
        )
        sections += section(
            f"🔗 Correlations — Score: {corr.get('confidence_score',0)}",
            f"<table><tr><th>Type</th><th>Detail</th><th>Confidence</th></tr>{rows}</table>")

    if "identity_score" in report:
        isc = report["identity_score"]
        ev  = "".join(f"<li>{e}</li>" for e in isc.get("evidence",[]))
        sections += section(f"🎯 Identity Score: {isc['score']}/100",
                            f"<p>{isc['band']}</p><ul>{ev}</ul>")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>OSHOOT Report — {timestamp}</title>
<style>
  body  {{ font-family: 'Segoe UI', monospace; background:#0d1117; color:#c9d1d9; margin:0; padding:20px; }}
  h1   {{ color:#ff4444; border-bottom:2px solid #ff4444; padding-bottom:10px; }}
  h2   {{ color:#ff8800; margin-top:30px; }}
  .section {{ background:#161b22; border:1px solid #ff4444; border-radius:8px; padding:20px; margin:20px 0; }}
  table    {{ width:100%; border-collapse:collapse; margin-top:10px; }}
  th       {{ background:#1a0000; padding:8px 12px; text-align:left; color:#ff4444; }}
  td       {{ padding:8px 12px; border-bottom:1px solid #21262d; }}
  td.key   {{ color:#8b949e; width:200px; font-weight:bold; }}
  .green   {{ color:#3fb950; font-weight:bold; }}
  .red     {{ color:#f85149; font-weight:bold; }}
  .orange  {{ color:#d29922; }}
  .badge   {{ display:inline-block; padding:2px 8px; border-radius:4px; background:#21262d; font-size:.85em; }}
  .badge.green {{ background:#1a4731; }}
  .badge.red   {{ background:#3d1a1a; }}
  a        {{ color:#ff4444; }}
  .meta    {{ color:#8b949e; font-size:.9em; margin-bottom:20px; }}
</style>
</head>
<body>
<h1>🎯 OSHOOT — OSINT Report</h1>
<div class="meta">Generated: {timestamp}</div>
{sections}
</body>
</html>"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)
    console.print(f"[green]HTML report saved:[/green] {filepath}")
    try:
        webbrowser.open(f"file://{os.path.abspath(filepath)}")
        console.print("[cyan]Opening in browser...[/cyan]")
    except:
        pass


# ═══════════════════════════════════════════════════════
#  NORMALIZATION
# ═══════════════════════════════════════════════════════

def normalize_country(country):
    if not country:
        return "global"
    aliases = {
        "israel": "israel", "il": "israel", "ישראל": "israel",
        "russia": "russia", "ru": "russia", "רוסיה": "russia",
        "usa": "usa", "us": "usa", "america": "usa",
        "united states": "usa", "ארהב": "usa", "ארצות הברית": "usa",
        "uk": "uk", "england": "uk", "united kingdom": "uk", "בריטניה": "uk"
    }
    return aliases.get(country.strip().lower(), "global")


def clean_text(value):
    if not value:
        return None
    v = value.strip().lower().replace(" ","").replace("-","").replace("_","")
    return v if v else None


# ═══════════════════════════════════════════════════════
#  USERNAME PATTERN GENERATOR  (enhanced birth year variants)
# ═══════════════════════════════════════════════════════

def generate_username_patterns(first_name, last_name, birth_year=None,
                                wife_name=None, child_name=None, nickname=None):
    first = clean_text(first_name)
    last  = clean_text(last_name)
    birth = clean_text(birth_year)
    wife  = clean_text(wife_name)
    child = clean_text(child_name)
    nick  = clean_text(nickname)

    # ── birth year variants ──
    # e.g. 2003 → ["2003", "03", "3"]
    birth_variants = []
    if birth:
        birth_variants.append(birth)           # 2003
        if len(birth) == 4:
            birth_variants.append(birth[2:])   # 03
            birth_variants.append(birth[3:])   # 3

    # ── base patterns (no birth year) ──
    patterns = [
        f"{first}{last}", f"{first}.{last}", f"{first}_{last}", f"{first}-{last}",
        f"{first[0]}{last}", f"{first}{last[0]}", f"{last}{first}",
        f"{last}.{first}", f"{last}_{first}", f"{last}-{first}",
    ]

    # ── base + all birth variants ──
    for bv in birth_variants:
        patterns += [
            f"{first}{last}{bv}",   f"{first}.{last}{bv}",
            f"{first}_{last}_{bv}", f"{first}-{last}-{bv}",
            f"{first}{bv}",         f"{last}{bv}",
            f"{first[0]}{last}{bv}",f"{first}{last[0]}{bv}",
        ]

    # ── nickname variants ──
    if nick:
        patterns.append(nick)
        for bv in birth_variants:
            patterns.append(f"{nick}{bv}")
        patterns += [
            f"{nick}.{last}", f"{nick}_{last}", f"{nick}-{last}",
            f"{first}{nick}", f"{nick}{first}",
        ]

    # ── wife / child variants ──
    for name in [wife, child]:
        if name:
            for bv in birth_variants:
                patterns += [f"{first}{name}{bv}", f"{name}{last}{bv}"]
            patterns += [
                f"{first}{name}", f"{first}.{name}", f"{first}_{name}", f"{first}-{name}",
                f"{name}{last}",  f"{name}.{last}",  f"{name}_{last}",
            ]

    seen = []
    for p in patterns:
        if p and p not in seen:
            seen.append(p)
    return seen


# ═══════════════════════════════════════════════════════
#  OSINT MODULES
# ═══════════════════════════════════════════════════════

def email_osint(email):
    result = {"input": email, "valid_format": False, "domain": None,
              "domain_resolves": False, "domain_ip": None}
    if not re.match(EMAIL_REGEX, email):
        result["google_dorks"] = generate_google_dorks(email=email)
        result["breaches"] = {"checked": False, "note": "Invalid format"}
        result["pastes"]   = {"checked": False, "note": "Invalid format"}
        return result
    result["valid_format"] = True
    domain = email.split("@")[-1]
    result["domain"] = domain
    try:
        result["domain_ip"] = socket.gethostbyname(domain)
        result["domain_resolves"] = True
    except:
        result["domain_resolves"] = False
    console.print("[yellow]Checking HaveIBeenPwned...[/yellow]")
    result["breaches"] = check_email_breaches(email)
    result["pastes"]   = check_email_pastes(email)
    result["google_dorks"] = generate_google_dorks(email=email)
    return result


def phone_osint(phone):
    try:
        number = phonenumbers.parse(phone, None)
        result = {
            "input":     phone,
            "valid":     phonenumbers.is_valid_number(number),
            "possible":  phonenumbers.is_possible_number(number),
            "country_region": geocoder.description_for_number(number, "en"),
            "carrier":        carrier.name_for_number(number, "en"),
            "timezone":       list(timezone.time_zones_for_number(number)),
            "international_format": phonenumbers.format_number(
                number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
        }
    except Exception as e:
        result = {"input": phone, "error": str(e)}
    result["google_dorks"] = generate_google_dorks(phone=phone)
    return result


def ip_osint(ip):
    try:
        url    = f"http://ip-api.com/json/{ip}?fields=status,country,regionName,city,isp,org,as,query,mobile,proxy,hosting"
        result = requests.get(url, timeout=10).json()
        if result.get("proxy"):
            result["_note"] = "⚠️  Proxy/VPN detected"
        if result.get("hosting"):
            result["_note"] = result.get("_note","") + "  |  Hosting/datacenter IP"
    except Exception as e:
        result = {"input": ip, "error": str(e)}
    result["google_dorks"] = generate_google_dorks(ip=ip)
    return result


def username_osint(username, country="global"):
    normalized = normalize_country(country)
    sites      = COUNTRY_SOCIAL_MAP.get(normalized, COUNTRY_SOCIAL_MAP["global"])
    console.print(f"[cyan]  Scanning {len(sites)} platforms concurrently...[/cyan]")
    raw = run_async(run_social_scan_async(username, sites))
    return {"username": username, "country": normalized,
            "social_results": raw, "google_dorks": generate_google_dorks(username=username)}


def full_name_country_osint(first_name, last_name, country, city=None,
                             birth_year=None, wife_name=None, child_name=None, nickname=None):
    normalized = normalize_country(country)
    usernames  = generate_username_patterns(first_name, last_name, birth_year,
                                             wife_name, child_name, nickname)
    results = {
        "first_name": first_name, "last_name": last_name, "country": normalized,
        "city": city, "birth_year": birth_year, "wife_name": wife_name,
        "child_name": child_name, "nickname": nickname,
        "generated_usernames": usernames, "social_scan": {},
        "google_dorks": generate_google_dorks(first_name=first_name, last_name=last_name,
                                              country=normalized, city=city)
    }
    console.print(f"\n[bold yellow]Country:[/bold yellow] {normalized}  |  "
                  f"[bold yellow]City:[/bold yellow] {city or 'N/A'}")
    console.print(f"[bold yellow]Generated {len(usernames)} username patterns[/bold yellow]")

    for username in usernames:
        console.print(f"\n[bold]  ›  Pattern:[/bold] {username}")
        scan = username_osint(username, normalized)
        results["social_scan"][username] = scan
        print_social_table(username, normalized, scan["social_results"])

    print_dorks_table(results["google_dorks"])
    return results


# ═══════════════════════════════════════════════════════
#  EMAIL EXTRACTOR  (Paste / File)
# ═══════════════════════════════════════════════════════

def read_text_from_file(filepath):
    filepath = filepath.strip().strip("'\"")
    if not os.path.exists(filepath):
        console.print(f"[red]File not found:[/red] {filepath}")
        return None, filepath
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        console.print(f"[green]File loaded:[/green] {filepath}  ({len(content)} chars)")
        return content, filepath
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        return None, filepath


def process_and_display_emails(text, source_label):
    emails = extract_emails_from_text(text)
    result = {"source": source_label, "emails_found": emails,
              "count": len(emails), "raw_text_length": len(text)}
    if emails:
        section_header(f"EMAILS FOUND  —  {source_label}")
        table = Table(box=box.DOUBLE_EDGE, border_style="red",
                      show_header=True, header_style="bold yellow")
        table.add_column("#",     style="cyan",  width=4)
        table.add_column("Email", style="green", min_width=40)
        for i, email in enumerate(emails, 1):
            table.add_row(str(i), email)
        console.print(table)
        console.print(f"\n[bold green]Total: {len(emails)} email(s) found[/bold green]")
    else:
        console.print("[red]No emails found.[/red]")
    return result


def manual_google_dork_email_check():
    section_header("EMAIL EXTRACTOR")
    console.print("[cyan][1][/cyan]  Paste text manually  (type DONE to finish)")
    console.print("[cyan][2][/cyan]  Load from file  (provide full path)")
    mode = input("\nChoose mode (1 or 2): ").strip()

    if mode == "1":
        console.print("\n[yellow]Paste your text. Type DONE on a new line when finished.[/yellow]\n")
        lines = []
        while True:
            try:
                line = input()
            except EOFError:
                break
            if line.strip().upper() == "DONE":
                break
            lines.append(line)
        if not lines:
            console.print("[red]No text received.[/red]")
            return {"source": "paste", "emails_found": [], "count": 0, "raw_text_length": 0}
        return process_and_display_emails("\n".join(lines), "manual_paste")

    elif mode == "2":
        console.print("\n[yellow]Examples:[/yellow]")
        console.print("  /home/kali/Desktop/dork.txt")
        console.print("  /home/kali/Downloads/results.txt\n")
        filepath = input("Enter full file path: ").strip()
        text, used_path = read_text_from_file(filepath)
        if text is None:
            return {"source": used_path, "emails_found": [], "count": 0, "raw_text_length": 0}
        return process_and_display_emails(text, f"file:{used_path}")

    else:
        console.print("[red]Invalid choice.[/red]")
        return {"source": "unknown", "emails_found": [], "count": 0, "raw_text_length": 0}


# ═══════════════════════════════════════════════════════
#  REPORT SAVING
# ═══════════════════════════════════════════════════════

def create_report_folder(category):
    folder = os.path.join("osint_reports", category)
    os.makedirs(folder, exist_ok=True)
    return folder


def ask_to_save_txt_report(category, data):
    answer = input("\nSave TXT report? (y/n): ").strip().lower()
    if answer != "y":
        return
    folder    = create_report_folder(category)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filepath  = os.path.join(folder, f"{category}_{timestamp}.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("OSHOOT v4.0  —  REPORT\n")
        f.write("=" * 60 + "\n")
        f.write(f"Category : {category}\n")
        f.write(f"Date     : {datetime.now().isoformat()}\n")
        f.write("=" * 60 + "\n\n")
        f.write(json.dumps(data, indent=4, ensure_ascii=False))
    console.print(f"[green]Report saved:[/green] {filepath}")


def save_full_report():
    REPORT["scan_time"]      = datetime.now().isoformat()
    REPORT["correlations"]   = correlate_findings(REPORT)
    REPORT["identity_score"] = calculate_identity_score(REPORT)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    os.makedirs("osint_reports", exist_ok=True)

    json_path = os.path.join("osint_reports", f"oshoot_report_{timestamp}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(REPORT, f, indent=4, ensure_ascii=False)
    console.print(f"[green]JSON saved:[/green] {json_path}")

    html_path = os.path.join("osint_reports", f"oshoot_report_{timestamp}.html")
    generate_html_report(REPORT, html_path)

    print_correlations_table(REPORT["correlations"])
    print_identity_score(REPORT["identity_score"])


# ═══════════════════════════════════════════════════════
#  MAIN MENU
# ═══════════════════════════════════════════════════════

MENU = """[bold red]
  ┌──────────────────────────────────────────────────────┐
  │                                                      │
  │   INVESTIGATION                                      │
  │   [bold white][1][/bold white]  Email Investigation                         │
  │   [bold white][2][/bold white]  Phone Investigation                         │
  │   [bold white][3][/bold white]  IP Investigation                            │
  │   [bold white][4][/bold white]  Full Name + Country                         │
  │   [bold white][5][/bold white]  Username Investigation                      │
  │                                                      │
  │   ADVANCED                                           │
  │   [bold white][6][/bold white]  WhatsApp Number Check                       │
  │   [bold white][7][/bold white]  Telegram Username Lookup                    │
  │   [bold white][8][/bold white]  Shodan IP Deep Scan                         │
  │   [bold white][9][/bold white]  WHOIS / Domain Investigation                │
  │   [bold white][10][/bold white] Israeli Sources Search                       │
  │   [bold white][11][/bold white] Auto-Open Google Dorks                       │
  │                                                      │
  │   ANALYSIS                                           │
  │   [bold white][12][/bold white] Cross-Vector Correlation                     │
  │   [bold white][13][/bold white] Identity Score                               │
  │                                                      │
  │   REPORTS                                            │
  │   [bold white][14][/bold white] Generate Full Report  (JSON + HTML)          │
  │   [bold white][15][/bold white] Extract Emails  (Paste or File)              │
  │                                                      │
  │   [bold white][0][/bold white]  Exit                                         │
  │                                                      │
  └──────────────────────────────────────────────────────┘
[/bold red]"""


def main():
    print_banner()
    while True:
        console.print(MENU)
        choice = input("  [#MR.OSHOOT#] --> ").strip()

        if choice == "1":
            section_header("EMAIL INVESTIGATION")
            email = input("Enter email: ").strip()
            REPORT["email"] = email_osint(email)
            print_simple_table("Email Details", REPORT["email"])
            print_breach_table(REPORT["email"].get("breaches", {}))
            print_dorks_table(REPORT["email"]["google_dorks"])
            ask_to_save_txt_report("email", REPORT["email"])

        elif choice == "2":
            section_header("PHONE INVESTIGATION")
            phone = input("Enter phone with country code (e.g. +972501234567): ").strip()
            REPORT["phone"] = phone_osint(phone)
            print_simple_table("Phone Details", REPORT["phone"])
            print_dorks_table(REPORT["phone"]["google_dorks"])
            ask_to_save_txt_report("phone", REPORT["phone"])

        elif choice == "3":
            section_header("IP INVESTIGATION")
            ip = input("Enter IP address: ").strip()
            REPORT["ip"] = ip_osint(ip)
            print_simple_table("IP Details", REPORT["ip"])
            if REPORT["ip"].get("_note"):
                console.print(f"[bold red]{REPORT['ip']['_note']}[/bold red]")
            print_dorks_table(REPORT["ip"]["google_dorks"])
            ask_to_save_txt_report("ip", REPORT["ip"])

        elif choice == "4":
            section_header("FULL NAME + COUNTRY INVESTIGATION")
            first_name = input("First name: ").strip()
            last_name  = input("Last name: ").strip()
            country    = input("Country: ").strip()
            city       = input("City (optional, Enter to skip): ").strip() or None
            birth_year = input("Birth year (optional, e.g. 2003): ").strip() or None
            wife_name  = input("Wife name (optional): ").strip() or None
            child_name = input("Child name (optional): ").strip() or None
            nickname   = input("Nickname (optional): ").strip() or None
            REPORT["full_name_country"] = full_name_country_osint(
                first_name=first_name, last_name=last_name, country=country,
                city=city, birth_year=birth_year, wife_name=wife_name,
                child_name=child_name, nickname=nickname)
            ask_to_save_txt_report("full_name_country", REPORT["full_name_country"])

        elif choice == "5":
            section_header("USERNAME INVESTIGATION")
            username = input("Enter username: ").strip()
            country  = input("Country scope (optional, Enter for global): ").strip() or "global"
            REPORT["username"] = username_osint(username=username, country=country)
            print_social_table(username, REPORT["username"]["country"],
                               REPORT["username"]["social_results"])
            print_dorks_table(REPORT["username"]["google_dorks"])
            ask_to_save_txt_report("username", REPORT["username"])

        elif choice == "6":
            section_header("WHATSAPP CHECK")
            phone = input("Enter phone with country code (e.g. +972501234567): ").strip()
            REPORT["whatsapp"] = check_whatsapp(phone)
            print_simple_table("WhatsApp Result", REPORT["whatsapp"])
            ask_to_save_txt_report("whatsapp", REPORT["whatsapp"])

        elif choice == "7":
            section_header("TELEGRAM LOOKUP")
            username = input("Enter Telegram username (without @): ").strip()
            REPORT["telegram"] = telegram_lookup(username)
            print_simple_table("Telegram Result", REPORT["telegram"])
            ask_to_save_txt_report("telegram", REPORT["telegram"])

        elif choice == "8":
            section_header("SHODAN DEEP SCAN")
            ip = input("Enter IP address: ").strip()
            console.print("[yellow]Running Shodan deep scan...[/yellow]")
            REPORT["shodan"] = shodan_lookup(ip)
            print_shodan_table(REPORT["shodan"])
            ask_to_save_txt_report("shodan", REPORT["shodan"])

        elif choice == "9":
            section_header("WHOIS / DOMAIN INVESTIGATION")
            domain = input("Enter domain (e.g. example.co.il): ").strip()
            REPORT["whois"] = domain_whois(domain)
            REPORT["dns"]   = dns_lookup(domain)
            print_whois_table(REPORT["whois"])
            print_simple_table("DNS Lookup", REPORT["dns"])
            ask_to_save_txt_report("whois", REPORT["whois"])

        elif choice == "10":
            section_header("ISRAELI SOURCES")
            query = input("Enter search query (name / phone / email): ").strip()
            city  = input("City (optional, Enter to skip): ").strip() or None
            REPORT["israeli_sources"] = israeli_sources_search(query)
            print_israeli_sources_table(REPORT["israeli_sources"], query)
            dorks    = generate_israeli_dorks(query, city)
            open_now = input("Open top 5 dorks in browser? (y/n): ").strip().lower()
            print_dorks_table(dorks, auto_open=(open_now == "y"))
            ask_to_save_txt_report("israeli_sources", REPORT["israeli_sources"])

        elif choice == "11":
            section_header("AUTO-OPEN GOOGLE DORKS")
            if not REPORT:
                console.print("[red]Run at least one investigation first.[/red]")
            else:
                all_dorks = []
                for key in ["email","phone","ip","username","full_name_country"]:
                    if key in REPORT:
                        all_dorks += REPORT[key].get("google_dorks", [])
                if not all_dorks:
                    console.print("[red]No dorks in current session.[/red]")
                else:
                    console.print(f"[yellow]{len(all_dorks)} total dorks available.[/yellow]")
                    limit = input("How many to open in browser? (default 5): ").strip()
                    limit = int(limit) if limit.isdigit() else 5
                    print_dorks_table(all_dorks[:limit], auto_open=True)

        elif choice == "12":
            if not REPORT:
                console.print("[red]Run at least one investigation first.[/red]")
            else:
                REPORT["correlations"] = correlate_findings(REPORT)
                print_correlations_table(REPORT["correlations"])
                ask_to_save_txt_report("correlations", REPORT["correlations"])

        elif choice == "13":
            if not REPORT:
                console.print("[red]Run at least one investigation first.[/red]")
            else:
                REPORT["identity_score"] = calculate_identity_score(REPORT)
                print_identity_score(REPORT["identity_score"])
                ask_to_save_txt_report("identity_score", REPORT["identity_score"])

        elif choice == "14":
            save_full_report()

        elif choice == "15":
            REPORT["manual_google_dork_emails"] = manual_google_dork_email_check()
            ask_to_save_txt_report("google_dork_emails", REPORT["manual_google_dork_emails"])

        elif choice == "0":
            console.print("\n[bold red]  One shot. One kill.[/bold red]\n")
            break

        else:
            console.print("[red]Invalid choice. Select 0–15.[/red]")


if __name__ == "__main__":
    main()
