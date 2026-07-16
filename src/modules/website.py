"""SRC — Modul 2: Website OSINT (WHOIS · DNS · SSL · Headers)"""

import ssl, socket
import whois
import dns.resolver
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich import box
from .utils import section_header, result_table, export_prompt, safe_get


def _whois(console, domain):
    console.print("\n[bold cyan]WHOIS Lookup...[/bold cyan]")
    try:
        w = whois.whois(domain)
        def _s(v): return str(v[0] if isinstance(v, list) else v)[:80] if v else "N/A"
        rows = [
            ("Registrar",   _s(w.registrar)),
            ("Status",      _s(w.status)),
            ("Dibuat",      _s(w.creation_date)),
            ("Expired",     _s(w.expiration_date)),
            ("Updated",     _s(w.updated_date)),
            ("Name Server", ", ".join(w.name_servers[:3]) if isinstance(w.name_servers, list) else _s(w.name_servers)),
            ("Org",         _s(w.org)),
            ("Country",     _s(w.country)),
        ]
        result_table(console, f"WHOIS — {domain}", rows)
        return {"whois": {r[0]: r[1] for r in rows}}
    except Exception as e:
        console.print(f"[red]WHOIS gagal: {e}[/red]")
        return {}


def _dns(console, domain):
    console.print("\n[bold cyan]DNS Lookup...[/bold cyan]")
    t = Table(title=f"DNS — {domain}", box=box.ROUNDED,
              border_style="blue", header_style="bold cyan", show_lines=True)
    t.add_column("Type", style="bold white", width=8)
    t.add_column("Record", style="cyan")
    results = {}
    for rtype in ["A","AAAA","MX","NS","TXT","CNAME","SOA"]:
        try:
            for rd in dns.resolver.resolve(domain, rtype, lifetime=5):
                v = str(rd)
                t.add_row(rtype, v)
                results.setdefault(rtype, []).append(v)
        except Exception:
            pass
    console.print(t)
    return {"dns": results}


def _ssl(console, domain):
    console.print("\n[bold cyan]SSL Certificate...[/bold cyan]")
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=domain) as s:
            s.settimeout(8); s.connect((domain, 443))
            cert = s.getpeercert()
        subj   = dict(x[0] for x in cert.get("subject", []))
        issuer = dict(x[0] for x in cert.get("issuer", []))
        san    = cert.get("subjectAltName", [])
        rows = [
            ("CN",      subj.get("commonName","N/A")),
            ("Org",     subj.get("organizationName","N/A")),
            ("Issuer",  issuer.get("organizationName","N/A")),
            ("Berlaku", cert.get("notBefore","N/A")),
            ("Expired", cert.get("notAfter","N/A")),
            ("SAN",     ", ".join(v for _,v in san[:4])),
            ("Version", cert.get("version","N/A")),
        ]
        result_table(console, f"SSL — {domain}", rows)
        return {"ssl": {r[0]: r[1] for r in rows}}
    except Exception as e:
        console.print(f"[yellow]SSL: {e}[/yellow]")
        return {}


def _headers(console, url):
    console.print("\n[bold cyan]HTTP Headers...[/bold cyan]")
    if not url.startswith(("http://","https://")):
        url = "https://" + url
    r = safe_get(url)
    if not r:
        console.print("[red]Tidak dapat terhubung.[/red]")
        return {}
    SECURITY_HEADERS = [
        "Strict-Transport-Security","Content-Security-Policy","X-Frame-Options",
        "X-Content-Type-Options","Referrer-Policy","Permissions-Policy",
        "X-XSS-Protection","Access-Control-Allow-Origin","Server","X-Powered-By",
    ]
    t = Table(title=f"Headers — {url[:50]}", box=box.ROUNDED,
              border_style="blue", header_style="bold cyan", show_lines=True)
    t.add_column("Header", style="bold white", width=30)
    t.add_column("Nilai", style="cyan")
    data = {}
    for h in SECURITY_HEADERS:
        v = r.headers.get(h)
        t.add_row(h, v or "[dim]—[/dim]")
        data[h] = v or "—"
    console.print(t)
    score = sum(1 for h in SECURITY_HEADERS[:7] if r.headers.get(h))
    color = "green" if score >= 5 else ("yellow" if score >= 3 else "red")
    console.print(f"[{color}]Security Score: {score}/7[/{color}]  |  Status: {r.status_code}")
    return {"headers": data, "status": r.status_code}


def run(console: Console, save_history) -> None:
    section_header(console, "🌐 Website OSINT", "WHOIS · DNS · SSL · HTTP Headers")
    raw = Prompt.ask("[bold cyan]Domain / URL[/bold cyan]").strip()
    if not raw: return
    domain = raw.replace("https://","").replace("http://","").split("/")[0].strip()

    save_history({"module": "Website OSINT", "query": domain})
    all_data = {}

    do_all = Confirm.ask("Jalankan semua analisis?", default=True)
    if do_all or Confirm.ask("WHOIS?", default=True):   all_data.update(_whois(console, domain))
    if do_all or Confirm.ask("DNS?", default=True):     all_data.update(_dns(console, domain))
    if do_all or Confirm.ask("SSL?", default=True):     all_data.update(_ssl(console, domain))
    if do_all or Confirm.ask("Headers?", default=True): all_data.update(_headers(console, raw))

    export_prompt(console, all_data, f"website_{domain}")
