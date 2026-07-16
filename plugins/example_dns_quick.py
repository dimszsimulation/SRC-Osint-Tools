# NAME: DNS Quick Lookup
# DESC: Plugin contoh — query DNS A record cepat
# VERSION: 1.0
# AUTHOR: DimszMC
# USAGE: Pilih plugin ini dari Plugin Manager (P)

"""
Ini adalah contoh plugin SRC v2.0.
Salin file ini dan modifikasi untuk membuat plugin sendiri.

Aturan plugin:
1. File harus berakhiran .py di folder plugins/
2. Baris komentar NAME/DESC/VERSION di 10 baris pertama
3. Harus ada fungsi: def run(console, save_history)
4. Gunakan 'from rich.console import Console' untuk output
5. Tidak boleh melanggar kebijakan OSINT SRC
"""

import dns.resolver
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt
from rich import box


def run(console: Console, save_history) -> None:
    """Entry point plugin — dipanggil oleh Plugin Manager."""
    console.print("\n[bold cyan]⚡ DNS Quick Lookup Plugin[/bold cyan]\n")

    domain = Prompt.ask("[bold cyan]Domain[/bold cyan]").strip()
    if not domain:
        return

    t = Table(
        title=f"DNS A/AAAA — {domain}",
        box=box.ROUNDED,
        border_style="blue",
        header_style="bold cyan",
        show_lines=True,
    )
    t.add_column("Type", style="bold white", width=8)
    t.add_column("IP Address", style="cyan")

    for rtype in ["A", "AAAA"]:
        try:
            for rd in dns.resolver.resolve(domain, rtype, lifetime=6):
                t.add_row(rtype, str(rd))
        except Exception:
            pass

    console.print(t)
    save_history({"module": "Plugin:DNS Quick", "query": domain})
