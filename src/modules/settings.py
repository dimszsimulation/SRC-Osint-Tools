"""
SRC v2.1 — Settings & About
Modul baru: tidak mengubah modul existing manapun.
"""

import sys
import json
from pathlib import Path
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich import box

ROOT_DIR     = Path(__file__).parent.parent.parent
CONFIG_DIR   = ROOT_DIR / "config"
SETTINGS_FILE = CONFIG_DIR / "settings.json"
HISTORY_FILE  = CONFIG_DIR / "history.json"
STATS_FILE    = CONFIG_DIR / "stats.json"

VERSION    = "2.1"
DEVELOPER  = "DimszMC"
GITHUB     = "https://github.com/dimszmc"
LICENSE_TXT = "MIT License"


# ─── Settings I/O ────────────────────────────────────────────────────────────

def _load_settings() -> dict:
    defaults = {
        "version": VERSION, "developer": DEVELOPER, "github": GITHUB,
        "theme": "cyber_dark", "language": "id",
        "timeout_default": 12, "max_history": 200,
        "export_format_default": "json", "auto_export": False,
        "show_disclaimer": True, "max_threads": 10, "dns_lifetime": 6,
        "user_agent": f"SRC-OSINT/{VERSION} (github.com/dimszmc; educational use)",
        "storage_path": "", "storage_mode": "internal",
    }
    if SETTINGS_FILE.exists():
        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            defaults.update(data)
            return defaults
        except Exception:
            pass
    return defaults


def _save_settings(s: dict) -> None:
    SETTINGS_FILE.write_text(json.dumps(s, indent=2, ensure_ascii=False),
                             encoding="utf-8")


def get_storage_root() -> Path:
    """Kembalikan path storage aktif berdasarkan settings."""
    s = _load_settings()
    mode = s.get("storage_mode", "internal")
    custom = s.get("storage_path", "").strip()

    if mode == "internal" or not custom:
        return ROOT_DIR
    p = Path(custom)
    if p.exists():
        return p
    return ROOT_DIR  # fallback


# ─── Sub-menu: Storage ───────────────────────────────────────────────────────

def _menu_storage(console: Console, s: dict) -> dict:
    console.print(Panel(
        "[bold cyan]Custom Storage Path[/bold cyan]\n"
        "[dim]Pilih lokasi penyimpanan untuk exports/, logs/, history, reports/, json/[/dim]",
        border_style="blue", padding=(0, 2)
    ))

    current_mode = s.get("storage_mode", "internal")
    current_path = s.get("storage_path", "") or str(ROOT_DIR)

    console.print(f"  [dim]Mode saat ini :[/dim] [cyan]{current_mode}[/cyan]")
    console.print(f"  [dim]Path saat ini :[/dim] [cyan]{current_path}[/cyan]\n")

    # Preset options
    TERMUX_HOME   = Path.home()
    ANDROID_INT   = Path("/sdcard")
    ANDROID_DOWN  = Path("/sdcard/Download/SRC")

    options = [
        ("1", "Internal Termux",         str(ROOT_DIR),      "internal"),
        ("2", "Home Termux (~)",          str(TERMUX_HOME / "SRC_data"), "termux_home"),
        ("3", "Internal Storage Android", str(ANDROID_INT / "SRC"),     "android_internal"),
        ("4", "Download Android",         str(ANDROID_DOWN), "android_download"),
        ("5", "Folder Custom",            None,              "custom"),
        ("0", "Batal",                    None,              None),
    ]

    t = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    t.add_column("K", style="bold cyan", width=3)
    t.add_column("Label", style="bold white", width=26)
    t.add_column("Path", style="dim cyan")
    for key, label, path, _ in options:
        t.add_row(key, label, path or "─ masukkan manual ─")
    console.print(t)

    choice = Prompt.ask("[bold cyan]Pilih[/bold cyan]",
                        choices=["0","1","2","3","4","5"], default="0")

    if choice == "0":
        return s

    chosen_opt = next(o for o in options if o[0] == choice)
    _, label, preset_path, mode = chosen_opt

    if choice == "5":
        custom_input = Prompt.ask("[bold cyan]Masukkan path folder[/bold cyan]").strip()
        if not custom_input:
            console.print("[yellow]Dibatalkan.[/yellow]")
            return s
        target = Path(custom_input)
        mode = "custom"
    else:
        target = Path(preset_path)

    # Coba buat folder
    try:
        for sub in ["exports", "logs", "reports", "json"]:
            (target / sub).mkdir(parents=True, exist_ok=True)
        console.print(f"[green]✓ Folder dibuat: {target}[/green]")
        s["storage_path"] = str(target)
        s["storage_mode"] = mode
        _save_settings(s)
        console.print(f"[green]✓ Storage path disimpan → {target}[/green]")
    except PermissionError:
        console.print(f"[red]✗ Tidak ada izin menulis ke {target}[/red]")
        console.print("[dim]Untuk /sdcard di Termux: jalankan termux-setup-storage[/dim]")

    return s


# ─── Sub-menu: Theme ─────────────────────────────────────────────────────────

def _menu_theme(console: Console, s: dict) -> dict:
    THEMES = {
        "1": ("cyber_dark",   "Cyan/Blue dark — default"),
        "2": ("matrix_green", "Green on black"),
        "3": ("sunset_red",   "Red/Orange dark"),
        "4": ("minimal_white","Minimal white (terminal terang)"),
    }
    t = Table(box=box.SIMPLE, show_header=False, padding=(0,1))
    t.add_column("K", style="bold cyan", width=3)
    t.add_column("Tema", style="bold white", width=16)
    t.add_column("Deskripsi", style="dim white")
    for k, (name, desc) in THEMES.items():
        mark = " [cyan]← aktif[/cyan]" if name == s.get("theme") else ""
        t.add_row(k, name + mark, desc)
    console.print(t)

    choice = Prompt.ask("[bold cyan]Pilih tema[/bold cyan]",
                        choices=list(THEMES.keys()) + ["0"], default="0")
    if choice != "0":
        theme_name = THEMES[choice][0]
        s["theme"] = theme_name
        _save_settings(s)
        console.print(f"[green]✓ Tema disimpan: {theme_name}[/green]")
        console.print("[dim]Restart SRC untuk menerapkan tema.[/dim]")
    return s


# ─── Sub-menu: Reset History ─────────────────────────────────────────────────

def _menu_reset_history(console: Console) -> None:
    count = 0
    if HISTORY_FILE.exists():
        try:
            count = len(json.loads(HISTORY_FILE.read_text()))
        except Exception:
            pass

    console.print(f"[yellow]Riwayat saat ini: {count} entri[/yellow]")
    if Confirm.ask("[red]Hapus semua riwayat?[/red]", default=False):
        HISTORY_FILE.write_text("[]", encoding="utf-8")
        console.print("[green]✓ Riwayat dihapus.[/green]")
    else:
        console.print("[dim]Dibatalkan.[/dim]")


# ─── Sub-menu: Reset Config ──────────────────────────────────────────────────

def _menu_reset_config(console: Console) -> dict:
    console.print("[yellow]Reset config akan mengembalikan semua pengaturan ke default.[/yellow]")
    console.print("[dim]History dan stats tidak akan dihapus.[/dim]")
    if Confirm.ask("[red]Lanjutkan reset config?[/red]", default=False):
        default_s = {
            "version": VERSION, "developer": DEVELOPER, "github": GITHUB,
            "theme": "cyber_dark", "language": "id",
            "timeout_default": 12, "max_history": 200,
            "export_format_default": "json", "auto_export": False,
            "show_disclaimer": True, "max_threads": 10, "dns_lifetime": 6,
            "user_agent": f"SRC-OSINT/{VERSION} (github.com/dimszmc; educational use)",
            "storage_path": "", "storage_mode": "internal",
        }
        _save_settings(default_s)
        console.print("[green]✓ Config direset ke default.[/green]")
        return default_s
    console.print("[dim]Dibatalkan.[/dim]")
    return _load_settings()


# ─── About ───────────────────────────────────────────────────────────────────

def show_about(console: Console) -> None:
    banner = Text()
    banner.append("\n  ███████╗██████╗  ██████╗\n",  style="bold cyan")
    banner.append("  ██╔════╝██╔══██╗██╔════╝\n",   style="bold cyan")
    banner.append("  ███████╗██████╔╝██║     \n",   style="bold bright_cyan")
    banner.append("  ╚════██║██╔══██╗██║     \n",   style="bold bright_cyan")
    banner.append("  ███████║██║  ██║╚██████╗\n",  style="bold white")
    banner.append("  ╚══════╝╚═╝  ╚═╝ ╚═════╝\n", style="bold white")

    console.print(Panel(banner, border_style="bright_blue", padding=(0, 2)))

    t = Table(box=box.ROUNDED, border_style="blue", header_style="bold cyan",
              show_lines=True, show_header=False)
    t.add_column("Field", style="bold white", width=20)
    t.add_column("Value", style="cyan")

    rows = [
        ("Project",      "SRC — Social Recon Center"),
        ("Version",      f"v{VERSION}"),
        ("Developer",    DEVELOPER),
        ("GitHub",       GITHUB),
        ("Platform",     "Termux Android · Linux · Python 3.9+"),
        ("License",      LICENSE_TXT),
        ("Python",       f"{sys.version.split()[0]}"),
        ("Purpose",      "Legal OSINT & Edukatif"),
        ("Data Sources", "Publik · API Resmi · Offline DB"),
    ]
    for k, v in rows:
        t.add_row(k, v)
    console.print(t)

    console.print(Panel(
        "[dim]Tools ini dibuat semata-mata untuk tujuan legal dan edukatif.\n"
        "Seluruh modul hanya menggunakan sumber data publik yang memang\n"
        "tersedia untuk umum. Pengguna bertanggung jawab penuh atas\n"
        "penggunaan tools ini.\n\n"
        "[bold red]Dilarang:[/bold red] Hacking · Doxxing · Scraping ilegal ·\n"
        "Brute Force · Phishing · Credential Theft[/dim]",
        title="[bold yellow]⚠ Disclaimer[/bold yellow]",
        border_style="yellow", padding=(1, 2)
    ))


# ─── Main Settings Menu ───────────────────────────────────────────────────────

def run(console: Console, save_history) -> None:
    s = _load_settings()

    while True:
        storage_display = s.get("storage_path") or str(ROOT_DIR)
        if len(storage_display) > 38:
            storage_display = "..." + storage_display[-35:]

        console.print(Panel(
            "[bold cyan]⚙  Settings[/bold cyan]\n"
            f"[dim]Storage: {storage_display}  │  Theme: {s.get('theme','cyber_dark')}[/dim]",
            border_style="bright_blue", padding=(0, 2)
        ))

        menu_t = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
        menu_t.add_column("K", style="bold cyan", width=4)
        menu_t.add_column("Item", style="bold white", width=22)
        menu_t.add_column("Info", style="dim white")
        items = [
            ("1", "📁 Storage Path",    f"Mode: {s.get('storage_mode','internal')}"),
            ("2", "🎨 Theme",           f"Aktif: {s.get('theme','cyber_dark')}"),
            ("3", "🗑  Reset History",  "Hapus semua riwayat"),
            ("4", "🔄 Reset Config",    "Kembalikan ke default"),
            ("5", "ℹ  About",           f"SRC v{VERSION} by {DEVELOPER}"),
            ("0", "← Kembali",          ""),
        ]
        for k, label, info in items:
            menu_t.add_row(k, label, info)
        console.print(menu_t)

        choice = Prompt.ask("[bold cyan]Pilih[/bold cyan]",
                            choices=["0","1","2","3","4","5"], default="0")

        if choice == "0":
            break
        elif choice == "1":
            s = _menu_storage(console, s)
        elif choice == "2":
            s = _menu_theme(console, s)
        elif choice == "3":
            _menu_reset_history(console)
        elif choice == "4":
            s = _menu_reset_config(console)
        elif choice == "5":
            show_about(console)
            Prompt.ask("[dim]Tekan Enter untuk kembali[/dim]")

        console.print()

    save_history({"module": "Settings", "query": "visited"})
