"""SRC — Modul 1: OSINT Nomor Telepon"""

import phonenumbers
from phonenumbers import geocoder, carrier, timezone as pn_tz
from rich.console import Console
from rich.prompt import Prompt
from .utils import section_header, result_table, export_prompt


def run(console: Console, save_history) -> None:
    section_header(console, "📱 OSINT Nomor Telepon",
                   "Sumber: Google libphonenumber (database offline publik)")
    console.print("[dim]Format: +6281234567890  |  +1202555...  |  dll[/dim]\n")

    raw = Prompt.ask("[bold cyan]Nomor Telepon[/bold cyan]").strip()
    if not raw:
        return

    try:
        parsed = phonenumbers.parse(raw, None)
    except phonenumbers.phonenumberutil.NumberParseException as e:
        console.print(f"[red]Gagal parse: {e}[/red]")
        return

    is_valid   = phonenumbers.is_valid_number(parsed)
    is_poss    = phonenumbers.is_possible_number(parsed)
    country    = geocoder.description_for_number(parsed, "id") or "N/A"
    operator   = carrier.name_for_number(parsed, "id") or "Tidak tersedia"
    tzones     = pn_tz.time_zones_for_number(parsed)
    tz_str     = ", ".join(tzones) if tzones else "N/A"

    nt_map = {
        phonenumbers.PhoneNumberType.MOBILE:              "Mobile",
        phonenumbers.PhoneNumberType.FIXED_LINE:          "Fixed Line",
        phonenumbers.PhoneNumberType.FIXED_LINE_OR_MOBILE:"Fixed/Mobile",
        phonenumbers.PhoneNumberType.TOLL_FREE:           "Toll Free",
        phonenumbers.PhoneNumberType.PREMIUM_RATE:        "Premium Rate",
        phonenumbers.PhoneNumberType.VOIP:                "VoIP",
        phonenumbers.PhoneNumberType.UNKNOWN:             "Unknown",
    }
    num_type = nt_map.get(phonenumbers.number_type(parsed), "Unknown")
    intl     = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
    natl     = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.NATIONAL)
    e164     = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)

    rows = [
        ("Input",               raw),
        ("Format Internasional", intl),
        ("Format Nasional",     natl),
        ("E.164",               e164),
        ("Kode Negara",         f"+{parsed.country_code}"),
        ("Nomor Nasional",      str(parsed.national_number)),
        ("Negara/Wilayah",      country),
        ("Operator (publik)",   operator),
        ("Zona Waktu",          tz_str),
        ("Tipe Nomor",          num_type),
        ("Valid?",              "[green]Ya[/green]" if is_valid  else "[red]Tidak[/red]"),
        ("Possible?",           "[green]Ya[/green]" if is_poss   else "[red]Tidak[/red]"),
    ]
    result_table(console, f"Hasil OSINT — {intl}", rows)
    console.print("[dim]Data berasal dari library phonenumbers (offline). Tidak ada tracking.[/dim]")

    save_history({"module": "OSINT Nomor", "query": raw})
    export_prompt(console, {r[0]: r[1] for r in rows}, "phone")
