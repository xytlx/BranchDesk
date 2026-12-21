"""Optional Windows x64 build. Run with PyInstaller and Tk available."""
from pathlib import Path
import os
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]).resolve()
build = root/".qa"/"pyi-work"
build.mkdir(parents=True, exist_ok=True)
os.environ["PYINSTALLER_CONFIG_DIR"] = str(root/".qa"/"pyi-cache")
subprocess.run([sys.executable, "-m", "PyInstaller", "--clean", "--noconfirm",
                "--onefile", "--windowed", "--name", "BranchDesk-Windows-x64",
                "--icon", str(root/"packaging/branchdesk.ico"), "--add-data", str(root/"branchdesk/icon.png")+":branchdesk",
                "--add-data", str(root/"LICENSE")+":.", "--add-data", str(root/"THIRD_PARTY.md")+":.",
                "--distpath", str(out), "--workpath", str(build), "--specpath", str(root/".qa"),
                "--paths", str(root), "--noupx", str(root/"start.py")], cwd=root, check=True)
