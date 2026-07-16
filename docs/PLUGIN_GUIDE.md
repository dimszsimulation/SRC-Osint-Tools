# 🔌 SRC Plugin Development Guide

**Developer:** DimszMC | **GitHub:** https://github.com/dimszmc

---

## Apa itu Plugin SRC?

Plugin adalah modul Python tambahan yang bisa kamu buat sendiri tanpa mengubah source utama SRC. Plugin diletakkan di folder `plugins/` dan akan otomatis terdeteksi oleh Plugin Manager.

---

## Struktur Plugin

```python
# NAME: Nama Plugin Kamu
# DESC: Deskripsi singkat apa yang dilakukan plugin ini
# VERSION: 1.0
# AUTHOR: Nama kamu

"""
Deskripsi panjang (opsional).
"""

from rich.console import Console
from rich.prompt import Prompt

def run(console: Console, save_history) -> None:
    """
    Entry point plugin — wajib ada.
    
    Args:
        console: Rich Console instance (gunakan untuk semua output)
        save_history: callable(dict) — simpan ke riwayat SRC
    """
    console.print("[bold cyan]Plugin saya berjalan![/bold cyan]")
    
    query = Prompt.ask("Input").strip()
    
    # ... logika plugin kamu ...
    
    # Simpan ke history
    save_history({"module": "Plugin:NamaKamu", "query": query})
```

---

## Aturan Wajib

| Aturan | Detail |
|--------|--------|
| **File location** | Harus di `plugins/*.py` |
| **Fungsi `run()`** | Wajib ada, signature: `run(console, save_history)` |
| **Header komentar** | NAME, DESC, VERSION di 10 baris pertama |
| **Output via console** | Gunakan `console.print()`, bukan `print()` |
| **Legal & etis** | Tidak boleh melanggar kebijakan OSINT SRC |

---

## Yang TIDAK Boleh Dilakukan Plugin

- ❌ Hacking / exploit / brute force
- ❌ Scraping data pribadi
- ❌ Bypass login / autentikasi
- ❌ Port scanning aktif
- ❌ Phishing / credential theft
- ❌ Mengakses data tanpa izin

---

## Library yang Bisa Digunakan

Plugin bisa mengimport library apapun yang sudah terinstall:

```python
# Tersedia by default (dari requirements.txt SRC)
import requests
import dns.resolver
import phonenumbers
import whois
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt
from rich import box

# Dari standard library Python
import json, re, socket, hashlib, base64
import urllib.parse, subprocess, pathlib
```

---

## Import Utilities SRC

Plugin bisa menggunakan utilities bawaan SRC:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from modules.utils import (
    section_header,   # Panel header bergaya
    result_table,     # Tabel dua kolom Field/Value
    export_prompt,    # Prompt export ke file
    safe_get,         # HTTP GET dengan error handling
    safe_json,        # HTTP GET + parse JSON
)
```

---

## Contoh Plugin Lengkap

```python
# NAME: WHOIS Quick
# DESC: WHOIS lookup singkat satu domain
# VERSION: 1.0
# AUTHOR: Kamu

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import whois
from rich.console import Console
from rich.prompt import Prompt
from modules.utils import section_header, result_table, export_prompt


def run(console: Console, save_history) -> None:
    section_header(console, "🔍 WHOIS Quick", "Plugin WHOIS sederhana")
    
    domain = Prompt.ask("[bold cyan]Domain[/bold cyan]").strip()
    if not domain:
        return
    
    try:
        w = whois.whois(domain)
        rows = [
            ("Domain",    domain),
            ("Registrar", str(w.registrar or "N/A")),
            ("Expired",   str(w.expiration_date or "N/A")[:19]),
            ("Country",   str(w.country or "N/A")),
        ]
        result_table(console, f"WHOIS — {domain}", rows)
        save_history({"module": "Plugin:WHOIS Quick", "query": domain})
        export_prompt(console, dict(rows), f"whois_{domain}")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
```

---

## Cara Install Plugin

1. Simpan file `.py` di folder `plugins/`
2. Buka SRC → Pilih menu **P (Plugin Manager)**
3. Plugin akan otomatis terdeteksi
4. Pilih nomor plugin untuk menjalankan

---

## Tips Development

- Gunakan `console.print()` dengan [Rich markup](https://rich.readthedocs.io/) untuk output cantik
- Handle exception dengan baik — jangan biarkan plugin crash SRC
- Test plugin kamu: `python3 -c "from plugins.nama_plugin import run; print('OK')"`
- Selalu simpan ke history dengan `save_history()`
- Gunakan `export_prompt()` agar user bisa export hasil

---

*SRC v2.0 Plugin System — DimszMC*
