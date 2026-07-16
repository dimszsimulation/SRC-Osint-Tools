"""SRC — Modul 4: TikTok Public Analyzer (oEmbed API resmi)"""

import re
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from .utils import section_header, result_table, export_prompt, safe_json


def run(console: Console, save_history) -> None:
    section_header(console, "🎵 TikTok Public Analyzer",
                   "Menggunakan TikTok oEmbed API resmi — tidak scraping")
    username = Prompt.ask("[bold cyan]Username TikTok[/bold cyan] (@ opsional)").strip().lstrip("@")
    if not username: return
    if not re.match(r"^[a-zA-Z0-9_.]{2,24}$", username):
        console.print("[red]Format username tidak valid.[/red]")
        return

    profile_url = f"https://www.tiktok.com/@{username}"
    console.print(f"\n[cyan]Menghubungi oEmbed API untuk @{username}...[/cyan]")
    data = safe_json(f"https://www.tiktok.com/oembed?url={profile_url}")

    if data:
        rows = [
            ("Username",       f"@{username}"),
            ("Nama Tampilan",  data.get("author_name","N/A")),
            ("Author URL",     data.get("author_url","N/A")),
            ("Provider",       data.get("provider_name","TikTok")),
            ("Tipe",           data.get("type","N/A")),
            ("Profile URL",    profile_url),
        ]
    else:
        rows = [
            ("Username",   f"@{username}"),
            ("Status",     "oEmbed tidak tersedia (akun privat/tidak ada video publik)"),
            ("Profile URL", profile_url),
        ]
    result_table(console, f"TikTok — @{username}", rows)
    console.print(Panel(f"[cyan]🔗[/cyan] {profile_url}\n[dim]Developer API: https://developers.tiktok.com[/dim]",
                        border_style="blue"))
    save_history({"module": "TikTok Analyzer", "query": f"@{username}"})
    export_prompt(console, dict(rows), f"tiktok_{username}")
