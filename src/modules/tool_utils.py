"""SRC — T6: Utilities (Base64 · URL Encode/Decode · QR Generator/Reader)"""

import base64
import urllib.parse
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from rich.table import Table
from rich import box
from .utils import section_header


MENU = [
    ("1", "Base64 Encode"),
    ("2", "Base64 Decode"),
    ("3", "URL Encode"),
    ("4", "URL Decode"),
    ("5", "QR Code Generator"),
    ("6", "Hex Encode"),
    ("7", "Hex Decode"),
    ("8", "ROT13"),
    ("9", "Binary Encode"),
]


def _qr_terminal(data: str) -> str:
    """Generate QR code in terminal using qrcode library if available."""
    try:
        import qrcode
        import io
        qr = qrcode.QRCode(border=1)
        qr.add_data(data)
        qr.make(fit=True)
        buf = io.StringIO()
        qr.print_ascii(out=buf, invert=True)
        return buf.getvalue()
    except ImportError:
        # Fallback: show URL untuk generate QR online
        encoded = urllib.parse.quote_plus(data)
        return (
            f"[dim]Library 'qrcode' tidak terinstall.\n"
            f"Install: pip install qrcode\n\n"
            f"Atau generate online (data tidak sensitif saja):\n[/dim]"
            f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={encoded}"
        )


def run(console: Console, save_history) -> None:
    section_header(console, "⚙  Utilities",
                   "Base64 · URL · Hex · ROT13 · Binary · QR")

    t = Table(box=box.SIMPLE, show_header=False, padding=(0,1))
    t.add_column("K", style="bold cyan", width=3)
    t.add_column("N", style="white")
    for k, n in MENU: t.add_row(k, n)
    console.print(t)

    choice = Prompt.ask("Pilih", choices=[m[0] for m in MENU], default="1")

    if choice == "1":  # Base64 Encode
        text = Prompt.ask("[bold cyan]Teks[/bold cyan]")
        result = base64.b64encode(text.encode("utf-8")).decode()
        console.print(Panel(result, title="Base64 Encoded", border_style="green"))
        save_history({"module":"Utilities","query":"base64-encode"})

    elif choice == "2":  # Base64 Decode
        text = Prompt.ask("[bold cyan]Base64 string[/bold cyan]").strip()
        try:
            # Pad jika perlu
            padding = 4 - len(text) % 4
            if padding != 4: text += "=" * padding
            result = base64.b64decode(text).decode("utf-8","replace")
            console.print(Panel(result, title="Base64 Decoded", border_style="green"))
        except Exception as e:
            console.print(f"[red]Gagal decode: {e}[/red]")
        save_history({"module":"Utilities","query":"base64-decode"})

    elif choice == "3":  # URL Encode
        text = Prompt.ask("[bold cyan]Teks[/bold cyan]")
        result = urllib.parse.quote_plus(text)
        console.print(Panel(result, title="URL Encoded", border_style="green"))
        save_history({"module":"Utilities","query":"url-encode"})

    elif choice == "4":  # URL Decode
        text = Prompt.ask("[bold cyan]URL-encoded string[/bold cyan]")
        result = urllib.parse.unquote_plus(text)
        console.print(Panel(result, title="URL Decoded", border_style="green"))
        save_history({"module":"Utilities","query":"url-decode"})

    elif choice == "5":  # QR Generator
        data = Prompt.ask("[bold cyan]Data untuk QR[/bold cyan]")
        if not data: return
        console.print("\n[cyan]Generating QR Code...[/cyan]")
        qr_output = _qr_terminal(data)
        console.print(Panel(qr_output, title=f"QR Code — {data[:30]}", border_style="green"))
        save_history({"module":"Utilities","query":"qr-generate"})

    elif choice == "6":  # Hex Encode
        text = Prompt.ask("[bold cyan]Teks[/bold cyan]")
        result = text.encode("utf-8").hex()
        console.print(Panel(result, title="Hex Encoded", border_style="green"))
        save_history({"module":"Utilities","query":"hex-encode"})

    elif choice == "7":  # Hex Decode
        text = Prompt.ask("[bold cyan]Hex string[/bold cyan]").strip().replace(" ","").replace("0x","")
        try:
            result = bytes.fromhex(text).decode("utf-8","replace")
            console.print(Panel(result, title="Hex Decoded", border_style="green"))
        except Exception as e:
            console.print(f"[red]Gagal decode: {e}[/red]")
        save_history({"module":"Utilities","query":"hex-decode"})

    elif choice == "8":  # ROT13
        text = Prompt.ask("[bold cyan]Teks[/bold cyan]")
        result = text.translate(str.maketrans(
            "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
            "NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm"
        ))
        console.print(Panel(result, title="ROT13", border_style="green"))
        save_history({"module":"Utilities","query":"rot13"})

    elif choice == "9":  # Binary Encode
        text = Prompt.ask("[bold cyan]Teks[/bold cyan]")
        result = " ".join(format(ord(c), "08b") for c in text)
        console.print(Panel(result[:500], title="Binary", border_style="green"))
        save_history({"module":"Utilities","query":"binary-encode"})
