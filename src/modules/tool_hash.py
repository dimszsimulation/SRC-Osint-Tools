"""SRC — T1: Hash Tools (MD5 · SHA1 · SHA256 · SHA512 · File Hash)"""

import hashlib
from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.table import Table
from rich import box
from .utils import section_header, result_table, export_prompt


def hash_text(text: str) -> dict:
    encoded = text.encode("utf-8")
    return {
        "MD5":    hashlib.md5(encoded).hexdigest(),
        "SHA1":   hashlib.sha1(encoded).hexdigest(),
        "SHA256": hashlib.sha256(encoded).hexdigest(),
        "SHA512": hashlib.sha512(encoded).hexdigest(),
    }


def hash_file(path: Path) -> dict | None:
    if not path.exists() or not path.is_file():
        return None
    md5 = hashlib.md5()
    sha1 = hashlib.sha1()
    sha256 = hashlib.sha256()
    sha512 = hashlib.sha512()
    try:
        with open(path, "rb") as f:
            while chunk := f.read(65536):
                for h in [md5, sha1, sha256, sha512]:
                    h.update(chunk)
        return {
            "File":   str(path),
            "Size":   f"{path.stat().st_size:,} bytes",
            "MD5":    md5.hexdigest(),
            "SHA1":   sha1.hexdigest(),
            "SHA256": sha256.hexdigest(),
            "SHA512": sha512.hexdigest(),
        }
    except PermissionError:
        return None


def run(console: Console, save_history) -> None:
    section_header(console, "🔑 Hash Tools", "MD5 · SHA1 · SHA256 · SHA512 · File Hash")

    console.print("  [1] Hash teks\n  [2] Hash file\n")
    mode = Prompt.ask("Mode", choices=["1","2"], default="1")

    if mode == "1":
        text = Prompt.ask("[bold cyan]Teks yang akan di-hash[/bold cyan]")
        if not text: return
        hashes = hash_text(text)
        rows = [("Input", text[:60] + ("..." if len(text)>60 else ""))]
        rows += [(k, v) for k,v in hashes.items()]
        result_table(console, "Hash Result", rows)
        save_history({"module":"Hash Tools","query":f"text:{text[:30]}"})
        export_prompt(console, {"input":text, **hashes}, "hash_text")

    else:
        fp = Prompt.ask("[bold cyan]Path file[/bold cyan] (contoh: /sdcard/file.pdf)").strip()
        path = Path(fp)
        result = hash_file(path)
        if not result:
            console.print(f"[red]File tidak ditemukan atau tidak bisa dibaca: {fp}[/red]")
            return
        result_table(console, f"File Hash — {path.name}",
                     [(k,v) for k,v in result.items()])
        save_history({"module":"Hash Tools","query":f"file:{path.name}"})
        export_prompt(console, result, f"hash_{path.stem}")
