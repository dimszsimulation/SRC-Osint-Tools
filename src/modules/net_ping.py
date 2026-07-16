"""SRC — N3: Ping & Traceroute (subprocess — menggunakan tools sistem)"""

import subprocess
import platform
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.panel import Panel
from .utils import section_header


def _run_cmd(cmd: list[str], timeout: int = 20) -> str:
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
        return result.stdout or result.stderr or "Tidak ada output."
    except subprocess.TimeoutExpired:
        return "[Timeout] Proses melebihi batas waktu."
    except FileNotFoundError as e:
        return f"[Error] Command tidak tersedia: {e}"
    except Exception as e:
        return f"[Error] {e}"


def run(console: Console, save_history) -> None:
    section_header(console, "📡 Ping & Traceroute", "Uji konektivitas jaringan")

    target = Prompt.ask("[bold cyan]Host / IP / Domain[/bold cyan]").strip()
    if not target: return

    is_linux = platform.system().lower() in ("linux", "android")

    if Confirm.ask(f"\nPing ke {target}?", default=True):
        ping_cmd = (["ping", "-c", "4", "-W", "3", target] if is_linux
                    else ["ping", "-n", "4", target])
        console.print(f"\n[cyan]Menjalankan ping...[/cyan]")
        out = _run_cmd(ping_cmd, timeout=20)
        console.print(Panel(out, title=f"[bold]Ping — {target}[/bold]",
                            border_style="blue"))

    if Confirm.ask(f"Traceroute ke {target}?", default=False):
        tr_cmd = (["traceroute", "-m", "15", target] if is_linux
                  else ["tracert", "-h", "15", target])
        console.print(f"\n[cyan]Traceroute (maks 15 hop)...[/cyan]")
        out = _run_cmd(tr_cmd, timeout=45)
        console.print(Panel(out[:3000], title=f"[bold]Traceroute — {target}[/bold]",
                            border_style="blue"))

    save_history({"module":"Ping & Traceroute","query":target})
