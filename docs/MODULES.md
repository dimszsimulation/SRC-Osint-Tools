# 📚 SRC v2.0 — Dokumentasi Modul

**Developer:** DimszMC | **GitHub:** https://github.com/dimszmc

---

## Core Modules (v1 + v2)

### [1] OSINT Nomor — `phone.py`
- **Sumber:** Google libphonenumber (database offline, publik)
- **Output:** Format internasional, nasional, E.164, negara, operator, timezone, tipe nomor
- **Tidak:** Tracking real-time, akses jaringan operator

### [2] Website OSINT — `website.py`
- **Sumber:** WHOIS publik, DNS resolver publik, TLS handshake, HTTP headers
- **Output:** WHOIS registrar/dates, DNS records, SSL cert info, security header analysis
- **Tidak:** Crawling konten, bypass auth

### [3] NIK Parser — `nik.py`
- **Sumber:** Struktur format NIK publik (BPS/Dukcapil)
- **Output:** Kode provinsi/kab/kec, jenis kelamin, perkiraan tanggal lahir
- **Tidak:** Akses database kependudukan, verifikasi identitas

### [4] TikTok Analyzer — `tiktok.py`
- **Sumber:** TikTok oEmbed API resmi
- **Output:** Nama tampilan, author URL
- **Tidak:** Scraping, bypass autentikasi, akses data privat

### [5] Google Helper — `google_helper.py`
- **Output:** Query Google Dork legal dengan operator resmi (site:, filetype:, intitle:, dll)
- **Tidak:** Scraping Google, bypassing

### [6] Email Analyzer — `email_analyzer.py`
- **Sumber:** DNS publik (MX, TXT, SPF, DMARC)
- **Output:** Validasi format, MX records, SPF, DMARC, security score
- **Tidak:** Akses inbox, verifikasi keberadaan akun

### [7] Data Sekolah — `data_sekolah.py`
- **Sumber:** DAPO Kemdikbud (Open Data resmi pemerintah)
- **Output:** Nama, NPSN, jenjang, alamat, akreditasi
- **Tidak:** Data siswa, data pribadi guru

### [8] Data Guru — `data_guru.py`
- **Sumber:** GTK Kemdikbud (Open Data resmi)
- **Output:** Nama, mapel, status kepegawaian, sertifikasi
- **Tidak:** NIP/NIK, alamat rumah, kontak pribadi

### [9] Data Siswa — `data_siswa.py`
- **Output:** Panduan kebijakan akses data siswa yang legal
- **Tidak:** Mencari atau menampilkan data siswa manapun

---

## Network Tools

### [N1] IP Lookup — `net_ip.py`
- **Sumber:** ipapi.co (free, no auth), bgpview.io (API publik)
- **Output:** GeoIP (kota, negara, lat/lon), ASN, CIDR, ISP, timezone
- **Catatan:** Free tier ipapi.co = 1000 req/hari

### [N2] Reverse DNS — `net_rdns.py`
- **Sumber:** DNS publik (PTR record), socket.gethostbyaddr
- **Output:** Hostname, PTR record, forward confirmation (match/mismatch)

### [N3] Ping & Traceroute — `net_ping.py`
- **Sumber:** subprocess — tool ping/traceroute sistem
- **Output:** Ping latency & packet loss, traceroute hops
- **Catatan:** Membutuhkan izin jaringan; traceroute opsional

### [N4] Port Information — `net_ports.py`
- **Sumber:** Database IANA well-known ports (offline)
- **Output:** Nama port, protokol, deskripsi, kategori
- **Tidak:** Port scanning, koneksi ke host manapun

---

## Domain Intelligence

### [D1] Subdomain Enumeration — `dom_subdomain.py`
- **Sumber:** crt.sh (Certificate Transparency Log — Mozilla/Google, publik)
- **Output:** Daftar subdomain yang pernah mendapat SSL cert
- **Tidak:** DNS brute force, scanning aktif

### [D2] DNSSEC Checker — `dom_dnssec.py`
- **Sumber:** DNS publik (DNSKEY, DS, RRSIG records)
- **Output:** Status DNSSEC, jumlah key/signature

### [D3] robots.txt Viewer — `dom_robots.py`
- **Sumber:** HTTP GET ke /robots.txt dan /sitemap.xml (file publik)
- **Output:** Isi robots.txt, daftar sitemap

### [D4] Domain Intel Full — `dom_intel.py`
- **Sumber:** DNS publik (SPF, DMARC, DKIM), HTTP headers
- **Output:** Email security records lengkap, security header score

---

## Certificate Intelligence

### [C1] Cert Intelligence — `cert_intel.py`
- **Sumber:** TLS handshake langsung (data publik)
- **Output:** Subject, Issuer, SAN, tanggal expiry, TLS version, cipher suite, security warnings

---

## Tools

### [T1] Hash Tools — `tool_hash.py`
- **Output:** MD5, SHA1, SHA256, SHA512 dari teks atau file lokal
- **Catatan:** Semua operasi offline/lokal

### [T2] Metadata Reader — `tool_metadata.py`
- **Output:** EXIF dari JPEG (built-in parser), metadata PDF, info file umum
- **Catatan:** Hanya file lokal pengguna; parser JPEG built-in (tidak perlu Pillow)

### [T3] Username OSINT — `tool_username.py`
- **Sumber:** HTTP HEAD/GET ke URL profil publik (20 platform)
- **Output:** Status availability per platform, direct profile URLs
- **Tidak:** Login, scraping data profil, bypass auth

### [T4] URL Tools — `tool_url.py`
- **Output:** URL parsing, redirect chain tracker, URL encode/decode, canonical URL
- **Catatan:** Redirect tracker mengikuti chain hingga 10 hop

### [T5] DNS Toolbox — `tool_dns.py`
- **Sumber:** DNS resolver publik
- **Output:** A, AAAA, MX, TXT, NS, SOA, CNAME, PTR, CAA, SRV records

### [T6] Utilities — `tool_utils.py`
- **Output:** Base64 encode/decode, URL encode/decode, QR generator, Hex encode/decode, ROT13, Binary encode

---

## System

### [H] History — `utils.py::show_history_table`
- Tampilkan 30 riwayat terakhir, opsi clear atau export

### [E] Export — `utils.py::export_session_menu`
- Export seluruh riwayat session ke JSON/TXT/CSV/MD

### [DB] Dashboard — `dashboard.py`
- Total scan, top modul, recent activity

### [P] Plugin Manager — `plugin_mgr.py`
- Discover, list, dan load plugin dari `plugins/`

---

*SRC v2.0 Modules Reference — DimszMC*
