"""SRC — T2: Metadata Reader (EXIF Image · PDF · Document)
Membaca metadata dari file lokal pengguna.
"""

import struct
from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from .utils import section_header, result_table, export_prompt


# ─── EXIF reader (minimal, no extra lib needed for basic tags) ────────────────

EXIF_TAGS = {
    0x010E: "ImageDescription", 0x010F: "Make",       0x0110: "Model",
    0x0112: "Orientation",      0x011A: "XResolution", 0x011B: "YResolution",
    0x0128: "ResolutionUnit",   0x0131: "Software",    0x0132: "DateTime",
    0x013B: "Artist",           0x013E: "WhitePoint",  0x8769: "ExifIFD",
    0x8825: "GPSIFD",           0x9003: "DateTimeOriginal",
    0x9004: "DateTimeDigitized",0x920A: "FocalLength", 0xA002: "PixelXDimension",
    0xA003: "PixelYDimension",  0x0213: "YCbCrPositioning",
}

def _read_jpeg_exif(path: Path) -> dict:
    """Basic EXIF reader for JPEG without external dependencies."""
    try:
        data = path.read_bytes()
        if data[:2] != b'\xff\xd8':
            return {"Error": "Bukan file JPEG valid"}
        results = {"Format": "JPEG"}

        # Cari APP1 marker (EXIF)
        i = 2
        while i < len(data) - 4:
            if data[i:i+2] == b'\xff\xe1':
                seg_len = struct.unpack(">H", data[i+2:i+4])[0]
                if data[i+4:i+10] == b'Exif\x00\x00':
                    results["EXIF Present"] = "Ya"
                    # Parse basic TIFF header
                    tiff = data[i+10:i+2+seg_len]
                    byte_order = tiff[0:2]
                    endian = "<" if byte_order == b'II' else ">"
                    ifd_offset = struct.unpack(endian+"I", tiff[4:8])[0]
                    n_entries = struct.unpack(endian+"H", tiff[ifd_offset:ifd_offset+2])[0]
                    for j in range(min(n_entries, 30)):
                        entry_start = ifd_offset + 2 + j * 12
                        tag = struct.unpack(endian+"H", tiff[entry_start:entry_start+2])[0]
                        ftype = struct.unpack(endian+"H", tiff[entry_start+2:entry_start+4])[0]
                        count = struct.unpack(endian+"I", tiff[entry_start+4:entry_start+8])[0]
                        value_raw = tiff[entry_start+8:entry_start+12]
                        if tag in EXIF_TAGS and ftype == 2:  # ASCII
                            try:
                                offset = struct.unpack(endian+"I", value_raw)[0]
                                val = tiff[offset:offset+count].decode("ascii","ignore").strip("\x00")
                                if val:
                                    results[EXIF_TAGS[tag]] = val
                            except Exception:
                                pass
                break
            i += 1
        return results
    except Exception as e:
        return {"Error": str(e)}


def _pdf_metadata(path: Path) -> dict:
    """Extract basic PDF metadata from header."""
    try:
        data = path.read_bytes(8192).decode("latin-1", errors="replace")
        if "%PDF-" not in data:
            return {"Error": "Bukan file PDF valid"}
        result = {"Format": "PDF"}
        # Parse PDF version
        result["Version"] = data[data.find("%PDF-"):data.find("%PDF-")+8]
        # Look for metadata in first 8kb
        keys = {"/Title":"Title", "/Author":"Author", "/Subject":"Subject",
                "/Creator":"Creator", "/Producer":"Producer", "/CreationDate":"CreationDate",
                "/ModDate":"ModDate", "/Keywords":"Keywords"}
        for pdf_key, label in keys.items():
            if pdf_key in data:
                idx = data.find(pdf_key) + len(pdf_key)
                rest = data[idx:idx+200].strip()
                if rest.startswith("("):
                    end = rest.find(")")
                    if end > 0:
                        result[label] = rest[1:end].strip()[:100]
        return result
    except Exception as e:
        return {"Error": str(e)}


def _generic_metadata(path: Path) -> dict:
    """General file info."""
    import os, time
    stat = path.stat()
    return {
        "Nama File":    path.name,
        "Ekstensi":     path.suffix,
        "Ukuran":       f"{stat.st_size:,} bytes ({stat.st_size/1024:.1f} KB)",
        "Dibuat":       time.ctime(stat.st_ctime),
        "Dimodifikasi": time.ctime(stat.st_mtime),
        "Diakses":      time.ctime(stat.st_atime),
    }


def run(console: Console, save_history) -> None:
    section_header(console, "🖼  Metadata Reader",
                   "Baca metadata file lokal — EXIF · PDF · General")

    fp = Prompt.ask("[bold cyan]Path file[/bold cyan]").strip().strip("'\"")
    path = Path(fp)

    if not path.exists():
        console.print(f"[red]File tidak ditemukan: {fp}[/red]")
        return

    ext = path.suffix.lower()
    meta = _generic_metadata(path)

    if ext in (".jpg", ".jpeg"):
        console.print("\n[cyan]Membaca EXIF JPEG...[/cyan]")
        exif = _read_jpeg_exif(path)
        meta.update(exif)
        if len(exif) <= 2:
            console.print("[dim]EXIF minimal — untuk analisis lengkap install: pip install Pillow exifread[/dim]")
    elif ext == ".pdf":
        console.print("\n[cyan]Membaca PDF metadata...[/cyan]")
        meta.update(_pdf_metadata(path))

    result_table(console, f"Metadata — {path.name}",
                 [(k,v) for k,v in meta.items()])

    console.print(Panel(
        "[dim]Catatan: Metadata bisa mengandung informasi sensitif (lokasi GPS, software, author).\n"
        "Hapus metadata sebelum membagikan file ke publik menggunakan tools seperti ExifTool.[/dim]",
        border_style="yellow"))

    save_history({"module":"Metadata Reader","query":path.name})
    export_prompt(console, meta, f"metadata_{path.stem}")
