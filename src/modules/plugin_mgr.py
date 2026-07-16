"""SRC — Plugin Manager"""

import sys
import importlib.util
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich import box
from .utils import section_header


def discover_plugins(plugin_dir: Path) -> list[dict]:
    plugins = []
    for f in sorted(plugin_dir.glob("*.py")):
        if f.name.startswith("_"):
            continue
        meta = {"file": f, "name": f.stem, "description": "—", "version": "?"}
        try:
            src = f.read_text(encoding="utf-8")
            for line in src.splitlines()[:10]:
                if line.startswith("# NAME:"):
                    meta["name"] = line.split(":", 1)[1].strip()
                elif line.startswith("# DESC:"):
                    meta["description"] = line.split(":", 1)[1].strip()
                elif line.startswith("# VERSION:"):
                    meta["version"] = line.split(":", 1)[1].strip()
        except Exception:
            pass
        plugins.append(meta)
    return plugins


def load_plugin(plugin_path: Path):
    spec = importlib.util.spec_from_file_location(plugin_path.stem, plugin_path)
    mod  = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(console: Console, plugin_dir: Path, save_history) -> None:
    section_header(console, "🔌 Plugin Manager", f"Folder: {plugin_dir}")

    plugins = discover_plugins(plugin_dir)
    if not plugins:
        console.print(Panel(
            "[yellow]Belum ada plugin.\n\n[/yellow]"
            "[dim]Buat file Python di folder [bold]plugins/[/bold] dengan struktur:\n\n"
            "# NAME: Nama Plugin\n"
            "# DESC: Deskripsi singkat\n"
            "# VERSION: 1.0\n\n"
            "def run(console, save_history):\n"
            "    ...[/dim]",
            border_style="yellow", title="[bold]Cara Membuat Plugin[/bold]"
        ))
        return

    t = Table(title="Plugin Tersedia", box=box.ROUNDED, border_style="blue",
              header_style="bold cyan", show_lines=True)
    t.add_column("No", width=4, justify="center")
    t.add_column("Nama", style="bold white", width=22)
    t.add_column("Deskripsi", style="dim white")
    t.add_column("Ver", style="cyan", width=6)
    for i, p in enumerate(plugins, 1):
        t.add_row(str(i), p["name"], p["description"], p["version"])
    console.print(t)

    raw = Prompt.ask("\n[cyan]Pilih nomor plugin (Enter = batal)[/cyan]",
                     default="").strip()
    if not raw.isdigit():
        return
    idx = int(raw) - 1
    if not (0 <= idx < len(plugins)):
        console.print("[red]Nomor tidak valid.[/red]")
        return

    chosen = plugins[idx]
    console.print(f"\n[cyan]Memuat plugin:[/cyan] [bold]{chosen['name']}[/bold]")
    try:
        mod = load_plugin(chosen["file"])
        if hasattr(mod, "run"):
            mod.run(console, save_history)
        else:
            console.print("[red]Plugin tidak memiliki fungsi run().[/red]")
    except Exception as e:
        console.print(f"[red]Error menjalankan plugin: {e}[/red]")
