"""SRC — D3: robots.txt & sitemap.xml Viewer"""

from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.syntax import Syntax
from .utils import section_header, safe_get


def run(console: Console, save_history) -> None:
    section_header(console, "🤖 robots.txt & sitemap.xml Viewer",
                   "File publik yang memang boleh dibaca oleh siapa saja")
    domain = Prompt.ask("[bold cyan]Domain[/bold cyan]").strip()
    if not domain: return
    if not domain.startswith(("http://","https://")):
        base = "https://" + domain
    else:
        base = domain

    # robots.txt
    console.print(f"\n[cyan]Mengambil robots.txt...[/cyan]")
    r = safe_get(f"{base}/robots.txt")
    if r and r.status_code == 200 and "text" in r.headers.get("content-type",""):
        txt = r.text[:3000]
        console.print(Panel(
            Syntax(txt, "ini", theme="monokai", line_numbers=True),
            title="[bold]robots.txt[/bold]", border_style="blue"
        ))
        # Cari Sitemap links
        sitemaps = [ln.split(":",1)[1].strip() for ln in txt.splitlines()
                    if ln.lower().startswith("sitemap:")]
        if sitemaps:
            console.print(f"[bold cyan]Sitemap ditemukan di robots.txt:[/bold cyan]")
            for sm in sitemaps:
                console.print(f"  [link={sm}]{sm}[/link]")
    else:
        console.print(f"[yellow]robots.txt tidak tersedia (status: {r.status_code if r else 'timeout'})[/yellow]")

    # sitemap.xml
    console.print(f"\n[cyan]Mengambil sitemap.xml...[/cyan]")
    r2 = safe_get(f"{base}/sitemap.xml")
    if r2 and r2.status_code == 200:
        txt2 = r2.text[:2000]
        console.print(Panel(
            Syntax(txt2, "xml", theme="monokai", line_numbers=True),
            title="[bold]sitemap.xml (2000 char)[/bold]", border_style="green"
        ))
    else:
        console.print(f"[yellow]sitemap.xml tidak tersedia.[/yellow]")

    save_history({"module":"robots.txt Viewer","query":domain})
