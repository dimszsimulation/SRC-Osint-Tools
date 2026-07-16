# NAME: IP Info Quick
# DESC: Lookup info IP publik via ipapi.co
# VERSION: 1.0
# AUTHOR: DimszMC

"""
Plugin contoh kedua — IP info singkat.
Template ini bisa kamu duplikasi untuk modul baru.
"""

import requests
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt
from rich import box


def run(console: Console, save_history) -> None:
    console.print("\n[bold cyan]🌍 IP Info Quick Plugin[/bold cyan]\n")

    ip = Prompt.ask("[bold cyan]IP Address[/bold cyan] (kosong = IP kamu)").strip()
    url = f"https://ipapi.co/{ip}/json/" if ip else "https://ipapi.co/json/"

    console.print("[dim]Mengambil data...[/dim]")
    try:
        r = requests.get(url, timeout=8,
                         headers={"User-Agent": "SRC-Plugin/1.0"})
        data = r.json()
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        return

    t = Table(title="IP Info", box=box.ROUNDED, border_style="blue",
              header_style="bold cyan", show_lines=True)
    t.add_column("Field", style="bold white", width=18)
    t.add_column("Value", style="cyan")

    fields = [
        ("IP", "ip"), ("City", "city"), ("Region", "region"),
        ("Country", "country_name"), ("ISP", "org"), ("ASN", "asn"),
        ("Timezone", "timezone"), ("Currency", "currency"),
    ]
    for label, key in fields:
        t.add_row(label, str(data.get(key, "N/A")))

    console.print(t)
    save_history({"module": "Plugin:IP Quick", "query": data.get("ip", ip)})
