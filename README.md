# 🔍 SRC — Social Recon Center v2.0

```
  ███████╗██████╗  ██████╗
  ██╔════╝██╔══██╗██╔════╝
  ███████╗██████╔╝██║
  ╚════██║██╔══██╗██║
  ███████║██║  ██║╚██████╗
  ╚══════╝╚═╝  ╚═╝ ╚═════╝
  Social Recon Center v2.0
```

**Developer:** DimszMC  
**GitHub:** https://github.com/dimszmc  
**Platform:** Termux Android · Linux · Python 3.9+  
**License:** MIT

> ⚠ **Disclaimer:** Tools ini hanya untuk penggunaan **legal & edukatif** menggunakan sumber data publik. Pengguna bertanggung jawab penuh atas penggunaannya.

---

## 📋 Daftar Modul

### Core (v1)
| Key | Modul | Sumber Data |
|-----|-------|------------|
| 1 | 📱 OSINT Nomor | phonenumbers (offline) |
| 2 | 🌐 Website OSINT | WHOIS · DNS · SSL · Headers |
| 3 | 🪪 NIK Parser | Format BPS (offline) |
| 4 | 🎵 TikTok Analyzer | oEmbed API resmi |
| 5 | 🔍 Google Helper | Operator resmi Google |
| 6 | 📧 Email Analyzer | DNS publik |
| 7 | 🏫 Data Sekolah | DAPO Kemdikbud Open Data |
| 8 | 👨‍🏫 Data Guru | GTK Kemdikbud Open Data |
| 9 | 🎓 Data Siswa | Panduan kebijakan |

### Network (v2)
| Key | Modul | Sumber Data |
|-----|-------|------------|
| N1 | 🌍 IP Lookup | ipapi.co · bgpview.io |
| N2 | 🔁 Reverse DNS | DNS publik |
| N3 | 📡 Ping & Traceroute | Tools sistem |
| N4 | 🔓 Port Info | IANA reference (offline) |

### Domain Intelligence (v2)
| Key | Modul | Sumber Data |
|-----|-------|------------|
| D1 | 🗂 Subdomain Enum | crt.sh (Cert Transparency) |
| D2 | 🔒 DNSSEC Checker | DNS publik |
| D3 | 🤖 robots.txt Viewer | HTTP publik |
| D4 | 🏷 Domain Intel Full | DNS + HTTP publik |

### Certificate Intelligence (v2)
| Key | Modul | Sumber Data |
|-----|-------|------------|
| C1 | 📜 Cert Intelligence | TLS handshake publik |

### Tools (v2)
| Key | Modul | Keterangan |
|-----|-------|-----------|
| T1 | 🔑 Hash Tools | MD5/SHA1/SHA256/SHA512 |
| T2 | 🖼 Metadata Reader | EXIF · PDF · File info |
| T3 | 👤 Username OSINT | 20 platform public check |
| T4 | 🔗 URL Tools | Parse · Redirect · Encode |
| T5 | 🌐 DNS Toolbox | Full record query |
| T6 | ⚙ Utilities | Base64 · QR · Hex · ROT13 |

### System
| Key | Fungsi |
|-----|--------|
| H | Riwayat pencarian |
| E | Export session |
| DB | Dashboard & statistik |
| P | Plugin Manager |

---

## 🚀 Instalasi

### Termux Android

```bash
# 1. Install Termux dari F-Droid (BUKAN Play Store)
#    https://f-droid.org/packages/com.termux/

# 2. Install git
pkg install git -y

# 3. Clone atau copy project
# Jika dari file ZIP:
cp /sdcard/Download/SRC_v2.zip ~/
cd ~/
unzip SRC_v2.zip
cd SRCv2/

# 4. Jalankan installer
bash install.sh

# 5. Jalankan SRC
bash src_run.sh
```

### Linux / Debian / Ubuntu

```bash
# Clone project
git clone https://github.com/dimszmc/src-osint.git
cd src-osint/

# Install dependencies
pip3 install -r requirements.txt

# Jalankan
python3 src/main.py
```

### Alias Permanen (Opsional)

```bash
echo "alias src='bash ~/SRCv2/src_run.sh'" >> ~/.bashrc
source ~/.bashrc
# Lalu jalankan dengan:
src
```

---

## 📦 Dependencies

### Core (wajib)

| Library | Versi Min | Kegunaan |
|---------|-----------|---------|
| rich | 13.7.0 | Terminal UI |
| colorama | 0.4.6 | Warna terminal |
| requests | 2.31.0 | HTTP client |
| dnspython | 2.6.1 | DNS resolver |
| python-whois | 0.9.4 | WHOIS lookup |
| phonenumbers | 8.13.37 | Validasi nomor |
| beautifulsoup4 | 4.12.3 | HTML parsing |
| tabulate | 0.9.0 | Format tabel |

### Opsional

| Library | Kegunaan |
|---------|---------|
| qrcode | QR generator (T6) |
| Pillow | EXIF extended (T2) |

---

## 📁 Struktur Project

```
SRCv2/
├── src/
│   ├── main.py                   # Entry point, menu, router
│   └── modules/
│       ├── __init__.py
│       ├── utils.py              # Shared utilities
│       ├── dashboard.py          # Dashboard & stats
│       ├── plugin_mgr.py         # Plugin manager
│       │
│       ├── phone.py              # [1] OSINT Nomor
│       ├── website.py            # [2] Website OSINT
│       ├── nik.py                # [3] NIK Parser
│       ├── tiktok.py             # [4] TikTok Analyzer
│       ├── google_helper.py      # [5] Google Helper
│       ├── email_analyzer.py     # [6] Email Analyzer
│       ├── data_sekolah.py       # [7] Data Sekolah
│       ├── data_guru.py          # [8] Data Guru
│       ├── data_siswa.py         # [9] Data Siswa
│       │
│       ├── net_ip.py             # [N1] IP Lookup
│       ├── net_rdns.py           # [N2] Reverse DNS
│       ├── net_ping.py           # [N3] Ping & Traceroute
│       ├── net_ports.py          # [N4] Port Info
│       │
│       ├── dom_subdomain.py      # [D1] Subdomain Enum
│       ├── dom_dnssec.py         # [D2] DNSSEC Checker
│       ├── dom_robots.py         # [D3] robots.txt Viewer
│       ├── dom_intel.py          # [D4] Domain Intel Full
│       │
│       ├── cert_intel.py         # [C1] Cert Intelligence
│       │
│       ├── tool_hash.py          # [T1] Hash Tools
│       ├── tool_metadata.py      # [T2] Metadata Reader
│       ├── tool_username.py      # [T3] Username OSINT
│       ├── tool_url.py           # [T4] URL Tools
│       ├── tool_dns.py           # [T5] DNS Toolbox
│       └── tool_utils.py         # [T6] Utilities
│
├── plugins/                      # Drop-in plugins
│   ├── example_dns_quick.py
│   └── example_ip_quick.py
│
├── config/
│   ├── settings.json             # Konfigurasi global
│   ├── history.json              # Riwayat pencarian
│   ├── theme.json                # Tema warna
│   └── stats.json                # Statistik penggunaan
│
├── exports/                      # Hasil export
├── logs/                         # Log harian
├── assets/                       # Assets tambahan
├── docs/
│   ├── PLUGIN_GUIDE.md           # Panduan membuat plugin
│   └── MODULES.md                # Referensi modul
├── tests/
│   └── test_core.py              # Unit tests
│
├── requirements.txt
├── install.sh                    # Installer Termux
├── src_run.sh                    # Launcher
├── README.md
├── CHANGELOG.md
└── LICENSE
```

---

## 🔌 Membuat Plugin

Buat file `.py` di folder `plugins/` dengan struktur:

```python
# NAME: Nama Plugin
# DESC: Deskripsi singkat
# VERSION: 1.0

from rich.console import Console
from rich.prompt import Prompt

def run(console: Console, save_history) -> None:
    query = Prompt.ask("Input").strip()
    console.print(f"[cyan]Hasil: {query}[/cyan]")
    save_history({"module": "Plugin:Nama", "query": query})
```

Lalu buka SRC → **P (Plugin Manager)** → plugin otomatis terdeteksi.

Panduan lengkap: [`docs/PLUGIN_GUIDE.md`](docs/PLUGIN_GUIDE.md)

---

## 📤 Export Hasil

Setiap modul mendukung export setelah analisis selesai:

| Format | Keterangan |
|--------|-----------|
| `json` | Data terstruktur lengkap |
| `txt` | Teks bersih mudah dibaca |
| `csv` | Kompatibel spreadsheet |
| `md` | Markdown untuk dokumentasi |

File disimpan di `exports/` dengan timestamp otomatis.

---

## 🔧 Troubleshooting

### SSL Error saat install pip
```bash
pkg install openssl-tool -y
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org requests
```

### python-whois error
```bash
pip install python-whois==0.9.4 --force-reinstall
```

### dnspython timeout
```bash
# Cek koneksi DNS
nslookup google.com
# Atau ganti DNS resolver di Termux
echo "nameserver 8.8.8.8" > $PREFIX/etc/resolv.conf
```

### Layar terlalu sempit (Termux)
- Gunakan mode landscape
- Kecilkan font size di Termux settings
- Set terminal width: `export COLUMNS=120`

### ModuleNotFoundError
```bash
# Reinstall semua dependency
pip install -r requirements.txt --force-reinstall
```

### Permission error di Termux
```bash
# Pastikan storage permission
termux-setup-storage
```

---

## ❓ FAQ

**Q: Apakah SRC legal digunakan?**  
A: Ya, selama digunakan untuk tujuan legal. Semua modul menggunakan data publik atau API resmi.

**Q: Apakah SRC butuh internet?**  
A: Sebagian besar modul butuh internet. Yang offline: NIK Parser, Hash Tools, Port Info reference, Utilities.

**Q: Bisa dipakai di Python 3.8?**  
A: Minimum Python 3.9 (karena penggunaan `list[str]` type hints). Disarankan 3.11+.

**Q: Bagaimana cara update SRC?**  
A: Pull dari GitHub atau replace file manual. Config di `config/` aman (tidak tertimpa install.sh).

**Q: Modul Data Siswa bisa digunakan untuk mencari siswa?**  
A: Tidak. Modul ini hanya menampilkan panduan kebijakan akses data yang legal.

**Q: Rate limit API?**  
A: ipapi.co free tier = 1.000 req/hari. crt.sh, DNS publik, dan tools lain tidak ada rate limit signifikan.

---

## 📜 License

MIT License — lihat [LICENSE](LICENSE)

---

## 📝 Changelog

Lihat [CHANGELOG.md](CHANGELOG.md)

---

*SRC v2.0 — Social Recon Center | DimszMC | github.com/dimszmc*
