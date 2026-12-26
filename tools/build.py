"""Build portable Linux, Debian binary package, source archive or local checksums."""
import argparse
import gzip
import hashlib
from io import BytesIO
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lxcommitpier import VERSION


def read(file):
    return (ROOT / file).read_bytes()


def tar(files):
    output = BytesIO()
    with tarfile.open(fileobj=output, mode="w", format=tarfile.GNU_FORMAT) as bundle:
        parents = {p for file in files for p in PurePosixPath(file).parents if p.parts}
        for path in sorted(parents, key=lambda p: (len(p.parts), str(p))):
            entry = tarfile.TarInfo(str(path)+"/")
            entry.type = tarfile.DIRTYPE
            entry.mode = 0o755
            entry.uname = entry.gname = "root"
            bundle.addfile(entry)
        for file, data in sorted(files.items()):
            entry = tarfile.TarInfo(file)
            entry.size = len(data)
            entry.mode = 0o755 if file.endswith(".sh") or file == "usr/bin/lxcommitpier" else 0o644
            entry.uid = entry.gid = 0
            entry.uname = entry.gname = "root"
            bundle.addfile(entry, BytesIO(data))
    return gzip.compress(output.getvalue(), mtime=0)


def ar(name, data):
    header = f"{name:<16}{0:<12}{0:<6}{0:<6}{'100644':<8}{len(data):<10}" + chr(96) + "\n"
    assert len(header) == 60
    return header.encode("ascii") + data + b"\n" * (len(data) % 2)


def linux(out):
    core = {p: read(p) for p in ("start.py", "lxcommitpier/__init__.py", "lxcommitpier/git.py",
                                "lxcommitpier/ui.py", "lxcommitpier/widgets.py", "lxcommitpier/language.py", "lxcommitpier/icon.png")}
    shell = read("packaging/lxcommitpier.sh")
    guide = read("packaging/QuickStart.txt")
    portable = dict(core, **{"lxcommitpier.sh": shell, "QuickStart.txt": guide, "THIRD_PARTY.md": read("THIRD_PARTY.md"), "LICENSE": read("LICENSE")})
    (out/"LXCommitPier-Linux.tar.gz").write_bytes(tar({"LXCommitPier/"+f: d for f,d in portable.items()}))
    files = {"usr/share/lxcommitpier/"+f: d for f, d in core.items()}
    files.update({
        "usr/bin/lxcommitpier": shell,
        "usr/share/applications/lxcommitpier.desktop": read("packaging/lxcommitpier.desktop"),
        "usr/share/icons/hicolor/128x128/apps/lxcommitpier.png": core["lxcommitpier/icon.png"],
        "usr/share/doc/lxcommitpier/THIRD_PARTY.md": read("THIRD_PARTY.md"),
        "usr/share/doc/lxcommitpier/copyright": read("LICENSE"),
        "usr/share/doc/lxcommitpier/README": guide,
    })
    kib = sum((len(data)+1023)//1024 for data in files.values())
    control = f"""Package: lxcommitpier
Version: {VERSION}
Section: vcs
Priority: optional
Architecture: all
Maintainer: LXCommitPier contributors <144805399+xytlx@users.noreply.github.com>
Installed-Size: {kib}
Depends: git (>= 2.34), python3 (>= 3.10), python3-tk
Recommends: fonts-noto-cjk
Description: Independent graphical Git client in English and Simplified Chinese
 Review changes, stage files, commit and manage branches with system Git.
"""
    package = b"!<arch>\n"+ar("debian-binary", b"2.0\n")
    package += ar("control.tar.gz", tar({"control": control.encode()}))
    package += ar("data.tar.gz", tar(files))
    (out/f"lxcommitpier_{VERSION}_all.deb").write_bytes(package)


def source(out):
    # Only tracked files, exactly as recorded in the local commit.
    raw = subprocess.check_output(["git", "archive", "--format=zip", "--prefix=LXCommitPier/", "HEAD"], cwd=ROOT)
    target = out/"LXCommitPier-Source.zip"
    target.write_bytes(raw)
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        assert all(".qa" not in Path(n).parts and not n.startswith("/") and ".." not in Path(n).parts
                   for n in archive.namelist())


def sums(out):
    target = out/"SHA256SUMS.txt"
    listed = sorted(p for p in out.iterdir() if p != target)
    assert listed and all(p.is_file() and not p.is_symlink() for p in listed)
    target.write_text("".join(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n"
                              for p in listed), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("linux", "source", "sums"))
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    {"linux": linux, "source": source, "sums": sums}[args.mode](args.folder)
