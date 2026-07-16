"""SRC — N2: Reverse DNS (PTR lookup)"""

import socket
import dns.resolver
import dns.reversename
from rich.console import Console
from rich.prompt import Prompt
from .utils import section_header, result_table, export_prompt


def run(console: Console, save_history) -> None:
    section_header(console, "🔁 Reverse DNS", "PTR record lookup — data DNS publik")
    ip = Prompt.ask("[bold cyan]IP Address[/bold cyan]").strip()
    if not ip: return

    results = {}
    # Method 1: socket
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        results["Hostname (socket)"] = hostname
    except Exception:
        results["Hostname (socket)"] = "N/A"

    # Method 2: DNS PTR
    try:
        rev = dns.reversename.from_address(ip)
        ptr = str(dns.resolver.resolve(rev, "PTR", lifetime=6)[0]).rstrip(".")
        results["PTR Record"] = ptr
    except Exception:
        results["PTR Record"] = "N/A"

    # Forward confirm
    hostname = results.get("PTR Record") or results.get("Hostname (socket)")
    if hostname and hostname != "N/A":
        try:
            fwd = socket.gethostbyname(hostname)
            results["Forward Confirm"] = (
                f"{fwd} ✓ Match" if fwd == ip else f"{fwd} ✗ Mismatch"
            )
        except Exception:
            results["Forward Confirm"] = "N/A"

    rows = [("IP", ip)] + [(k, v) for k, v in results.items()]
    result_table(console, f"Reverse DNS — {ip}", rows)
    save_history({"module":"Reverse DNS","query":ip})
    export_prompt(console, {"ip":ip, **results}, f"rdns_{ip.replace('.','_')}")
