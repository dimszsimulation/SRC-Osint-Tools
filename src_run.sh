#!/data/data/com.termux/files/usr/bin/bash
# ============================================================
#  SRC v2.1 — Launcher
#  Developer: DimszMC | github.com/dimszmc
# ============================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

C='\033[0;36m' Y='\033[1;33m' R='\033[0;31m' G='\033[0;32m' RESET='\033[0m'

# ─── Check Python ────────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo -e "${R}✗ Python3 tidak ditemukan. Jalankan: bash install.sh${RESET}"
    exit 1
fi

# ─── Check minimum Python version (3.9+) ─────────────────────
PYVER=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
PYMAJ=$(echo "$PYVER" | cut -d. -f1)
PYMIN=$(echo "$PYVER" | cut -d. -f2)
if [ "$PYMAJ" -lt 3 ] || { [ "$PYMAJ" -eq 3 ] && [ "$PYMIN" -lt 9 ]; }; then
    echo -e "${Y}⚠  Python $PYVER terdeteksi. SRC membutuhkan Python 3.9+${RESET}"
fi

# ─── Check core dependencies ─────────────────────────────────
MISSING=()
for mod in rich requests dns phonenumbers whois colorama; do
    python3 -c "import $mod" 2>/dev/null || MISSING+=("$mod")
done

if [ ${#MISSING[@]} -gt 0 ]; then
    echo -e "${Y}⚠  Library berikut tidak ditemukan: ${MISSING[*]}${RESET}"
    echo -e "${Y}   Jalankan: bash install.sh${RESET}"
    echo ""
    read -r -p "Lanjutkan tetap (mungkin error)? [y/N] " confirm
    [[ "$confirm" =~ ^[Yy]$ ]] || exit 1
fi

# ─── Ensure folder structure ─────────────────────────────────
mkdir -p "$SCRIPT_DIR/exports" "$SCRIPT_DIR/logs" \
         "$SCRIPT_DIR/plugins" "$SCRIPT_DIR/config"

[ -f "$SCRIPT_DIR/config/history.json" ] || echo "[]" > "$SCRIPT_DIR/config/history.json"
[ -f "$SCRIPT_DIR/config/stats.json"   ] || \
    echo '{"total_scan":0,"modules":{},"last_activity":null}' > "$SCRIPT_DIR/config/stats.json"

# ─── Launch ──────────────────────────────────────────────────
exec python3 src/main.py "$@"
