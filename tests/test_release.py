"""Inspect deliverables using a reader independent of the packager."""
from configparser import ConfigParser
from io import BytesIO
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
import importlib.util
import os
import subprocess
import sys
import tarfile
import unittest


def archive(raw):
    files = {}
    seen, directories = set(), set()
    with tarfile.open(fileobj=BytesIO(raw), mode="r:gz") as bundle:
        for member in bundle:
            path = PurePosixPath(member.name)
            assert not path.is_absolute() and ".." not in path.parts
            assert str(path).lower() not in seen
            seen.add(str(path).lower())
            for ancestor in path.parents:
                assert str(ancestor) == "." or ancestor in directories, f"{path} precedes {ancestor}"
            if member.isdir():
                assert member.mode == 0o755
                directories.add(path)
                continue
            assert member.isfile()
            files[str(path)] = (member.mode, bundle.extractfile(member).read())
    return files


def deb(path):
    with path.open("rb") as handle:
        assert handle.read(8) == b"!<arch>\n"
        members = {}
        while head := handle.read(60):
            assert head[-2:] == b"\x60\n"
            name = head[:16].decode().strip().rstrip("/")
            size = int(head[48:58])
            members[name] = handle.read(size)
            handle.read(size % 2)
    assert list(members) == ["debian-binary", "control.tar.gz", "data.tar.gz"]
    assert members["debian-binary"] == b"2.0\n"
    return archive(members["control.tar.gz"]), archive(members["data.tar.gz"])


def check_packages(folder):
    control, installed = deb(folder/"lxcommitpier_0.2.0_all.deb")
    for key in [b"Architecture: all", b"python3-tk", b"git (>= 2.34)", b"Version: 0.2.0"]:
        assert key in control["control"][1]
    config = ConfigParser(interpolation=None)
    config.read_string(installed["usr/share/applications/lxcommitpier.desktop"][1].decode())
    app = config["Desktop Entry"]
    assert installed[app["Exec"].lstrip("/")][0] == 0o755
    assert installed["usr/share/icons/hicolor/128x128/apps/"+app["Icon"]+".png"][1].startswith(b"\x89PNG")
    portable = archive((folder/"LXCommitPier-Linux.tar.gz").read_bytes())
    assert portable["LXCommitPier/lxcommitpier.sh"][0] == 0o755
    for file in ("start.py", "lxcommitpier/__init__.py", "lxcommitpier/ui.py", "lxcommitpier/git.py",
                 "lxcommitpier/widgets.py", "lxcommitpier/language.py", "lxcommitpier/icon.png"):
        assert portable["LXCommitPier/"+file] == installed["usr/share/lxcommitpier/"+file]
    for mode, script in (installed["usr/bin/lxcommitpier"], portable["LXCommitPier/lxcommitpier.sh"]):
        assert script.startswith(b"#!/bin/sh\n") and b"\r" not in script
        assert mode == 0o755


class ReleaseTests(unittest.TestCase):
    def test_linux_distribution(self):
        tool = Path(__file__).resolve().parents[1]/"tools/build.py"
        self.assertTrue(tool.is_file(), "缺少 Linux 构建工具")
        with TemporaryDirectory() as temp:
            subprocess.run([sys.executable, str(tool), "linux", temp], check=True)
            check_packages(Path(temp))
