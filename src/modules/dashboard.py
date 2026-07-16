"""SRC — Dashboard & Statistics (v2.1 update)"""

import sys
from pathlib import Path
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.columns import Columns
from rich.text import Text
from rich import box
from .utils import section_header

ROOT_DIR   = Path(__file__).parent.parent.parent
PLUGIN_DIR = ROOT_DIR / "plugins"
MODULE_DIR = Path(__file__).parent


def _count_plugins() -> int:
    if not PLUGIN_DIR.exists():
        return 0
    return len([f for f in PLUGIN_DIR.glob("*.py") if not f.name.startswith("_")])


def _count_modules() -> int:
    return len([f for f in MODULE_DIR.glob("*.py")
                if not f.name.startswith("_") and f.stem not in ("utils","dashboard","settings","plugin_mgr")])


def _get_storage_path() -> str:
    import json
    cfg = ROOT_DIR / "config" / "settings.json"
    if cfg.exists():
        try:
            s = json.loads(cfg.read_text())
            p = s.get("storage_path", "").strip()
            return p if p else str(ROOT_DIR)
        except Exception:
            pass
    return str(ROOT_DIR)


def _get_export_count() -> int:
    p = Path(_get_storage_path()) / "exports"
    if not p.exists():
        p = ROOT_DIR / "exports"
    if not p.exists():
        return 0
    return len(list(p.iterdir()))


def run(console: Console, stats: dict, history: list) -> None:
    section_header(console, "📊 Dashboard  SRC v2.1", "Statistik & aktivitas penggunaan")

    total    = stats.get("total_scan", 0)
    modules  = stats.get("modules", {})
    last_at  = stats.get("last_activity", None)
    last_str = last_at[:19].replace("T", " ") if last_at else "Belum ada"

    py_ver      = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    n_modules   = _count_modules()
    n_plugins   = _count_plugins()
    n_exports   = _get_export_count()
    storage_raw = _get_storage_path()
    storage_disp = ("..." + storage_raw[-30:]) if len(storage_raw) > 33 else storage_raw

    # ── Info cards (baris 1): scan, modul, plugin, history ──
    cards_row1 = []
    for label, value, color in [
        ("Total Scan",      str(total),      "bold cyan"),
        ("Modul Aktif",     str(n_modules),  "bold green"),
        ("Plugin",          str(n_plugins),  "bold magenta"),
        ("Riwayat",         str(len(history)),"bold yellow"),
    ]:
        t = Text()
        t.append(f"\n  {value}\n", style=f"{color} bold")
        t.append(f"  {label}\n",   style="dim white")
        cards_row1.append(Panel(t, border_style="blue", padding=(0, 1)))
    console.print(Columns(cards_row1, equal=True))

    # ── Info cards (baris 2): version, python, exports, last activity ──
    cards_row2 = []
    for label, value, color in [
        ("Version",          "v2.1",          "bold bright_cyan"),
        ("Python",           py_ver,          "bold green"),
        ("Export Files",     str(n_exports),  "bold yellow"),
        ("Aktivitas Terakhir", last_str[:16], "bold white"),
    ]:
        t = Text()
        t.append(f"\n  {value}\n", style=f"{color} bold")
        t.append(f"  {label}\n",   style="dim white")
        cards_row2.append(Panel(t, border_style="bright_blue", padding=(0, 1)))
    console.print(Columns(cards_row2, equal=True))

    # ── System info panel ──
    sys_t = Table(box=box.SIMPLE, show_header=False, padding=(0, 1), expand=True)
    sys_t.add_column("K", style="dim white", width=18)
    sys_t.add_column("V", style="cyan")
    sys_t.add_row("Developer",    "DimszMC")
    sys_t.add_row("GitHub",       "github.com/dimszmc")
    sys_t.add_row("Storage Path", storage_disp)
    sys_t.add_row("Status",       "[green]✓ Running[/green]")
    console.print(Panel(sys_t, title="[bold cyan]System Info[/bold cyan]",
                        border_style="blue", padding=(0, 1)))

    # ── Top modules ──
    if modules:
        console.print()
        mt = Table(title="🏆 Top Modul", box=box.ROUNDED,
                   border_style="blue", header_style="bold cyan", show_lines=True)
        mt.add_column("Modul", style="bold white", width=24)
        mt.add_column("Digunakan", style="cyan", justify="right", width=12)
        for name, count in sorted(modules.items(), key=lambda x: -x[1])[:8]:
            mt.add_row(name, str(count))
        console.print(mt)

    # ── Recent history ──
    if history:
        console.print()
        ht = Table(title="🕐 Aktivitas Terbaru", box=box.SIMPLE_HEAD,
                   header_style="bold cyan", show_lines=False)
        ht.add_column("Waktu",  style="dim", width=20)
        ht.add_column("Modul",  style="cyan", width=20)
        ht.add_column("Query",  style="white")
        for item in reversed(history[-6:]):
            ht.add_row(item.get("time","")[:19],
                       item.get("module","-"),
                       item.get("query","-"))
        console.print(ht)
