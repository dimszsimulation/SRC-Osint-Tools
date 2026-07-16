"""SRC — Modul 7: Data Sekolah (Open Data DAPO Kemdikbud)"""

from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from rich import box
from .utils import section_header, result_table, export_prompt, safe_get

DAPO = "https://dapo.kemdikbud.go.id"


def run(console: Console, save_history) -> None:
    section_header(console, "🏫 Data Sekolah",
                   "Sumber: DAPO Kemdikbud (Open Data resmi pemerintah)")
    console.print("  [1] Cari nama sekolah\n  [2] Cari NPSN\n")
    mode = Prompt.ask("Mode", choices=["1","2"], default="1")

    if mode == "1":
        kw = Prompt.ask("[bold cyan]Nama sekolah[/bold cyan]").strip()
        if len(kw) < 3: console.print("[red]Min 3 karakter.[/red]"); return
        r = safe_get(f"{DAPO}/rekap/proxySearchSekolah",
                     params={"keyword":kw,"pageSize":10,"page":0})
        data = (r.json().get("dataSekolah",[]) if r and r.status_code==200 else [])
        if not data:
            console.print(f"[yellow]Tidak ditemukan. Coba: {DAPO}[/yellow]")
            return
        t = Table(title=f"Sekolah — '{kw}'", box=box.ROUNDED,
                  border_style="blue", header_style="bold cyan", show_lines=True)
        for col,w in [("NPSN",10),("Nama",28),("Jenjang",8),("Kab/Kota",18),("Prov",14)]:
            t.add_column(col, width=w)
        for s in data[:10]:
            t.add_row(s.get("npsn","-"), s.get("nama","-"),
                      s.get("bentuk_pendidikan","-"),
                      s.get("nama_kabupaten_kota","-"),
                      s.get("nama_propinsi","-"))
        console.print(t)
        save_history({"module":"Data Sekolah","query":kw})
        export_prompt(console, data[:10], "sekolah_search")

    else:
        npsn = Prompt.ask("[bold cyan]NPSN (8 digit)[/bold cyan]").strip()
        if not npsn.isdigit() or len(npsn)!=8:
            console.print("[red]NPSN harus 8 digit.[/red]"); return
        r = safe_get(f"{DAPO}/sekolah/{npsn}")
        d = (r.json() if r and r.status_code==200 else None)
        if not d:
            console.print(f"[yellow]Tidak ditemukan. Coba: {DAPO}[/yellow]"); return
        rows = [(k.replace("_"," ").title(), str(v)) for k,v in d.items()
                if k not in ("__v","_id") and v]
        result_table(console, f"Sekolah NPSN {npsn}", rows[:20])
        save_history({"module":"Data Sekolah","query":f"NPSN:{npsn}"})
        export_prompt(console, d, f"sekolah_{npsn}")
