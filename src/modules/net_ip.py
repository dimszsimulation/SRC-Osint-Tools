"""SRC — N1: IP Lookup (GeoIP · ASN · CIDR) — data publik ipapi.co & bgpview.io"""

import ipaddress
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from .utils import section_header, result_table, export_prompt, safe_json


def _is_valid_ip(s: str) -> bool:
    try:
        ipaddress.ip_address(s)
        return True
    except ValueError:
        return False


def _geoip(ip: str) -> dict | None:
    """ipapi.co — free tier, no auth, data publik."""
    return safe_json(f"https://ipapi.co/{ip}/json/", timeout=10)


def _asn_info(ip: str) -> dict | None:
    """bgpview.io — API publik bebas auth."""
    data = safe_json(f"https://api.bgpview.io/ip/{ip}", timeout=10)
    if data and data.get("status") == "ok":
        return data.get("data", {})
    return None


def run(console: Console, save_history) -> None:
    section_header(console, "🌍 IP Lookup",
                   "GeoIP · ASN · CIDR — Sumber: ipapi.co & bgpview.io (data publik)")

    raw = Prompt.ask("[bold cyan]IP Address[/bold cyan] (kosong = IP publik kamu)").strip()

    if raw and not _is_valid_ip(raw):
        console.print("[red]Format IP tidak valid.[/red]"); return

    target = raw or ""
    console.print(f"\n[cyan]Mengambil info GeoIP{'untuk '+target if target else ' kamu'}...[/cyan]")

    geo = _geoip(target) if target else safe_json("https://ipapi.co/json/")
    if not geo or geo.get("error"):
        console.print("[red]GeoIP gagal — coba lagi nanti.[/red]"); return

    ip_resolved = geo.get("ip", target)

    rows_geo = [
        ("IP",          ip_resolved),
        ("Hostname",    geo.get("hostname","N/A")),
        ("Kota",        geo.get("city","N/A")),
        ("Region",      geo.get("region","N/A")),
        ("Negara",      f"{geo.get('country_name','N/A')} ({geo.get('country','')})"),
        ("Benua",       geo.get("continent_code","N/A")),
        ("Latitude",    str(geo.get("latitude","N/A"))),
        ("Longitude",   str(geo.get("longitude","N/A"))),
        ("Timezone",    geo.get("timezone","N/A")),
        ("ISP/Org",     geo.get("org","N/A")),
        ("ASN",         str(geo.get("asn","N/A"))),
        ("Tipe",        geo.get("network","N/A")),
    ]
    result_table(console, f"GeoIP — {ip_resolved}", rows_geo)

    console.print("\n[cyan]Mengambil info ASN (bgpview.io)...[/cyan]")
    asn_data = _asn_info(ip_resolved)
    if asn_data:
        prefixes = asn_data.get("prefixes", [])
        asns     = asn_data.get("rir_allocation", {})
        rows_asn = [
            ("RIR",       asns.get("rir_name","N/A")),
            ("Alokasi",   asns.get("date_allocated","N/A")),
            ("Prefix",    prefixes[0].get("prefix","N/A") if prefixes else "N/A"),
            ("Prefix Nama", prefixes[0].get("name","N/A") if prefixes else "N/A"),
            ("AS Name",   prefixes[0].get("asn",{}).get("name","N/A") if prefixes else "N/A"),
        ]
        result_table(console, "ASN / CIDR Info", rows_asn)

    # Private/special check
    try:
        ip_obj = ipaddress.ip_address(ip_resolved)
        flags = []
        if ip_obj.is_private:    flags.append("Private")
        if ip_obj.is_loopback:   flags.append("Loopback")
        if ip_obj.is_multicast:  flags.append("Multicast")
        if ip_obj.is_global:     flags.append("Global/Public")
        if flags:
            console.print(f"[dim]IP flags: {', '.join(flags)}[/dim]")
    except Exception:
        pass

    save_history({"module":"IP Lookup","query": ip_resolved})
    all_data = {"geoip": dict(rows_geo),
                "asn": asn_data or {}}
    export_prompt(console, all_data, f"ip_{ip_resolved.replace('.','_')}")
