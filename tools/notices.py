"""Collect the original license notices for the Windows build."""
from importlib.metadata import distribution
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
runtime = Path(sys.base_prefix)
installer = distribution("pyinstaller")
copying = next(f.locate() for f in installer.files if f.name == "COPYING.txt")
sections = [
    ("LXCommitPier", root/"LICENSE"),
    ("Dependencies", root/"THIRD_PARTY.md"),
    ("Python Software Foundation / CPython", runtime/"LICENSE.txt"),
    ("Tcl/Tk", runtime/"tcl/tk8.6/license.terms"),
    ("PyInstaller runtime and bootloader", copying),
    ("OpenSSL libcrypto / Copyright The OpenSSL Project Authors", Path(sys.argv[2])),
]
output = Path(sys.argv[1])/"LICENSES-Windows.txt"
with output.open("w", encoding="utf-8-sig", newline="\n") as out:
    for name, path in sections:
        out.write(name+"\n"+"="*60+"\n\n"+path.read_text(encoding="utf-8")+"\n\n")
    out.write("Windows runtime components (Visual C++ runtime, Universal CRT) © Microsoft Corporation.\n")
