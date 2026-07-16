"""SRC — C1: Certificate Intelligence (SSL Chain · TLS · Issuer · Expiry)"""

import ssl, socket
from datetime import datetime
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from .utils import section_header, result_table, export_prompt


def _get_cert_chain(hostname: str) -> list[dict]:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    chain = []
    try:
        with ctx.wrap_socket(socket.socket(), server_hostname=hostname) as s:
            s.settimeout(10)
            s.connect((hostname, 443))
            # Get the peer cert
            pem = s.getpeercert(binary_form=False)
            chain.append(pem)
            # Get cipher info
            cipher = s.cipher()
            tls_ver = s.version()
        return chain, cipher, tls_ver
    except Exception as e:
        return [], None, str(e)


def _parse_date(dt_str: str) -> tuple[datetime | None, str]:
    """Parse SSL date string, return (datetime, days_str)."""
    try:
        dt = datetime.strptime(dt_str, "%b %d %H:%M:%S %Y %Z")
        delta = dt - datetime.utcnow()
        days = delta.days
        status = (f"[green]{days} hari lagi[/green]" if days > 30 else
                  f"[yellow]{days} hari lagi ⚠[/yellow]" if days > 0 else
                  f"[red]EXPIRED {abs(days)} hari lalu[/red]")
        return dt, status
    except Exception:
        return None, dt_str


def run(console: Console, save_history) -> None:
    section_header(console, "📜 Certificate Intelligence",
                   "SSL Chain · TLS Version · Issuer · Expiry")

    domain = Prompt.ask("[bold cyan]Domain[/bold cyan]").strip()
    if not domain: return
    domain = domain.replace("https://","").replace("http://","").split("/")[0]

    console.print(f"\n[cyan]Mengambil sertifikat SSL dari {domain}...[/cyan]")

    try:
        ctx_full = ssl.create_default_context()
        with ctx_full.wrap_socket(socket.socket(), server_hostname=domain) as s:
            s.settimeout(10)
            s.connect((domain, 443))
            cert    = s.getpeercert()
            cipher  = s.cipher()
            tls_ver = s.version()
    except ssl.SSLCertVerificationError as e:
        console.print(f"[red]SSL Verification Error: {e}[/red]")
        return
    except Exception as e:
        console.print(f"[red]Gagal koneksi: {e}[/red]")
        return

    # Parse cert fields
    subject = dict(x[0] for x in cert.get("subject",[]))
    issuer  = dict(x[0] for x in cert.get("issuer", []))
    san     = cert.get("subjectAltName", [])
    not_before = cert.get("notBefore","")
    not_after  = cert.get("notAfter","")
    _, expire_status = _parse_date(not_after)

    san_list = [v for _, v in san[:8]]

    result_table(console, f"SSL Certificate — {domain}", [
        ("Domain (CN)",   subject.get("commonName","N/A")),
        ("Organisasi",    subject.get("organizationName","N/A")),
        ("Issuer (CA)",   issuer.get("organizationName","N/A")),
        ("Issuer CN",     issuer.get("commonName","N/A")),
        ("Issuer Country",issuer.get("countryName","N/A")),
        ("Berlaku Dari",  not_before),
        ("Berlaku Sampai",not_after),
        ("Status Expiry", expire_status),
        ("Serial Number", cert.get("serialNumber","N/A")),
        ("Versi Cert",    str(cert.get("version","N/A"))),
    ])

    result_table(console, "TLS Connection Info", [
        ("TLS Version",  tls_ver or "N/A"),
        ("Cipher Suite", cipher[0] if cipher else "N/A"),
        ("Key Bits",     str(cipher[2]) if cipher and len(cipher)>2 else "N/A"),
    ])

    if san_list:
        t = Table(title="Subject Alternative Names (SAN)", box=box.SIMPLE,
                  header_style="bold cyan", show_lines=False)
        t.add_column("No", width=4, justify="center")
        t.add_column("Domain", style="cyan")
        for i, name in enumerate(san_list, 1):
            t.add_row(str(i), name)
        if len(san) > 8:
            t.add_row("...", f"dan {len(san)-8} lainnya")
        console.print(t)

    # Security assessment
    warnings = []
    if tls_ver in ("SSLv2","SSLv3","TLSv1","TLSv1.1"):
        warnings.append(f"[red]⚠ TLS {tls_ver} sudah tidak aman — seharusnya TLS 1.2+[/red]")
    if cipher and "RC4" in cipher[0]:
        warnings.append("[red]⚠ RC4 cipher sudah tidak aman[/red]")

    if warnings:
        console.print(Panel("\n".join(warnings), title="[bold red]Security Warnings[/bold red]",
                            border_style="red"))
    else:
        console.print("[green]✓ Tidak ada security warning kritis[/green]")

    save_history({"module":"Cert Intelligence","query":domain})
    export_prompt(console, {
        "domain":domain,"subject":subject,"issuer":issuer,
        "not_before":not_before,"not_after":not_after,
        "tls":tls_ver,"cipher":cipher[0] if cipher else None,
        "san":san_list,
    }, f"cert_{domain.replace('.','_')}")
