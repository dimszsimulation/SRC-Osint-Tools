"""SRC — D1: Subdomain Enumeration via Certificate Transparency
Menggunakan crt.sh — log publik SSL certificate (bukan scanning aktif).
"""

from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from rich import box
from .utils import section_header, export_prompt, safe_json


def run(console: Console, save_history) -> None:
    section_header(console, "🗂  Subdomain Enumeration",
                   "Sumber: crt.sh (Certificate Transparency Log — data publik)")

    domain = Prompt.ask("[bold cyan]Domain[/bold cyan]").strip().lstrip("www.").lstrip("https://").lstrip("http://")
    if not domain: return

    console.print(f"\n[cyan]Mengquery crt.sh untuk {domain}...[/cyan]")
    data = safe_json(f"https://crt.sh/?q=%.{domain}&output=json", timeout=20)

    if not data:
        console.print("[yellow]Tidak ada data atau timeout. Coba: https://crt.sh[/yellow]")
        return

    # Deduplicate & clean
    seen: set[str] = set()
    subdomains: list[dict] = []
    for entry in data:
        names = entry.get("name_value","").splitlines()
        for name in names:
            name = name.strip().lstrip("*.")
            if name and name not in seen and domain in name:
                seen.add(name)
                subdomains.append({
                    "subdomain": name,
                    "issuer":    entry.get("issuer_name","N/A")[:50],
                    "logged":    (entry.get("entry_timestamp","") or "")[:10],
                })

    subdomains.sort(key=lambda x: x["subdomain"])

    console.print(f"[green]✓ {len(subdomains)} subdomain unik ditemukan[/green]\n")

    t = Table(title=f"Subdomains — {domain}", box=box.ROUNDED,
              border_style="blue", header_style="bold cyan", show_lines=True)
    t.add_column("No",        width=5,  justify="center")
    t.add_column("Subdomain", style="bold cyan", width=40)
    t.add_column("Issuer",    style="dim white",  width=24)
    t.add_column("Logged",    style="dim",         width=12)

    for i, s in enumerate(subdomains[:50], 1):
        t.add_row(str(i), s["subdomain"], s["issuer"], s["logged"])

    console.print(t)
    if len(subdomains) > 50:
        console.print(f"[dim]... dan {len(subdomains)-50} lainnya — export untuk daftar lengkap.[/dim]")

    console.print("[dim]Sumber: https://crt.sh (Certificate Transparency — Mozilla/Google)[/dim]")
    save_history({"module":"Subdomain Enum","query":domain})
    export_prompt(console, subdomains, f"subdomains_{domain.replace('.','_')}")
