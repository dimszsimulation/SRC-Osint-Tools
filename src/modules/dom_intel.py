"""SRC — D4: Domain Intelligence Full (SPF · DMARC · DKIM · Security Headers)"""

import dns.resolver
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from rich import box
from .utils import section_header, result_table, export_prompt, safe_get


def _txt_record(domain: str, prefix: str = "") -> str | None:
    target = f"{prefix}.{domain}" if prefix else domain
    try:
        for rd in dns.resolver.resolve(target, "TXT", lifetime=6):
            txt = "".join(s.decode() if isinstance(s, bytes) else s for s in rd.strings)
            if prefix == "_dmarc" and "v=DMARC1" in txt: return txt
            if prefix.startswith("_domainkey") and "v=DKIM1" in txt: return txt
            if not prefix and txt.startswith("v=spf1"): return txt
    except Exception:
        pass
    return None


def _check_headers(domain: str) -> dict:
    SEC_HEADERS = [
        "Strict-Transport-Security", "Content-Security-Policy",
        "X-Frame-Options", "X-Content-Type-Options", "Referrer-Policy",
        "Permissions-Policy", "X-XSS-Protection",
    ]
    r = safe_get(f"https://{domain}", timeout=10)
    if not r: return {}
    return {h: r.headers.get(h, "✗ Tidak ada") for h in SEC_HEADERS}


def run(console: Console, save_history) -> None:
    section_header(console, "🏷  Domain Intelligence Full",
                   "SPF · DMARC · DKIM · Security Headers — DNS & HTTP publik")

    domain = Prompt.ask("[bold cyan]Domain[/bold cyan]").strip().lstrip("www.")
    if not domain: return

    # Email security records
    spf   = _txt_record(domain)
    dmarc = _txt_record(domain, "_dmarc")

    # DKIM — coba selector umum
    dkim_selectors = ["default","google","mail","dkim","selector1","selector2","k1","smtp"]
    dkim = None
    dkim_sel = None
    for sel in dkim_selectors:
        d = _txt_record(domain, f"{sel}._domainkey")
        if d:
            dkim = d; dkim_sel = sel; break

    result_table(console, f"Email Security — {domain}", [
        ("SPF",    spf   or "[red]✗ Tidak ditemukan[/red]"),
        ("DMARC",  dmarc[:80]+"..." if dmarc and len(dmarc)>80 else (dmarc or "[red]✗ Tidak ditemukan[/red]")),
        ("DKIM",   f"[{dkim_sel}] {dkim[:60]}..." if dkim else "[yellow]✗ Tidak ditemukan (dicoba 8 selector)[/yellow]"),
        ("Score",  (
            "[green]✓ Lengkap[/green]"    if all([spf,dmarc,dkim]) else
            "[yellow]⚠ Sebagian[/yellow]" if any([spf,dmarc,dkim]) else
            "[red]✗ Tidak ada[/red]"
        )),
    ])

    # Security headers
    console.print("\n[cyan]Mengecek Security Headers...[/cyan]")
    headers = _check_headers(domain)
    if headers:
        t = Table(title=f"Security Headers — {domain}", box=box.ROUNDED,
                  border_style="blue", header_style="bold cyan", show_lines=True)
        t.add_column("Header", style="bold white", width=30)
        t.add_column("Status", style="cyan")
        score = 0
        for h, v in headers.items():
            present = v != "✗ Tidak ada"
            if present: score += 1
            t.add_row(h, f"[green]{v[:60]}[/green]" if present else f"[red]{v}[/red]")
        console.print(t)
        color = "green" if score >= 5 else ("yellow" if score >= 3 else "red")
        console.print(f"[{color}]Security Header Score: {score}/{len(headers)}[/{color}]")

    save_history({"module":"Domain Intel Full","query":domain})
    export_prompt(console, {"domain":domain,"spf":spf,"dmarc":dmarc,"dkim":dkim,"headers":headers},
                  f"domain_intel_{domain.replace('.','_')}")
