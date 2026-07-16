"""SRC — Modul 5: Google Dork Helper"""

import urllib.parse
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from .utils import section_header, export_prompt

TEMPLATES = {
    "1":  ("Site Search",        "site:{t}",                             ["t:Domain"]),
    "2":  ("File Dokumen",       "site:{t} filetype:{ft}",               ["t:Domain","ft:pdf/docx/xlsx"]),
    "3":  ("Cache",              "cache:{t}",                            ["t:URL"]),
    "4":  ("Intitle",            'intitle:"{kw}"',                       ["kw:Kata kunci"]),
    "5":  ("Intext",             'intext:"{kw}"',                        ["kw:Kata kunci"]),
    "6":  ("Inurl",              "inurl:{kw} site:{t}",                  ["kw:Kata","t:Domain"]),
    "7":  ("Related",            "related:{t}",                          ["t:Domain"]),
    "8":  ("Info",               "info:{t}",                             ["t:Domain"]),
    "9":  ("Publik Figur",       '"{n}" site:linkedin.com OR site:twitter.com',["n:Nama"]),
    "10": ("Date Range",         '"{kw}" after:{y1} before:{y2}',        ["kw:Topik","y1:Tahun awal","y2:Tahun akhir"]),
    "11": ("Open Directory",     'site:{t} intitle:"index of"',          ["t:Domain"]),
    "12": ("Custom",             None,                                   []),
}

BASE = "https://www.google.com/search?q="


def run(console: Console, save_history) -> None:
    section_header(console, "🔍 Google Helper", "Generator Google Dork untuk investigasi legal")

    t = Table(title="Template", box=box.ROUNDED, border_style="blue",
              header_style="bold cyan", show_lines=True)
    t.add_column("No", width=4, justify="center", style="bold cyan")
    t.add_column("Nama", style="bold white", width=20)
    t.add_column("Template", style="dim cyan")
    for k, (name, tpl, _) in TEMPLATES.items():
        t.add_row(k, name, tpl or "[italic]custom[/italic]")
    console.print(t)

    choice = Prompt.ask("\n[bold cyan]Pilih template[/bold cyan]", default="1")
    if choice not in TEMPLATES:
        console.print("[red]Tidak valid.[/red]")
        return

    name, tpl, fields = TEMPLATES[choice]
    query = ""

    if choice == "12" or tpl is None:
        query = Prompt.ask("[bold cyan]Masukkan dork custom[/bold cyan]").strip()
    else:
        vals = {}
        for field in fields:
            key, label = field.split(":")
            vals[key] = Prompt.ask(f"  {label}").strip()
        try:
            query = tpl.format(**vals)
        except KeyError as e:
            console.print(f"[red]Field missing: {e}[/red]")
            return

    if not query:
        return

    url = BASE + urllib.parse.quote_plus(query)
    console.print(Panel(
        f"[bold cyan]Query:[/bold cyan]\n[bold white]{query}[/bold white]\n\n"
        f"[bold cyan]URL:[/bold cyan]\n{url}",
        title="[bold]Google Dork[/bold]", border_style="green",
    ))
    console.print(
        "\n[dim]Operator: site: | filetype: | intitle: | intext: | inurl: | "
        "related: | cache: | OR | -exclude | \"exact\"[/dim]"
    )
    save_history({"module": "Google Helper", "query": query})
    export_prompt(console, {"query": query, "url": url}, "google_dork")
