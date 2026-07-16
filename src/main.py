#!/usr/bin/env python3
"""
SRC — Social Recon Center v2.1
Developer: DimszMC | GitHub: https://github.com/dimszmc
Platform: Termux Android / Linux / Python 3.9+
"""

import os
import sys
import json
import logging
import importlib
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))

from rich.console import Console, Group
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich.prompt import Prompt
from rich.columns import Columns
from rich.align import Align
from rich.padding import Padding
from rich.rule import Rule
from rich import box
from colorama import init as colorama_init

colorama_init(autoreset=True)
console = Console()

# ─── Paths ───────────────────────────────────────────────────────────────────
LOG_DIR    = ROOT_DIR / "logs"
CONFIG_DIR = ROOT_DIR / "config"
PLUGIN_DIR = ROOT_DIR / "plugins"
EXPORT_DIR = ROOT_DIR / "exports"

for d in [LOG_DIR, CONFIG_DIR, PLUGIN_DIR, EXPORT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

HISTORY_FILE  = CONFIG_DIR / "history.json"
SETTINGS_FILE = CONFIG_DIR / "settings.json"
STATS_FILE    = CONFIG_DIR / "stats.json"

# ─── Logging ─────────────────────────────────────────────────────────────────
logging.basicConfig(
    filename=LOG_DIR / f"src_{datetime.now():%Y%m%d}.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# ─── Config helpers ──────────────────────────────────────────────────────────
def _load_json(path: Path, default) -> dict | list:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return default

def _save_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def load_history() -> list:
    return _load_json(HISTORY_FILE, [])

def save_history(entry: dict) -> None:
    h = load_history()
    h.append({"time": datetime.now().isoformat(), **entry})
    _save_json(HISTORY_FILE, h[-200:])

def load_stats() -> dict:
    return _load_json(STATS_FILE, {"total_scan": 0, "modules": {}, "last_activity": None})

def bump_stats(module_name: str) -> None:
    s = load_stats()
    s["total_scan"] = s.get("total_scan", 0) + 1
    s["modules"][module_name] = s["modules"].get(module_name, 0) + 1
    s["last_activity"] = datetime.now().isoformat()
    _save_json(STATS_FILE, s)

# ─── Banner ──────────────────────────────────────────────────────────────────
BANNER_ART = (
    ("  ███████╗██████╗  ██████╗ ", "bold cyan"),
    ("  ██╔════╝██╔══██╗██╔════╝ ", "bold cyan"),
    ("  ███████╗██████╔╝██║      ", "bold cyan"),
    ("  ╚════██║██╔══██╗██║      ", "bold blue"),
    ("  ███████║██║  ██║╚██████╗ ", "bold blue"),
    ("  ╚══════╝╚═╝  ╚═╝ ╚═════╝ ", "bold blue"),
)

def show_banner() -> None:
    t = Text()
    for line, style in BANNER_ART:
        t.append(line + "\n", style=style)

    t.append("\n")
    t.append("  SOCIAL RECON CENTER", style="bold white")
    t.append("   v2.1 ", style="bold yellow")
    t.append("·", style="dim white")
    t.append("  DimszMC", style="bold cyan")
    t.append("   ·  ", style="dim white")
    t.append("github.com/dimszmc\n", style="dim cyan")
    t.append(
        "  Legal OSINT & from DimszMC  ·  "
        "Everything is legally based, illegal use is beyond our responsibility.\n",
        style="dim white",
    )

    console.print(
        Panel(
            Align.left(t),
            border_style="cyan",
            padding=(0, 1),
            subtitle="[dim red]⚠  Penggunaan ilegal sepenuhnya tanggung jawab pengguna[/dim red]",
            subtitle_align="right",
        )
    )

# ─── Menu definitions ────────────────────────────────────────────────────────
MENU_SECTIONS = [
    ("Core", [
        ("1",  " OSINT Nomor",        "Validasi, operator, zona waktu"),
        ("2",  " Website OSINT",       "WHOIS · DNS · SSL · Headers"),
        ("3",  " NIK Parser",         "Parsing format NIK Indonesia"),
        ("4",  " TikTok Analyzer",     "Metadata akun publik"),
        ("5",  " Google Helper",       "Generator Google Dork legal"),
        ("6",  " Email Analyzer",      "MX · SPF · DMARC"),
        ("7",  " Data Sekolah",        "Open Data Kemdikbud"),
        ("8",  " Data Guru",          "GTK Kemdikbud"),
        ("9",  " Data Siswa",          "Panduan akses resmi"),
    ]),
    ("Network", [
        ("N1", " IP Lookup",           "GeoIP · ASN · CIDR"),
        ("N2", " Reverse DNS",         "PTR record lookup"),
        ("N3", " Ping & Traceroute",   "Konektivitas jaringan"),
        ("N4", " Port Info",           "Info port publik standar"),
    ]),
    ("Domain Intel", [
        ("D1", " Subdomain Enum",     "Certificate Transparency"),
        ("D2", " DNSSEC Checker",      "Validasi DNSSEC"),
        ("D3", " robots.txt Viewer",   "robots.txt & sitemap.xml"),
        ("D4", " Domain Intel Full",  "SPF · DMARC · DKIM · Headers"),
    ]),
    ("Certificate", [
        ("C1", " Cert Intelligence",   "Chain · TLS · Issuer · Expiry"),
    ]),
    ("Tools", [
        ("T1", " Hash Tools",          "MD5 · SHA1 · SHA256 · SHA512"),
        ("T2", " Metadata Reader",    "EXIF · PDF · Document"),
        ("T3", " Username OSINT",      "Platform availability checker"),
        ("T4", " URL Tools",           "Parse · Redirect · Encode"),
        ("T5", " DNS Toolbox",         "A·AAAA·MX·TXT·NS·SOA·CNAME·PTR"),
        ("T6", " Utilities",           "Base64 · QR · URL encode/decode"),
    ]),
    ("System", [
        ("H",  " History",             "Riwayat pencarian"),
        ("E",  " Export",              "Export hasil pencarian"),
        ("DB", " Dashboard",           "Statistik & aktivitas"),
        ("P",  " Plugin Manager",      "Load plugin dari /plugins/"),
        ("S",  " Settings",           "Storage · Theme · About"),
        ("0",  " Exit",                "Keluar dari SRC"),
    ]),
]

# ─── Menu render helpers ──────────────────────────────────────────────────────
def _section_table(items: list[tuple]) -> Table:
    """Satu tabel section — kolom dan style konsisten."""
    t = Table(
        box=None,
        show_header=False,
        padding=(0, 0),
        expand=True,
        show_edge=False,
    )
    t.add_column("K", style="bold cyan",  width=4,  no_wrap=True)
    t.add_column("M", style="bold white", width=22, no_wrap=True)
    t.add_column("D", style="dim cyan",   min_width=8, no_wrap=True)
    for key, label, desc in items:
        t.add_row(key, label, desc)
    return t


def _section_panel(title: str, items: list[tuple]) -> Panel:
    return Panel(
        _section_table(items),
        title=f"[bold cyan]  {title}  [/bold cyan]",
        title_align="left",
        border_style="blue",
        padding=(0, 1),
    )


def show_menu() -> None:
    """
    Layout dua kolom:
      Baris 1 → Core (kiri)  |  Network (kanan)
      Baris 2 → Domain Intel (kiri)  |  Certificate ── Tools (kanan, digabung)
      Baris 3 → System (full width, horizontal)
    """
    # Baris 1
    console.print(Columns([
        _section_panel("Core",         MENU_SECTIONS[0][1]),
        _section_panel("Network",      MENU_SECTIONS[1][1]),
    ], equal=True, expand=True))

    # Baris 2 — Certificate (1 item) + Tools digabung di kolom kanan
    cert_items  = MENU_SECTIONS[3][1]   # Certificate
    tools_items = MENU_SECTIONS[4][1]   # Tools

    right_panel = Panel(
        Group(
            _section_table(cert_items),
            Rule(style="dim blue"),
            _section_table(tools_items),
        ),
        title="[bold cyan]  Certificate & Tools  [/bold cyan]",
        title_align="left",
        border_style="blue",
        padding=(0, 1),
    )
    console.print(Columns([
        _section_panel("Domain Intel", MENU_SECTIONS[2][1]),
        right_panel,
    ], equal=True, expand=True))

    # Baris 3 — System: satu tabel horizontal, full width
    sys_items = MENU_SECTIONS[5][1]
    sys_t = Table(
        box=None,
        show_header=False,
        padding=(0, 1),
        expand=True,
        show_edge=False,
    )
    # Buat 3 pasang kolom (K+Label) untuk layout 3-kolom horizontal
    for _ in range(3):
        sys_t.add_column("K", style="bold cyan",  width=4,  no_wrap=True)
        sys_t.add_column("M", style="bold white", width=20, no_wrap=True)

    # Isi baris: pasangkan item per dua
    row: list[str] = []
    for i, (key, label, _) in enumerate(sys_items):
        row += [key, label]
        if len(row) == 6:
            sys_t.add_row(*row)
            row = []
    if row:                                      # sisa item ganjil
        sys_t.add_row(*(row + ["", ""] * ((6 - len(row)) // 2)))

    console.print(Panel(
        sys_t,
        title="[bold cyan]  System  [/bold cyan]",
        title_align="left",
        border_style="blue",
        padding=(0, 1),
    ))

# ─── Module router ───────────────────────────────────────────────────────────
def _import(name: str):
    return importlib.import_module(f"modules.{name}")

MODULE_MAP: dict[str, tuple[str, str]] = {
    "1":  ("phone",           "OSINT Nomor"),
    "2":  ("website",         "Website OSINT"),
    "3":  ("nik",             "NIK Parser"),
    "4":  ("tiktok",          "TikTok Analyzer"),
    "5":  ("google_helper",   "Google Helper"),
    "6":  ("email_analyzer",  "Email Analyzer"),
    "7":  ("data_sekolah",    "Data Sekolah"),
    "8":  ("data_guru",       "Data Guru"),
    "9":  ("data_siswa",      "Data Siswa"),
    "N1": ("net_ip",          "IP Lookup"),
    "N2": ("net_rdns",        "Reverse DNS"),
    "N3": ("net_ping",        "Ping & Traceroute"),
    "N4": ("net_ports",       "Port Info"),
    "D1": ("dom_subdomain",   "Subdomain Enum"),
    "D2": ("dom_dnssec",      "DNSSEC Checker"),
    "D3": ("dom_robots",      "robots.txt Viewer"),
    "D4": ("dom_intel",       "Domain Intel Full"),
    "C1": ("cert_intel",      "Cert Intelligence"),
    "T1": ("tool_hash",       "Hash Tools"),
    "T2": ("tool_metadata",   "Metadata Reader"),
    "T3": ("tool_username",   "Username OSINT"),
    "T4": ("tool_url",        "URL Tools"),
    "T5": ("tool_dns",        "DNS Toolbox"),
    "T6": ("tool_utils",      "Utilities"),
}

def run_module(choice: str) -> None:
    if choice not in MODULE_MAP:
        console.print("[red]Pilihan tidak valid.[/red]")
        return
    mod_file, display = MODULE_MAP[choice]
    logging.info(f"Module: {display}")
    bump_stats(display)
    try:
        mod = _import(mod_file)
        mod.run(console, save_history)
    except KeyboardInterrupt:
        console.print("\n[yellow]Dibatalkan.[/yellow]")
    except ModuleNotFoundError as e:
        console.print(f"[red]Modul tidak ditemukan: {e}[/red]")
    except Exception as e:
        console.print(f"[red]Error [{display}]: {e}[/red]")
        logging.error(f"Error {display}: {e}")

# ─── Special actions ─────────────────────────────────────────────────────────
def show_history() -> None:
    from modules.utils import show_history_table
    show_history_table(console, load_history())

def show_export_menu() -> None:
    from modules.utils import export_session_menu
    export_session_menu(console, load_history())

def show_dashboard() -> None:
    from modules.dashboard import run as dashboard_run
    dashboard_run(console, load_stats(), load_history())

def run_plugin_manager() -> None:
    from modules.plugin_mgr import run as pm_run
    pm_run(console, PLUGIN_DIR, save_history)

def show_settings() -> None:
    from modules.settings import run as settings_run
    settings_run(console, save_history)

def _auto_scan_plugins() -> int:
    """Scan plugin di /plugins/, tampilkan notif inline jika ada."""
    if not PLUGIN_DIR.exists():
        return 0
    plugins = [f for f in PLUGIN_DIR.glob("*.py") if not f.name.startswith("_")]
    count = len(plugins)
    if count > 0:
        console.print(
            f"  [dim blue]╰─[/dim blue] "
            f"[cyan]🔌 {count} plugin terdeteksi[/cyan]"
            f"[dim white]  ·  ketik [bold]P[/bold] untuk Plugin Manager[/dim white]\n"
        )
    return count

# ─── Main loop ───────────────────────────────────────────────────────────────
def main() -> None:
    os.system("clear")
    show_banner()
    _auto_scan_plugins()

    special = {
        "H":  show_history,
        "E":  show_export_menu,
        "DB": show_dashboard,
        "P":  run_plugin_manager,
        "S":  show_settings,
    }

    while True:
        show_menu()

        raw = Prompt.ask(
            "[bold cyan]  ❯  Pilih menu[/bold cyan]"
        ).strip().upper()

        if raw == "0":
            console.print()
            console.print(Rule(style="dim blue"))
            console.print(Align.center(
                Text("Terima kasih menggunakan SRC  ·  DimszMC", style="dim cyan")
            ))
            console.print(Rule(style="dim blue"))
            console.print()
            logging.info("Program ditutup.")
            sys.exit(0)

        if raw in special:
            os.system("clear")
            show_banner()
            special[raw]()
        elif raw in MODULE_MAP:
            os.system("clear")
            show_banner()
            run_module(raw)
        else:
            console.print(
                f"  [dim red]✗  '{raw}' bukan pilihan valid  "
                f"─  ketik 0 untuk keluar[/dim red]"
            )
            continue

        console.print()
        Prompt.ask("[dim]  ↩  Enter untuk kembali ke menu[/dim]")
        os.system("clear")
        show_banner()


if __name__ == "__main__":
    main()
