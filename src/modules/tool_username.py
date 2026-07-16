"""SRC — T3: Username OSINT
Mengecek ketersediaan username di platform publik menggunakan HTTP HEAD/GET.
Hanya memeriksa apakah halaman profil publik ada (status code HTTP).
Tidak login, tidak scrape data, tidak bypass autentikasi.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn
from rich import box
from .utils import section_header, export_prompt, safe_get

# Platform dengan URL profil publik
PLATFORMS: dict[str, str] = {
    "GitHub":      "https://github.com/{u}",
    "Twitter/X":   "https://twitter.com/{u}",
    "Instagram":   "https://www.instagram.com/{u}/",
    "TikTok":      "https://www.tiktok.com/@{u}",
    "YouTube":     "https://www.youtube.com/@{u}",
    "Reddit":      "https://www.reddit.com/user/{u}",
    "LinkedIn":    "https://www.linkedin.com/in/{u}",
    "Pinterest":   "https://www.pinterest.com/{u}/",
    "Twitch":      "https://www.twitch.tv/{u}",
    "SoundCloud":  "https://soundcloud.com/{u}",
    "Medium":      "https://medium.com/@{u}",
    "Dev.to":      "https://dev.to/{u}",
    "GitLab":      "https://gitlab.com/{u}",
    "Keybase":     "https://keybase.io/{u}",
    "Steam":       "https://steamcommunity.com/id/{u}",
    "Pastebin":    "https://pastebin.com/u/{u}",
    "Gravatar":    "https://en.gravatar.com/{u}",
    "Hackerrank":  "https://www.hackerrank.com/{u}",
    "Codepen":     "https://codepen.io/{u}",
    "Behance":     "https://www.behance.net/{u}",
}


def _check(platform: str, url: str) -> tuple[str, str, str, str]:
    """Return (platform, url, status_label, color)."""
    r = safe_get(url, timeout=8)
    if r is None:
        return platform, url, "Timeout", "dim"
    if r.status_code == 200:
        return platform, url, "✓ Ditemukan", "green"
    elif r.status_code == 404:
        return platform, url, "✗ Tidak ada", "red"
    elif r.status_code in (301, 302, 307, 308):
        return platform, url, "→ Redirect", "yellow"
    elif r.status_code == 403:
        return platform, url, "⚠ Private/Block", "yellow"
    else:
        return platform, url, f"HTTP {r.status_code}", "dim"


def run(console: Console, save_history) -> None:
    section_header(console, "👤 Username OSINT",
                   "Cek ketersediaan username di platform publik (HTTP check)")

    console.print(
        "[dim]Modul ini hanya mengecek apakah halaman profil publik dapat diakses.\n"
        "Tidak login, tidak mengambil data pribadi, tidak scraping.[/dim]\n"
    )
    username = Prompt.ask("[bold cyan]Username[/bold cyan]").strip().lstrip("@")
    if not username: return

    console.print(f"\n[cyan]Mengecek @{username} di {len(PLATFORMS)} platform...[/cyan]\n")

    results = []
    with Progress(
        SpinnerColumn(style="cyan"),
        TextColumn("[dim]{task.description}[/dim]"),
        BarColumn(bar_width=30, style="blue"),
        TextColumn("[cyan]{task.completed}/{task.total}[/cyan]"),
        console=console, transient=True,
    ) as progress:
        task = progress.add_task("Checking...", total=len(PLATFORMS))
        with ThreadPoolExecutor(max_workers=10) as ex:
            futures = {
                ex.submit(_check, plat, url.format(u=username)): plat
                for plat, url in PLATFORMS.items()
            }
            for fut in as_completed(futures):
                results.append(fut.result())
                progress.advance(task)

    results.sort(key=lambda x: (x[2] != "✓ Ditemukan", x[0]))

    found = [r for r in results if r[2] == "✓ Ditemukan"]
    console.print(f"[green bold]✓ Ditemukan di {len(found)}/{len(PLATFORMS)} platform[/green bold]\n")

    t = Table(title=f"Username Check — @{username}", box=box.ROUNDED,
              border_style="blue", header_style="bold cyan", show_lines=True)
    t.add_column("Platform",  style="bold white", width=16)
    t.add_column("Status",    width=18)
    t.add_column("URL",       style="dim cyan")

    for plat, url, status, color in results:
        t.add_row(plat, f"[{color}]{status}[/{color}]", url)
    console.print(t)

    save_history({"module":"Username OSINT","query":f"@{username}"})
    export_data = [{"platform":r[0],"url":r[1],"status":r[2]} for r in results]
    export_prompt(console, export_data, f"username_{username}")
