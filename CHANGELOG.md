# 📋 CHANGELOG — SRC (Social Recon Center)

Developer: **DimszMC** | GitHub: https://github.com/dimszmc

---

## [2.0.0] — 2025

### ✨ Added — Network Tools
- **N1 IP Lookup** — GeoIP via ipapi.co + ASN via bgpview.io
- **N2 Reverse DNS** — PTR lookup + forward confirmation
- **N3 Ping & Traceroute** — subprocess system tools
- **N4 Port Information** — IANA well-known port reference (offline)

### ✨ Added — Domain Intelligence
- **D1 Subdomain Enumeration** — Certificate Transparency via crt.sh
- **D2 DNSSEC Checker** — DNSKEY, DS, RRSIG record validation
- **D3 robots.txt Viewer** — robots.txt & sitemap.xml viewer
- **D4 Domain Intel Full** — SPF + DMARC + DKIM + Security Headers

### ✨ Added — Certificate Intelligence
- **C1 Cert Intelligence** — SSL chain, TLS version, cipher, expiry, SAN

### ✨ Added — Tools
- **T1 Hash Tools** — MD5, SHA1, SHA256, SHA512, file hash
- **T2 Metadata Reader** — EXIF (built-in JPEG parser), PDF metadata
- **T3 Username OSINT** — 20 platform availability check (concurrent)
- **T4 URL Tools** — Parse, redirect tracker, encode/decode, canonical
- **T5 DNS Toolbox** — Full record query (A/AAAA/MX/TXT/NS/SOA/CNAME/PTR/CAA/SRV)
- **T6 Utilities** — Base64, URL, Hex, ROT13, Binary, QR generator

### ✨ Added — System
- **Dashboard** — Total scan, module usage stats, recent activity
- **Plugin System** — Drop-in plugins di `plugins/` tanpa edit source
- **Export Manager** — TXT, JSON, CSV, Markdown
- **Statistics tracking** — `config/stats.json`
- **Theme config** — `config/theme.json`
- **Concurrent username checking** — ThreadPoolExecutor 10 workers
- **Launcher `src_run.sh`** — Dependency check + auto folder creation

### 🔧 Improved
- Main menu redesigned — dua kolom per section, lebih compact
- Module router menggunakan `importlib` — lazy loading
- `utils.py` diperluas: `safe_json()`, `spinner()`, multi-format export (MD support)
- History max 200 entries (naik dari 100)
- Error handling lebih robust di semua modul

### 📦 New files
- `config/theme.json` — konfigurasi tema
- `config/stats.json` — statistik penggunaan
- `plugins/example_dns_quick.py` — contoh plugin
- `plugins/example_ip_quick.py` — contoh plugin kedua
- `docs/PLUGIN_GUIDE.md` — panduan membuat plugin
- `docs/MODULES.md` — referensi semua modul
- `tests/test_core.py` — unit tests
- `CHANGELOG.md` — file ini

---

## [1.0.0] — 2025

### ✨ Added — Core Modules
- **[1] OSINT Nomor** — phonenumbers (libphonenumber Google, offline)
- **[2] Website OSINT** — WHOIS, DNS, SSL, HTTP headers
- **[3] NIK Parser** — Parsing format NIK Indonesia (BPS/Dukcapil)
- **[4] TikTok Analyzer** — oEmbed API resmi TikTok
- **[5] Google Helper** — Generator Google Dork legal (12 template)
- **[6] Email Analyzer** — MX, SPF, DMARC via DNS publik
- **[7] Data Sekolah** — DAPO Kemdikbud Open Data
- **[8] Data Guru** — GTK Kemdikbud Open Data
- **[9] Data Siswa** — Panduan kebijakan (non-lookup)

### ✨ Added — System
- Banner ASCII SRC
- Riwayat pencarian lokal (`config/history.json`)
- Export ke TXT dan JSON
- Logging harian (`logs/src_YYYYMMDD.log`)
- Installer `install.sh` untuk Termux

---

## Format

- `✨ Added` — fitur baru
- `🔧 Improved` — perbaikan/peningkatan
- `🐛 Fixed` — bug fix
- `⚠ Deprecated` — akan dihapus di versi berikutnya
- `🗑 Removed` — dihapus
- `🔒 Security` — perbaikan keamanan
