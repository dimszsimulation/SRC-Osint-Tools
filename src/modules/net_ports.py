"""SRC — N4: Port Information
Referensi informasi port standar dari IANA (data publik).
Modul ini TIDAK melakukan port scanning aktif, probing, atau reconnaissance ilegal.
"""

from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table
from rich.panel import Panel
from rich import box
from .utils import section_header, export_prompt

# Daftar port standar IANA — data publik (https://www.iana.org/assignments/service-names-port-numbers)
WELL_KNOWN_PORTS: dict[int, dict] = {
    20:   {"name":"FTP-Data",      "protocol":"TCP","desc":"File Transfer Protocol (data)"},
    21:   {"name":"FTP",           "protocol":"TCP","desc":"File Transfer Protocol (control)"},
    22:   {"name":"SSH",           "protocol":"TCP","desc":"Secure Shell — remote access terenkripsi"},
    23:   {"name":"Telnet",        "protocol":"TCP","desc":"Telnet (tidak terenkripsi, hindari)"},
    25:   {"name":"SMTP",          "protocol":"TCP","desc":"Simple Mail Transfer Protocol"},
    53:   {"name":"DNS",           "protocol":"TCP/UDP","desc":"Domain Name System"},
    67:   {"name":"DHCP Server",   "protocol":"UDP","desc":"Dynamic Host Configuration Protocol"},
    68:   {"name":"DHCP Client",   "protocol":"UDP","desc":"DHCP Client"},
    80:   {"name":"HTTP",          "protocol":"TCP","desc":"HyperText Transfer Protocol"},
    110:  {"name":"POP3",          "protocol":"TCP","desc":"Post Office Protocol v3"},
    123:  {"name":"NTP",           "protocol":"UDP","desc":"Network Time Protocol"},
    143:  {"name":"IMAP",          "protocol":"TCP","desc":"Internet Message Access Protocol"},
    161:  {"name":"SNMP",          "protocol":"UDP","desc":"Simple Network Management Protocol"},
    194:  {"name":"IRC",           "protocol":"TCP","desc":"Internet Relay Chat"},
    389:  {"name":"LDAP",          "protocol":"TCP","desc":"Lightweight Directory Access Protocol"},
    443:  {"name":"HTTPS",         "protocol":"TCP","desc":"HTTP over TLS/SSL"},
    445:  {"name":"SMB",           "protocol":"TCP","desc":"Server Message Block (Windows sharing)"},
    465:  {"name":"SMTPS",         "protocol":"TCP","desc":"SMTP over SSL"},
    587:  {"name":"SMTP Submission","protocol":"TCP","desc":"Email submission (auth)"},
    636:  {"name":"LDAPS",         "protocol":"TCP","desc":"LDAP over SSL"},
    993:  {"name":"IMAPS",         "protocol":"TCP","desc":"IMAP over SSL"},
    995:  {"name":"POP3S",         "protocol":"TCP","desc":"POP3 over SSL"},
    1080: {"name":"SOCKS",         "protocol":"TCP","desc":"SOCKS Proxy"},
    1194: {"name":"OpenVPN",       "protocol":"UDP","desc":"OpenVPN"},
    1433: {"name":"MSSQL",         "protocol":"TCP","desc":"Microsoft SQL Server"},
    1521: {"name":"Oracle DB",     "protocol":"TCP","desc":"Oracle Database"},
    2082: {"name":"cPanel HTTP",   "protocol":"TCP","desc":"cPanel web interface"},
    2083: {"name":"cPanel HTTPS",  "protocol":"TCP","desc":"cPanel secure web interface"},
    3306: {"name":"MySQL",         "protocol":"TCP","desc":"MySQL Database"},
    3389: {"name":"RDP",           "protocol":"TCP","desc":"Remote Desktop Protocol"},
    5432: {"name":"PostgreSQL",    "protocol":"TCP","desc":"PostgreSQL Database"},
    5900: {"name":"VNC",           "protocol":"TCP","desc":"Virtual Network Computing"},
    6379: {"name":"Redis",         "protocol":"TCP","desc":"Redis in-memory database"},
    8080: {"name":"HTTP-Alt",      "protocol":"TCP","desc":"HTTP alternatif / proxy"},
    8443: {"name":"HTTPS-Alt",     "protocol":"TCP","desc":"HTTPS alternatif"},
    8888: {"name":"Jupyter",       "protocol":"TCP","desc":"Jupyter Notebook"},
    9200: {"name":"Elasticsearch", "protocol":"TCP","desc":"Elasticsearch REST API"},
    27017:{"name":"MongoDB",       "protocol":"TCP","desc":"MongoDB database"},
}


def run(console: Console, save_history) -> None:
    section_header(console, "🔓 Port Information",
                   "Referensi port standar IANA — bukan port scanner")

    console.print(
        "[dim]Modul ini hanya menampilkan informasi edukatif tentang port standar.\n"
        "Tidak melakukan scanning, probing, atau koneksi ke host manapun.[/dim]\n"
    )

    console.print("  [1] Cari port tertentu\n  [2] Tampilkan semua port terkenal\n")
    mode = Prompt.ask("Mode", choices=["1","2"], default="1")

    if mode == "1":
        raw = Prompt.ask("[bold cyan]Nomor port[/bold cyan]").strip()
        if not raw.isdigit():
            console.print("[red]Masukkan angka port.[/red]"); return
        port = int(raw)
        if port in WELL_KNOWN_PORTS:
            info = WELL_KNOWN_PORTS[port]
            from .utils import result_table
            result_table(console, f"Port {port}", [
                ("Port",     str(port)),
                ("Nama",     info["name"]),
                ("Protocol", info["protocol"]),
                ("Deskripsi", info["desc"]),
                ("Kategori", "Well-Known (0-1023)" if port < 1024 else
                             "Registered (1024-49151)" if port < 49152 else "Dynamic"),
                ("Ref IANA", "https://www.iana.org/assignments/service-names-port-numbers"),
            ])
        else:
            console.print(f"[yellow]Port {port} tidak ada di database well-known port kami.[/yellow]")
            cat = ("Well-Known (0-1023)" if port < 1024 else
                   "Registered (1024-49151)" if port < 49152 else
                   "Dynamic/Private (49152-65535)")
            console.print(f"[dim]Kategori: {cat}[/dim]")
            console.print(f"[dim]Referensi lengkap: https://www.iana.org/assignments/service-names-port-numbers[/dim]")
        save_history({"module":"Port Info","query":str(port)})

    else:
        t = Table(title="Well-Known Ports (IANA)", box=box.ROUNDED,
                  border_style="blue", header_style="bold cyan", show_lines=True)
        t.add_column("Port", style="bold cyan", width=7, justify="right")
        t.add_column("Nama", style="bold white", width=16)
        t.add_column("Proto", style="yellow", width=8)
        t.add_column("Deskripsi", style="dim white")
        for port, info in sorted(WELL_KNOWN_PORTS.items()):
            t.add_row(str(port), info["name"], info["protocol"], info["desc"])
        console.print(t)
        save_history({"module":"Port Info","query":"all"})
        export_prompt(console,
                      [{"port":p, **v} for p,v in sorted(WELL_KNOWN_PORTS.items())],
                      "port_reference")

    console.print(Panel(
        "[dim]Sumber: IANA Service Name and Port Number Registry\n"
        "https://www.iana.org/assignments/service-names-port-numbers[/dim]",
        border_style="dim"))
