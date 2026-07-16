"""SRC — Modul 6: Email Analyzer"""

import re
import dns.resolver
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from rich import box
from .utils import section_header, result_table, export_prompt

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")

PROVIDERS = {
    "gmail.com":"Google Gmail","yahoo.com":"Yahoo Mail","outlook.com":"Microsoft Outlook",
    "hotmail.com":"Microsoft Hotmail","live.com":"Microsoft Live","icloud.com":"Apple iCloud",
    "protonmail.com":"ProtonMail","proton.me":"ProtonMail","tutanota.com":"Tutanota",
    "yandex.com":"Yandex Mail","zoho.com":"Zoho Mail","aol.com":"AOL Mail",
    "gmx.com":"GMX Mail","mail.com":"Mail.com",
}


def _dns_txt(domain: str, prefix: str = "") -> str | None:
    target = f"{prefix}.{domain}" if prefix else domain
    try:
        for rd in dns.resolver.resolve(target, "TXT", lifetime=6):
            txt = "".join(s.decode() if isinstance(s, bytes) else s for s in rd.strings)
            if prefix == "_dmarc" and "v=DMARC1" in txt:
                return txt
            if not prefix and txt.startswith("v=spf1"):
                return txt
    except Exception:
        pass
    return None


def _mx(domain: str) -> list[dict]:
    try:
        return sorted([
            {"priority": rd.preference, "server": str(rd.exchange).rstrip(".")}
            for rd in dns.resolver.resolve(domain, "MX", lifetime=6)
        ], key=lambda x: x["priority"])
    except Exception:
        return []


def run(console: Console, save_history) -> None:
    section_header(console, "📧 Email Analyzer",
                   "Validasi format · MX · SPF · DMARC (DNS publik)")
    email = Prompt.ask("[bold cyan]Email[/bold cyan]").strip().lower()
    if not email or not EMAIL_RE.match(email):
        console.print("[red]Format email tidak valid.[/red]")
        return

    local, domain = email.split("@")
    provider = PROVIDERS.get(domain)
    if not provider:
        tld = domain.split(".")
        for suffix, label in [(".go.id","Pemerintah ID"),(".ac.id","Akademik ID"),
                               (".sch.id","Sekolah ID"),(".or.id","Organisasi ID")]:
            if domain.endswith(suffix): provider = label; break

    result_table(console, "Format Email", [
        ("Email", email), ("Local Part", local), ("Domain", domain),
        ("Provider", provider or "Custom/Unknown"),
        ("Panjang local", str(len(local))),
        ("Alias (+)?", "Ya" if "+" in local else "Tidak"),
    ])

    mx_recs = _mx(domain)
    if mx_recs:
        mt = Table(title=f"MX Records — {domain}", box=box.ROUNDED,
                   border_style="blue", header_style="bold cyan", show_lines=True)
        mt.add_column("Priority", width=10, justify="center")
        mt.add_column("Server", style="cyan")
        for rec in mx_recs:
            mt.add_row(str(rec["priority"]), rec["server"])
        console.print(mt)

    spf   = _dns_txt(domain)
    dmarc = _dns_txt(domain, "_dmarc")
    result_table(console, "Email Security Records", [
        ("SPF",   spf  or "[red]Tidak ditemukan[/red]"),
        ("DMARC", (dmarc[:80]+"...") if dmarc and len(dmarc)>80 else (dmarc or "[red]Tidak ditemukan[/red]")),
        ("Score", "[green]Baik[/green]" if spf and dmarc else ("[yellow]Sebagian[/yellow]" if spf or dmarc else "[red]Lemah[/red]")),
    ])

    save_history({"module": "Email Analyzer", "query": email})
    export_prompt(console, {"email":email,"domain":domain,"mx":mx_recs,"spf":spf,"dmarc":dmarc}, f"email_{domain}")
