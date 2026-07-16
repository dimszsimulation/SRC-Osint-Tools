"""SRC — D2: DNSSEC Checker"""

import dns.resolver, dns.dnssec, dns.rdatatype
from rich.console import Console
from rich.prompt import Prompt
from .utils import section_header, result_table


def run(console: Console, save_history) -> None:
    section_header(console, "🔒 DNSSEC Checker", "Validasi status DNSSEC domain")
    domain = Prompt.ask("[bold cyan]Domain[/bold cyan]").strip()
    if not domain: return

    rows = []
    # Check DNSKEY
    try:
        keys = dns.resolver.resolve(domain, "DNSKEY", lifetime=8)
        rows.append(("DNSKEY Records", f"{len(list(keys))} ditemukan"))
        rows.append(("Status DNSSEC", "[green]✓ DNSSEC Enabled[/green]"))
    except dns.resolver.NoAnswer:
        rows.append(("DNSKEY Records", "Tidak ada"))
        rows.append(("Status DNSSEC", "[red]✗ DNSSEC tidak diaktifkan[/red]"))
    except Exception as e:
        rows.append(("DNSKEY Records", f"Error: {e}"))

    # Check DS record (di parent zone)
    try:
        ds = dns.resolver.resolve(domain, "DS", lifetime=8)
        rows.append(("DS Records (parent)", f"{len(list(ds))} ditemukan"))
    except Exception:
        rows.append(("DS Records (parent)", "Tidak ada / tidak bisa diakses"))

    # Check RRSIG
    try:
        rrsig = dns.resolver.resolve(domain, "RRSIG", lifetime=8)
        rows.append(("RRSIG Signatures", f"{len(list(rrsig))} ditemukan"))
    except Exception:
        rows.append(("RRSIG Signatures", "Tidak ada"))

    result_table(console, f"DNSSEC — {domain}", rows)
    console.print("[dim]DNSSEC memastikan integritas DNS response dengan tanda tangan kriptografi.[/dim]")
    save_history({"module":"DNSSEC Checker","query":domain})
