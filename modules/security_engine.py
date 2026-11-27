import socket
import ssl
import urllib.request
import urllib.error
from datetime import datetime, timezone
from urllib.parse import urlparse
from pathlib import Path

import dns.resolver

SECURITY_HEADERS = {
    "Strict-Transport-Security": 10,
    "Content-Security-Policy": 15,
    "X-Frame-Options": 10,
    "X-Content-Type-Options": 10,
    "Referrer-Policy": 5,
    "Permissions-Policy": 5,
}

RECORD_TYPES = ["A", "AAAA", "MX", "NS", "TXT", "SOA", "CAA"]


def valid_domain(domain):
    import re
    return bool(re.fullmatch(
        r"(?=.{1,253}$)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}",
        domain
    ))


def dns_lookup(domain):
    domain = domain.strip()

    if not valid_domain(domain):
        raise ValueError("Invalid domain name.")

    resolver = dns.resolver.Resolver()
    resolver.timeout = 4
    resolver.lifetime = 8

    output = [
        "CYBER WORKSTATION - DNS INTELLIGENCE",
        f"Domain: {domain}",
        f"Time: {datetime.now().isoformat(timespec='seconds')}",
    ]

    for record in RECORD_TYPES:
        output.append(f"\n===== {record} RECORDS =====")
        try:
            answers = resolver.resolve(domain, record)
            output.extend(str(item) for item in answers)
        except dns.resolver.NoAnswer:
            output.append("No records returned.")
        except dns.resolver.NXDOMAIN:
            output.append("Domain does not exist.")
        except Exception as error:
            output.append(f"Lookup unavailable: {error}")

    return "\n".join(output)


def inspect_website(address):
    address = address.strip()

    if "://" not in address:
        address = "https://" + address

    parsed = urlparse(address)

    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Enter a valid HTTPS website.")

    if parsed.username or parsed.password:
        raise ValueError("Credentials in URLs are not allowed.")

    host = parsed.hostname

    if len(host) > 253:
        raise ValueError("Invalid hostname.")

    output = [
        "CYBER WORKSTATION - WEBSITE SECURITY",
        f"Website: {host}",
        f"Time: {datetime.now().isoformat(timespec='seconds')}",
    ]

    score = 0

    output.append("\n===== HTTPS SECURITY HEADERS =====")

    try:
        request = urllib.request.Request(
            address,
            method="HEAD",
            headers={"User-Agent": "CyberWorkstation-Android/1.0"}
        )

        try:
            response = urllib.request.urlopen(request, timeout=12)
        except urllib.error.HTTPError as error:
            response = error

        output.append(f"HTTP status: {response.status}")

        for name, points in SECURITY_HEADERS.items():
            value = response.headers.get(name)
            if value:
                score += points
                output.append(f"[PRESENT] {name}: {value}")
            else:
                output.append(f"[MISSING] {name}")

        response.close()

    except Exception as error:
        output.append(f"HTTP inspection failed: {error}")

    output.append("\n===== TLS CERTIFICATE =====")

    try:
        context = ssl.create_default_context()

        with socket.create_connection((host, 443), timeout=12) as sock:
            with context.wrap_socket(sock, server_hostname=host) as secure:
                cert = secure.getpeercert()
                expiry = datetime.strptime(
                    cert["notAfter"], "%b %d %H:%M:%S %Y %Z"
                ).replace(tzinfo=timezone.utc)

                days = (expiry - datetime.now(timezone.utc)).days

                output.append(f"TLS version: {secure.version()}")
                output.append(f"Cipher: {secure.cipher()}")
                output.append(f"Expiry: {expiry.isoformat()}")
                output.append(f"Days remaining: {days}")

                if days >= 0:
                    score += 30
                    output.append("[PASS] Certificate is currently valid.")
                else:
                    output.append("[FAIL] Certificate expired.")

                if days <= 30:
                    output.append("[WARNING] Certificate expires within 30 days.")

    except Exception as error:
        output.append(f"[FAIL] TLS inspection: {error}")

    output.append("\n===== HTTP REDIRECT =====")

    try:
        request = urllib.request.Request(
            "http://" + host + "/",
            method="HEAD",
            headers={"User-Agent": "CyberWorkstation-Android/1.0"}
        )

        try:
            response = urllib.request.urlopen(request, timeout=12)
            destination = response.geturl()
            response.close()
        except urllib.error.HTTPError as error:
            destination = error.geturl()

        output.append(f"Destination: {destination}")

        if destination.startswith("https://"):
            score += 15
            output.append("[PASS] Redirects to HTTPS.")
        else:
            output.append("[WARNING] HTTPS redirect not confirmed.")

    except Exception as error:
        output.append(f"Redirect inspection unavailable: {error}")

    output.append("\n===== SECURITY SCORE =====")
    output.append(f"Score: {score}/100")

    rating = (
        "GOOD CONFIGURATION" if score >= 80 else
        "FAIR CONFIGURATION" if score >= 60 else
        "NEEDS IMPROVEMENT" if score >= 40 else
        "WEAK CONFIGURATION"
    )

    output.append(f"Rating: {rating}")
    output.append(
        "\nNOTE: Limited external configuration assessment, "
        "not a complete penetration test."
    )

    return "\n".join(output)


def save_report(report, directory):
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    destination = path / f"REPORT_{stamp}.txt"
    destination.write_text(report, encoding="utf-8")

    return str(destination)
