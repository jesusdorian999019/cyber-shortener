#!/usr/bin/env python3
"""
Cyber Shortener CLI - versión mejorada
"""

import sys
import requests
import urllib.parse
import ipaddress
import datetime
import re
from urllib.parse import urlparse

class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'

LOG_FILE = 'cyber_shortener.log'

def print_banner():
    print(f"""{Colors.PURPLE}{Colors.BOLD}
Cyber Shortener CLI v2.0
{Colors.CYAN}URL Shortener + Security Scan{Colors.END}
""")

def log_entry(original_url, short_url, status):
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(LOG_FILE, 'a') as f:
        f.write(f"[{timestamp}] {original_url} -> {short_url} | {status}\n")

def validate_url(url):
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ('http', 'https'):
            return False, "Solo HTTP/HTTPS"
        if not parsed.netloc:
            return False, "Sin dominio"
        return True, "OK"
    except:
        return False, "Error URL"

def scan_url(url):
    parsed = urlparse(url)
    host = parsed.hostname.lower() if parsed.hostname else ""
    risks = []

    try:
        ipaddress.ip_address(host)
        risks.append("Uso de IP")
    except:
        pass

    if len(host) > 30:
        risks.append("Dominio largo")

    if re.search(r'[!@#$%^&*()+]', host):
        risks.append("Caracteres raros")

    return risks

def shorten_url(url):
    try:
        api = f"https://is.gd/create.php?format=simple&url={urllib.parse.quote(url)}"
        r = requests.get(api, timeout=10)
        r.raise_for_status()
        return r.text.strip()
    except Exception as e:
        raise Exception(f"Error API: {e}")

def main():
    print_banner()

    if len(sys.argv) > 1:
        urls = sys.argv[1:]
    else:
        urls = []
        while True:
            url = input(f"{Colors.BLUE}URL> {Colors.END}")
            if not url:
                break
            urls.append(url)

    for url in urls:
        print(f"\n{Colors.BOLD}Analizando:{Colors.END} {url}")

        valid, msg = validate_url(url)
        if not valid:
            print(f"{Colors.RED}Error: {msg}{Colors.END}")
            continue

        risks = scan_url(url)
        if risks:
            print(f"{Colors.YELLOW}Riesgos:{Colors.END}")
            for r in risks:
                print(f"- {r}")
            if input("Continuar? (s/N): ").lower() != 's':
                continue

        try:
            short = shorten_url(url)
            print(f"{Colors.GREEN}Link corto:{Colors.END} {short}")
            log_entry(url, short, "OK")
        except Exception as e:
            print(f"{Colors.RED}{e}{Colors.END}")

if __name__ == "__main__":
    main()