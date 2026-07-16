#!/data/data/com.termux/files/usr/bin/bash
# ============================================================
#  SRC — Social Recon Center v2.0
#  Installer untuk Termux Android / Linux
#  Developer: DimszMC | github.com/dimszmc
# ============================================================

set -e

# ─── Colors ──────────────────────────────────────────────────
R='\033[0;31m'  Y='\033[1;33m'  C='\033[0;36m'
G='\033[0;32m'  B='\033[0;34m'  W='\033[1;37m'
D='\033[2m'     RESET='\033[0m'

# ─── Banner ──────────────────────────────────────────────────
clear
echo -e "${C}"
echo "  ███████╗██████╗  ██████╗"
echo "  ██╔════╝██╔══██╗██╔════╝"
echo "  ███████╗██████╔╝██║     "
echo "  ╚════██║██╔══██╗██║     "
echo "  ███████║██║  ██║╚██████╗"
echo "  ╚══════╝╚═╝  ╚═╝ ╚═════╝"
echo -e "${RESET}"
echo -e "${W}  Social Recon Center v2.1 — Installer${RESET}"
echo -e "${Y}  Developer: DimszMC | github.com/dimszmc${RESET}"
echo -e "${D}  Platform: Termux Android / Linux${RESET}"
echo ""

# ─── Helpers ─────────────────────────────────────────────────
step() { echo -e "\n${C}[${1}/${TOTAL}]${RESET} ${W}${2}${RESET}"; }
ok()   { echo -e "  ${G}✓${RESET} ${1}"; }
warn() { echo -e "  ${Y}⚠${RESET}  ${1}"; }
err()  { echo -e "  ${R}✗${RESET} ${1}"; }
TOTAL=7

# ─── Detect platform ─────────────────────────────────────────
IS_TERMUX=false
if [ -d "/data/data/com.termux" ]; then
    IS_TERMUX=true
fi

# ─── Step 1: Check internet ───────────────────────────────────
step 1 "Cek koneksi internet..."
if curl -s --max-time 5 https://pypi.org > /dev/null 2>&1; then
    ok "Koneksi internet OK"
else
    err "Tidak ada koneksi internet. Cek WiFi/data."
    exit 1
fi

# ─── Step 2: Update packages ─────────────────────────────────
step 2 "Update package list..."
if $IS_TERMUX; then
    pkg update -y -o Dpkg::Options::="--force-confnew" 2>/dev/null | tail -3
    ok "Termux packages updated"
else
    apt-get update -qq 2>/dev/null || warn "apt update gagal (non-fatal)"
fi

# ─── Step 3: Install system dependencies ─────────────────────
step 3 "Install dependensi sistem..."
if $IS_TERMUX; then
    for pkg in python python-pip openssl-tool libxml2 libxslt curl; do
        pkg install -y "$pkg" 2>/dev/null && ok "$pkg" || warn "$pkg mungkin sudah ada"
    done
else
    for pkg in python3 python3-pip openssl curl; do
        apt-get install -y -qq "$pkg" 2>/dev/null && ok "$pkg" || warn "$pkg mungkin sudah ada"
    done
fi

# ─── Step 4: Upgrade pip ─────────────────────────────────────
step 4 "Upgrade pip..."
PIP_OUT=$(python3 -m pip install --upgrade pip 2>&1)
PIP_EXIT=$?
if [ $PIP_EXIT -eq 0 ]; then
    if echo "$PIP_OUT" | grep -q "already up-to-date\|already up to date\|Requirement already satisfied"; then
        ok "pip sudah versi terbaru"
    else
        ok "pip berhasil di-upgrade"
    fi
else
    warn "pip upgrade gagal — lanjutkan dengan versi yang ada"
fi

# ─── Step 5: Install Python requirements ─────────────────────
step 5 "Install library Python..."

CORE_DEPS=(
    "rich>=13.7.0"
    "colorama>=0.4.6"
    "requests>=2.31.0"
    "dnspython>=2.6.1"
    "python-whois>=0.9.4"
    "phonenumbers>=8.13.37"
    "beautifulsoup4>=4.12.3"
    "tabulate>=0.9.0"
)

OPTIONAL_DEPS=(
    "qrcode>=7.4.2"
)

install_pkg() {
    local pkg="$1"
    local name
    name=$(echo "$pkg" | sed 's/[>=<].*//')
    if pip install "$pkg" --quiet 2>/dev/null; then
        ok "$name"
    else
        warn "$name — gagal (coba manual: pip install $pkg)"
    fi
}

echo "  Core dependencies:"
for dep in "${CORE_DEPS[@]}"; do
    install_pkg "$dep"
done

echo "  Optional dependencies:"
for dep in "${OPTIONAL_DEPS[@]}"; do
    install_pkg "$dep"
done

# ─── Step 6: Create folder structure ─────────────────────────
step 6 "Setup folder & config..."
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

for dir in exports logs plugins assets docs tests; do
    mkdir -p "$SCRIPT_DIR/$dir"
    ok "/$dir"
done

# Config defaults (jangan overwrite jika sudah ada)
if [ ! -f "$SCRIPT_DIR/config/history.json" ]; then
    echo "[]" > "$SCRIPT_DIR/config/history.json"
    ok "/config/history.json dibuat"
fi
if [ ! -f "$SCRIPT_DIR/config/stats.json" ]; then
    echo '{"total_scan":0,"modules":{},"last_activity":null}' > "$SCRIPT_DIR/config/stats.json"
    ok "/config/stats.json dibuat"
fi

# ─── Step 7: Create launcher ─────────────────────────────────
step 7 "Membuat launcher src_run.sh..."
cat > "$SCRIPT_DIR/src_run.sh" << 'LAUNCHER_EOF'
#!/data/data/com.termux/files/usr/bin/bash
# SRC v2.0 Launcher — DimszMC
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ─── Dependency quick-check ───────────────────────────────────
python3 -c "import rich, requests, dns, phonenumbers, whois, colorama" 2>/dev/null || {
    echo -e "\033[1;33m⚠  Dependency tidak lengkap. Jalankan: bash install.sh\033[0m"
    exit 1
}

# ─── Launch ───────────────────────────────────────────────────
python3 src/main.py "$@"
LAUNCHER_EOF

chmod +x "$SCRIPT_DIR/src_run.sh"
ok "src_run.sh dibuat & executable"

# ─── Done ────────────────────────────────────────────────────
echo ""
echo -e "${G}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo -e "${G}  ✅  Instalasi SRC v2.1 selesai!${RESET}"
echo -e "${G}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo ""
echo -e "${W}  Cara menjalankan:${RESET}"
echo -e "    ${C}bash src_run.sh${RESET}"
echo -e "    atau: ${C}python3 src/main.py${RESET}"
echo ""
echo -e "${Y}  Alias permanen (opsional):${RESET}"
echo -e "    ${D}echo \"alias src='bash $(pwd)/src_run.sh'\" >> ~/.bashrc${RESET}"
echo -e "    ${D}source ~/.bashrc${RESET}"
echo -e "    ${D}src${RESET}"
echo ""
