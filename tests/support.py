"""Real Git fixtures, no inheritance of global, system or transport settings."""
import os
from pathlib import Path
import subprocess
import tempfile
from unittest import TestCase
from unittest.mock import patch


class Sandbox(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="bd-tests-")
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.base / "工作 记录"
        self.root.mkdir()
        clean = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GCM_", "SSH_"))}
        clean.update(HOME=str(self.base), LOCALAPPDATA=str(self.base), XDG_CONFIG_HOME=str(self.base), GIT_CONFIG_NOSYSTEM="1",
                     GIT_CONFIG_GLOBAL=str(self.base/"empty"), GIT_ALLOW_PROTOCOL="file",
                     GIT_CEILING_DIRECTORIES=os.pathsep.join([str(self.base), str(self.base.parent)]),
                     GIT_TERMINAL_PROMPT="0", TMPDIR=str(self.base), TMP=str(self.base), TEMP=str(self.base))
        env = patch.dict(os.environ, clean, clear=True)
        env.start()
        self.addCleanup(env.stop)
        redir = patch.object(tempfile, "tempdir", str(self.base))
        redir.start()
        self.addCleanup(redir.stop)

    def git(self, *args, cwd=None, check=True):
        p = subprocess.run(["git", "-c", "user.name=Tester", "-c", "user.email=test@example.invalid",
                            *map(str, args)], cwd=cwd or self.root, capture_output=True,
                           stdin=subprocess.DEVNULL, check=check, timeout=30)
        return p.stdout.decode("utf-8").strip()

    def write(self, name, data):
        (self.root / name).write_bytes(data.encode())

    def seed(self):
        self.git("init", "-b", "main")
        self.write("plan.txt", "first\n")
        self.git("add", ".")
        self.git("commit", "-m", "最初版本")
