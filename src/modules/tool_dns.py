"""SRC — T5: DNS Toolbox (A·AAAA·MX·TXT·NS·SOA·CNAME·PTR)"""

import dns.resolver
import dns.reversename
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from rich import box
from .utils import section_header, export_prompt

RECORD_TYPES = ["A","AAAA","MX","TXT","NS","SOA","CNAME","PTR","CAA","SRV"]


def query_record(domain: str, rtype: str) -> list[str]:
    try:
        if rtype == "PTR":
            rev = dns.reversename.from_address(domain)
            answers = dns.resolver.resolve(rev, "PTR", lifetime=6)
        else:
            answers = dns.resolver.resolve(domain, rtype, lifetime=6)
        return [str(rd) for rd in answers]
    except dns.resolver.NXDOMAIN:
        return ["NXDOMAIN"]
    except dns.resolver.NoAnswer:
        return []
    except Exception as e:
        return [f"Error: {e}"]


def run(console: Console, save_history) -> None:
    section_header(console, "🌐 DNS Toolbox",
                   "Query DNS record lengkap — data DNS publik")

    domain = Prompt.ask("[bold cyan]Domain / IP[/bold cyan]").strip()
    if not domain: return

    console.print("\n  [1] Query semua record type")
    console.print("  [2] Query record type tertentu\n")
    mode = Prompt.ask("Mode", choices=["1","2"], default="1")

    if mode == "1":
        types_to_query = ["A","AAAA","MX","TXT","NS","SOA","CNAME","CAA"]
    else:
        console.print(f"  Tipe: {', '.join(RECORD_TYPES)}")
        rtype = Prompt.ask("Record type").strip().upper()
        if rtype not in RECORD_TYPES:
            console.print("[red]Tipe tidak dikenal.[/red]"); return
        types_to_query = [rtype]

    t = Table(title=f"DNS Records — {domain}", box=box.ROUNDED,
              border_style="blue", header_style="bold cyan", show_lines=True)
    t.add_column("Type",   style="bold white", width=8)
    t.add_column("TTL",    style="dim",        width=6)
    t.add_column("Record", style="cyan")

    all_results: dict[str, list[str]] = {}
    for rtype in types_to_query:
        records = query_record(domain, rtype)
        all_results[rtype] = records
        for rec in records:
            t.add_row(rtype, "—", rec)

    console.print(t)

    save_history({"module":"DNS Toolbox","query":f"{domain} {','.join(types_to_query)}"})
    export_prompt(console, {"domain":domain,"records":all_results},
                  f"dns_{domain.replace('.','_')}")
