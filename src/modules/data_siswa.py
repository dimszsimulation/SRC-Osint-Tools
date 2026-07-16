"""SRC — Modul 9: Data Siswa — Panduan Kebijakan
Modul ini TIDAK mengakses data siswa manapun.
Data siswa dilindungi UU No.27/2022 (PDP) & UU No.23/2002 (Perlindungan Anak).
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich import box
from .utils import section_header


def run(console: Console, save_history) -> None:
    section_header(console, "🎓 Data Siswa — Panduan Akses Resmi",
                   "Informasi kebijakan & cara akses yang legal")
    console.print(Panel(
        "[bold red]⛔ Modul ini TIDAK menyediakan pencarian data siswa.[/bold red]\n\n"
        "Data siswa adalah data pribadi anak yang dilindungi:\n"
        "• [cyan]UU No. 27 Tahun 2022[/cyan] — Pelindungan Data Pribadi\n"
        "• [cyan]UU No. 23 Tahun 2002[/cyan] — Perlindungan Anak\n"
        "• [cyan]Permendikbud No. 79/2015[/cyan] — Dapodik",
        border_style="red", padding=(1,2)))

    t = Table(title="✅ Cara Akses Legal", box=box.ROUNDED, border_style="green",
              header_style="bold green", show_lines=True)
    t.add_column("Pemohon", style="bold white", width=22)
    t.add_column("Prosedur", style="cyan")
    for row in [
        ("Siswa/Orang Tua", "Minta langsung ke sekolah dengan identitas"),
        ("Cek NISN Sendiri", "https://nisn.data.kemdikbud.go.id"),
        ("Instansi Pemerintah", "Melalui mekanisme resmi antar instansi"),
        ("Peneliti/Akademisi", "Izin Kemendikbud + Ethical Clearance"),
    ]:
        t.add_row(*row)
    console.print(t)
    console.print(Panel(
        "🌐 [cyan]https://nisn.data.kemdikbud.go.id[/cyan]\n"
        "🌐 [cyan]https://data.kemdikbud.go.id[/cyan]\n"
        "📞 Hotline Kemdikbud: [cyan]1500-005[/cyan]",
        title="[bold]Sumber Resmi[/bold]", border_style="blue"))
    save_history({"module":"Data Siswa","query":"panduan-kebijakan"})
    Prompt.ask("[dim]Tekan Enter untuk kembali[/dim]")
