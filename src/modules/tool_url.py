"""SRC — T4: URL Tools (Parse · Redirect · Encode · Decode · Canonical)"""

import urllib.parse
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from rich import box
from .utils import section_header, result_table, export_prompt, safe_get


def _parse_url(url: str) -> dict:
    p = urllib.parse.urlparse(url)
    qs = urllib.parse.parse_qs(p.query)
    return {
        "Scheme":    p.scheme or "—",
        "Netloc":    p.netloc or "—",
        "Host":      p.hostname or "—",
        "Port":      str(p.port) if p.port else "default",
        "Path":      p.path or "/",
        "Query":     p.query or "—",
        "Fragment":  p.fragment or "—",
        "Params":    str(dict(qs)) if qs else "—",
        "Total Len": str(len(url)),
    }


def _follow_redirects(url: str) -> list[str]:
    chain = [url]
    try:
        import requests
        r = requests.get(url, timeout=10, allow_redirects=False,
                         headers={"User-Agent": "SRC-OSINT/2.0"})
        while r.status_code in (301,302,303,307,308) and len(chain) < 10:
            loc = r.headers.get("Location","")
            if not loc: break
            if loc.startswith("/"):
                p = urllib.parse.urlparse(chain[-1])
                loc = f"{p.scheme}://{p.netloc}{loc}"
            chain.append(loc)
            r = requests.get(loc, timeout=10, allow_redirects=False,
                             headers={"User-Agent": "SRC-OSINT/2.0"})
    except Exception:
        pass
    return chain


def run(console: Console, save_history) -> None:
    section_header(console, "🔗 URL Tools",
                   "Parse · Redirect Tracker · Encode · Decode · Canonical")

    menu = [
        ("1","Parse URL"),("2","Redirect Tracker"),
        ("3","URL Encode"),("4","URL Decode"),
        ("5","Base URL / Canonical"),
    ]
    t = Table(box=box.SIMPLE, show_header=False, padding=(0,1))
    t.add_column("K", style="bold cyan", width=3)
    t.add_column("N", style="white")
    for k, n in menu: t.add_row(k, n)
    console.print(t)

    choice = Prompt.ask("Pilih", choices=["1","2","3","4","5"], default="1")

    if choice == "1":
        url = Prompt.ask("[bold cyan]URL[/bold cyan]").strip()
        if not url: return
        result_table(console, f"URL Parser", [(k,v) for k,v in _parse_url(url).items()])
        save_history({"module":"URL Tools","query":f"parse:{url[:50]}"})
        export_prompt(console, _parse_url(url), "url_parse")

    elif choice == "2":
        url = Prompt.ask("[bold cyan]URL[/bold cyan]").strip()
        if not url: return
        console.print("\n[cyan]Melacak redirect...[/cyan]")
        chain = _follow_redirects(url)
        rt = Table(title="Redirect Chain", box=box.ROUNDED,
                   border_style="blue", header_style="bold cyan", show_lines=True)
        rt.add_column("Hop", width=5, justify="center")
        rt.add_column("URL", style="cyan")
        for i, u in enumerate(chain):
            style = "bold green" if i == len(chain)-1 else "white"
            rt.add_row(str(i), f"[{style}]{u}[/{style}]")
        console.print(rt)
        console.print(f"[dim]Final URL: {chain[-1]}[/dim]")
        save_history({"module":"URL Tools","query":f"redirect:{url[:50]}"})
        export_prompt(console, {"chain":chain,"final":chain[-1]}, "redirect_chain")

    elif choice == "3":
        text = Prompt.ask("[bold cyan]Teks yang akan di-encode[/bold cyan]").strip()
        encoded = urllib.parse.quote_plus(text)
        result_table(console, "URL Encode", [("Original",text),("Encoded",encoded)])
        save_history({"module":"URL Tools","query":"url-encode"})

    elif choice == "4":
        text = Prompt.ask("[bold cyan]URL-encoded text[/bold cyan]").strip()
        decoded = urllib.parse.unquote_plus(text)
        result_table(console, "URL Decode", [("Encoded",text),("Decoded",decoded)])
        save_history({"module":"URL Tools","query":"url-decode"})

    elif choice == "5":
        url = Prompt.ask("[bold cyan]URL[/bold cyan]").strip()
        p = urllib.parse.urlparse(url)
        canonical = f"{p.scheme}://{p.netloc}{p.path}".rstrip("/") or url
        result_table(console, "Canonical URL", [
            ("Original",  url),
            ("Canonical", canonical),
            ("Dengan trailing slash", canonical + "/"),
        ])
        save_history({"module":"URL Tools","query":"canonical"})
