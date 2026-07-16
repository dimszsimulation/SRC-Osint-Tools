"""SRC — Shared Utilities v2.1"""

import csv
import json
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import Any

import requests
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt, Confirm
from rich import box

ROOT_DIR = Path(__file__).parent.parent.parent


def _get_export_dir() -> Path:
    """Baca storage_path dari settings.json; fallback ke ROOT_DIR/exports."""
    cfg = ROOT_DIR / "config" / "settings.json"
    if cfg.exists():
        try:
            s = json.loads(cfg.read_text(encoding="utf-8"))
            custom = s.get("storage_path", "").strip()
            if custom:
                p = Path(custom) / "exports"
                p.mkdir(parents=True, exist_ok=True)
                return p
        except Exception:
            pass
    p = ROOT_DIR / "exports"
    p.mkdir(parents=True, exist_ok=True)
    return p


# Lazy — dievaluasi saat digunakan, bukan saat import
def _export_dir() -> Path:
    return _get_export_dir()

DEFAULT_HEADERS = {
    "User-Agent": "SRC-OSINT/2.0 (github.com/dimszmc; educational use)",
    "Accept": "application/json,text/html,*/*",
}


# ─── UI helpers ──────────────────────────────────────────────────────────────

def section_header(console: Console, title: str, subtitle: str = "") -> None:
    body = f"[bold cyan]{title}[/bold cyan]"
    if subtitle:
        body += f"\n[dim]{subtitle}[/dim]"
    console.print(Panel(body, border_style="bright_blue", padding=(0, 2)))


def result_table(
    console: Console,
    title: str,
    rows: list[tuple[str, Any]],
    headers: tuple[str, str] = ("Field", "Value"),
) -> None:
    t = Table(title=title, box=box.ROUNDED, border_style="blue",
              header_style="bold cyan", show_lines=True, expand=False)
    t.add_column(headers[0], style="bold white", width=26, no_wrap=True)
    t.add_column(headers[1], style="cyan")
    for label, value in rows:
        if label.startswith("─"):
            t.add_row(label, value, style="dim")
        else:
            t.add_row(str(label), str(value) if value is not None else "[dim]N/A[/dim]")
    console.print(t)


def spinner(console: Console, label: str):
    """Context manager — rich spinner."""
    return Progress(
        SpinnerColumn(style="cyan"),
        TextColumn(f"[dim]{label}[/dim]"),
        console=console,
        transient=True,
    )


# ─── HTTP ────────────────────────────────────────────────────────────────────

def safe_get(url: str, timeout: int = 12, headers: dict | None = None,
             params: dict | None = None) -> "requests.Response | None":
    h = {**DEFAULT_HEADERS, **(headers or {})}
    try:
        r = requests.get(url, timeout=timeout, headers=h, params=params,
                         allow_redirects=True)
        return r
    except requests.exceptions.Timeout:
        return None
    except requests.exceptions.ConnectionError:
        return None
    except Exception:
        return None


def safe_json(url: str, timeout: int = 12,
              headers: dict | None = None) -> dict | list | None:
    r = safe_get(url, timeout=timeout, headers=headers)
    if r is None:
        return None
    try:
        return r.json()
    except Exception:
        return None


# ─── Export ──────────────────────────────────────────────────────────────────

def export_data(console: Console, data: dict | list, prefix: str,
                fmt: str = "json") -> Path | None:
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = _export_dir()
    fp   = dest / f"{prefix}_{ts}.{fmt}"
    try:
        if fmt == "json":
            fp.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                          encoding="utf-8")

        elif fmt == "txt":
            lines: list[str] = []
            _flatten(data, lines)
            fp.write_text("\n".join(lines), encoding="utf-8")

        elif fmt == "csv":
            rows = data if isinstance(data, list) else [data]
            if rows and isinstance(rows[0], dict):
                all_keys: list[str] = []
                for r in rows:
                    for k in r:
                        if k not in all_keys:
                            all_keys.append(k)
                with open(fp, "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, fieldnames=all_keys,
                                       extrasaction="ignore")
                    w.writeheader()
                    w.writerows(rows)
            else:
                fp.write_text("\n".join(str(r) for r in rows))

        elif fmt == "md":
            lines = [f"# SRC Export — {prefix}", f"_Generated: {ts}_\n"]
            _flatten(data, lines, md=True)
            fp.write_text("\n".join(lines), encoding="utf-8")

        elif fmt == "html":
            fp.write_text(_to_html(data, prefix, ts), encoding="utf-8")

        console.print(f"[green]✓ Disimpan:[/green] [bold]{fp}[/bold]")
        return fp
    except Exception as e:
        console.print(f"[red]Gagal export: {e}[/red]")
        return None


def _to_html(data: dict | list, prefix: str, ts: str) -> str:
    """Render data ke HTML report sederhana — standalone, no CDN."""
    rows_html: list[str] = []
    flat: list[str] = []
    _flatten(data, flat)
    for line in flat:
        if ": " in line:
            key, _, val = line.partition(": ")
            rows_html.append(
                f"<tr><td>{_he(key.strip())}</td><td>{_he(val.strip())}</td></tr>"
            )
        elif line.strip():
            rows_html.append(
                f"<tr><td colspan='2' class='section'>{_he(line.strip())}</td></tr>"
            )
    table_body = "\n".join(rows_html)
    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SRC Export — {_he(prefix)}</title>
<style>
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:#0d1117;color:#c9d1d9;font-family:'Courier New',monospace;padding:24px}}
  h1{{color:#58a6ff;font-size:1.4rem;margin-bottom:4px}}
  .meta{{color:#8b949e;font-size:.8rem;margin-bottom:20px}}
  table{{width:100%;border-collapse:collapse;font-size:.875rem}}
  th{{background:#161b22;color:#58a6ff;text-align:left;padding:8px 12px;border-bottom:1px solid #30363d}}
  td{{padding:7px 12px;border-bottom:1px solid #21262d;vertical-align:top}}
  td:first-child{{color:#79c0ff;width:36%;white-space:nowrap;font-weight:600}}
  tr:hover td{{background:#161b22}}
  .section td{{color:#e3b341;font-weight:600;background:#161b22;padding-top:12px}}
  footer{{margin-top:20px;color:#484f58;font-size:.75rem;text-align:center}}
  a{{color:#58a6ff;text-decoration:none}}
</style>
</head>
<body>
<h1>⬡ SRC — Social Recon Center</h1>
<div class="meta">
  Export: <strong>{_he(prefix)}</strong> &nbsp;│&nbsp;
  Generated: {ts} &nbsp;│&nbsp;
  <a href="https://github.com/dimszmc" target="_blank">DimszMC</a>
</div>
<table>
  <thead><tr><th>Field</th><th>Value</th></tr></thead>
  <tbody>
{table_body}
  </tbody>
</table>
<footer>SRC v2.1 · Legal OSINT &amp; Edukatif · MIT License</footer>
</body>
</html>"""


def _he(s: str) -> str:
    """HTML escape minimal."""
    return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"',"&quot;")


def _flatten(data, lines: list[str], md: bool = False, depth: int = 0) -> None:
    indent = "  " * depth
    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, (dict, list)):
                lines.append(f"{indent}{'**' if md else ''}{k}:{'**' if md else ''}")
                _flatten(v, lines, md, depth + 1)
            else:
                lines.append(f"{indent}{k}: {v}")
    elif isinstance(data, list):
        for i, item in enumerate(data):
            lines.append(f"{indent}[{i}]")
            _flatten(item, lines, md, depth + 1)
    else:
        lines.append(f"{indent}{data}")


def export_prompt(console: Console, data: dict | list, prefix: str = "result") -> None:
    if not Confirm.ask("\n[yellow]Export hasil?[/yellow]", default=False):
        return
    fmt = Prompt.ask("Format", choices=["json", "txt", "csv", "md", "html"], default="json")
    export_data(console, data, prefix, fmt)


# ─── History ─────────────────────────────────────────────────────────────────

def show_history_table(console: Console, history: list) -> None:
    if not history:
        console.print("[yellow]Belum ada riwayat.[/yellow]")
        return
    t = Table(title="📜 Riwayat Pencarian", box=box.SIMPLE_HEAD,
              header_style="bold cyan", show_lines=True)
    t.add_column("Waktu", style="dim", width=20)
    t.add_column("Modul", style="cyan", width=20)
    t.add_column("Query", style="white")
    for item in reversed(history[-30:]):
        t.add_row(item.get("time", "")[:19],
                  item.get("module", "-"),
                  item.get("query", "-"))
    console.print(t)
    action = Prompt.ask("\n[dim][C]lear / [E]xport / Enter kembali[/dim]",
                        default="").upper()
    if action == "C":
        if Confirm.ask("[red]Hapus semua riwayat?[/red]", default=False):
            hist_file = Path(__file__).parent.parent.parent / "config" / "history.json"
            hist_file.write_text("[]", encoding="utf-8")
            console.print("[green]Riwayat dihapus.[/green]")
    elif action == "E":
        export_data(console, history, "history", "json")


def export_session_menu(console: Console, history: list) -> None:
    section_header(console, "📤 Export Manager", "Export data riwayat session")
    fmt = Prompt.ask("Format export", choices=["json", "txt", "csv", "md", "html"], default="json")
    export_data(console, history, "session_export", fmt)
    console.print(f"[green]✓ {len(history)} entri diekspor.[/green]")
