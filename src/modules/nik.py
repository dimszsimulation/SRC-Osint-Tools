"""SRC — Modul 3: NIK Parser Indonesia"""

from rich.console import Console
from rich.prompt import Prompt
from .utils import section_header, result_table, export_prompt

PROVINSI = {
    "11":"Aceh","12":"Sumatera Utara","13":"Sumatera Barat","14":"Riau",
    "15":"Jambi","16":"Sumatera Selatan","17":"Bengkulu","18":"Lampung",
    "19":"Kep. Bangka Belitung","21":"Kep. Riau","31":"DKI Jakarta",
    "32":"Jawa Barat","33":"Jawa Tengah","34":"DI Yogyakarta","35":"Jawa Timur",
    "36":"Banten","51":"Bali","52":"NTB","53":"NTT","61":"Kalimantan Barat",
    "62":"Kalimantan Tengah","63":"Kalimantan Selatan","64":"Kalimantan Timur",
    "65":"Kalimantan Utara","71":"Sulawesi Utara","72":"Sulawesi Tengah",
    "73":"Sulawesi Selatan","74":"Sulawesi Tenggara","75":"Gorontalo",
    "76":"Sulawesi Barat","81":"Maluku","82":"Maluku Utara",
    "91":"Papua Barat","94":"Papua",
}
BULAN = ["","Januari","Februari","Maret","April","Mei","Juni",
         "Juli","Agustus","September","Oktober","November","Desember"]


def parse_nik(nik: str) -> dict | None:
    nik = nik.strip().replace(" ","").replace("-","")
    if not nik.isdigit() or len(nik) != 16:
        return None
    kp, kk, kec = nik[0:2], nik[2:4], nik[4:6]
    tgl, bln, thn_2d = int(nik[6:8]), int(nik[8:10]), nik[10:12]
    urut = nik[12:16]
    jk   = "Perempuan" if tgl > 40 else "Laki-laki"
    tgl  = tgl - 40 if tgl > 40 else tgl
    thn  = f"19{thn_2d}" if int(thn_2d) > 24 else f"20{thn_2d}"
    bln_str = BULAN[bln] if 1 <= bln <= 12 else f"Bulan-{bln:02d}"
    return {
        "nik": nik, "kode_provinsi": kp, "kode_kab": f"{kp}{kk}",
        "kode_kec": f"{kp}{kk}{kec}", "provinsi": PROVINSI.get(kp,"Tidak diketahui"),
        "tanggal_lahir": f"{tgl:02d} {bln_str} {thn}",
        "jenis_kelamin": jk, "nomor_urut": urut,
    }


def run(console: Console, save_history) -> None:
    section_header(console, "🪪  NIK Parser",
                   "Parsing struktur format NIK — tidak mengakses database kependudukan")
    nik = Prompt.ask("[bold cyan]NIK (16 digit)[/bold cyan]").strip()
    r = parse_nik(nik)
    if not r:
        console.print("[red]NIK tidak valid (harus 16 digit angka).[/red]")
        return
    rows = [
        ("NIK", r["nik"]),
        ("Kode Provinsi", f"{r['kode_provinsi']} → {r['provinsi']}"),
        ("Kode Kab/Kota", r["kode_kab"]),
        ("Kode Kecamatan", r["kode_kec"]),
        ("Jenis Kelamin", r["jenis_kelamin"]),
        ("Tanggal Lahir (perkiraan)", r["tanggal_lahir"]),
        ("Nomor Urut", r["nomor_urut"]),
    ]
    result_table(console, "NIK Parser", rows)
    console.print("[dim]NIK adalah data pribadi — jangan sebarkan NIK orang lain.[/dim]")
    save_history({"module": "NIK Parser", "query": f"NIK-{nik[:6]}xxxxxxxxxx"})
    export_prompt(console, r, "nik_parse")
