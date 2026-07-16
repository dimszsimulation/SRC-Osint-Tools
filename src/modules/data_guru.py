"""SRC — Modul 8: Data Guru (GTK Kemdikbud Open Data)"""

from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from .utils import section_header, export_prompt, safe_get

DAPO = "https://dapo.kemdikbud.go.id"


def run(console: Console, save_history) -> None:
    section_header(console, "👨‍🏫 Data Guru",
                   "Sumber: GTK Kemdikbud — hanya data profesional publik")
    console.print(Panel(
        "[green]✓[/green] Nama  [green]✓[/green] Mapel  [green]✓[/green] Status  "
        "[green]✓[/green] Sertifikasi\n"
        "[red]✗[/red] NIP/NIK  [red]✗[/red] Alamat  [red]✗[/red] Kontak pribadi",
        title="[bold]Data yang ditampilkan[/bold]", border_style="yellow"))

    npsn = Prompt.ask("[bold cyan]NPSN Sekolah (8 digit)[/bold cyan]").strip()
    if not npsn.isdigit() or len(npsn)!=8:
        console.print("[red]NPSN harus 8 digit.[/red]"); return

    r = safe_get(f"{DAPO}/rekap/rekap_gtk_sekolah",
                 params={"npsn":npsn,"semester_id":"20231"})
    data = (r.json() if r and r.status_code==200 and isinstance(r.json(),list) else [])

    if not data:
        console.print(f"[yellow]Data tidak tersedia via API.\nCoba langsung: {DAPO}/sekolah/{npsn}[/yellow]")
        return

    t = Table(title=f"GTK — NPSN {npsn}", box=box.ROUNDED,
              border_style="blue", header_style="bold cyan", show_lines=True)
    for col,w in [("No",4),("Nama",26),("Mapel",20),("Status",12),("Sertif",10)]:
        t.add_column(col, width=w)
    export_list = []
    for i,g in enumerate(data[:20], 1):
        row = {
            "nama":   g.get("nama","-"),
            "mapel":  g.get("mata_pelajaran", g.get("bidang_studi","-")),
            "status": g.get("status_kepegawaian","-"),
            "sertif": g.get("status_sertifikasi","-"),
        }
        t.add_row(str(i), row["nama"], row["mapel"], row["status"], row["sertif"])
        export_list.append(row)
    console.print(t)
    console.print(f"[dim]Total: {len(data)} | Tampil: {min(20,len(data))}[/dim]")
    save_history({"module":"Data Guru","query":f"NPSN:{npsn}"})
    export_prompt(console, export_list, f"guru_{npsn}")
