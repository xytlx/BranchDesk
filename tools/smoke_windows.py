"""Start an isolated copy of our own executable and verify its demo without typing."""
import ctypes as ct
from ctypes import wintypes as wt
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

user = ct.WinDLL("user32")
kernel = ct.WinDLL("kernel32")
kernel.OpenProcess.restype = wt.HANDLE
kernel.CloseHandle.argtypes = (wt.HANDLE,)
kernel.QueryFullProcessImageNameW.argtypes = (wt.HANDLE, wt.DWORD, wt.LPWSTR, ct.POINTER(wt.DWORD))
callback = ct.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)


def app_window(executable):
    found = []

    @callback
    def check(hwnd, _):
        if not user.IsWindowVisible(hwnd):
            return True
        kind = ct.create_unicode_buffer(100)
        user.GetClassNameW(hwnd, kind, 100)
        if kind.value != "TkTopLevel":
            return True
        pid = wt.DWORD()
        user.GetWindowThreadProcessId(hwnd, ct.byref(pid))
        handle = kernel.OpenProcess(0x1000, False, pid.value)
        if not handle:
            return True
        path = ct.create_unicode_buffer(4096)
        length = wt.DWORD(len(path))
        ok = kernel.QueryFullProcessImageNameW(handle, 0, path, ct.byref(length))
        kernel.CloseHandle(handle)
        if ok and Path(path.value) == executable:
            caption = ct.create_unicode_buffer(256)
            user.GetWindowTextW(hwnd, caption, 256)
            found.append((hwnd, caption.value))
        return True

    user.EnumWindows(check, 0)
    return found


def run(source):
    with tempfile.TemporaryDirectory(prefix="BD-smoke-") as temp:
        folder = Path(temp).resolve()
        exe = folder/source.name
        shutil.copyfile(source, exe)
        env = {k:v for k,v in os.environ.items() if not k.startswith(("GIT_", "PYTHON", "SSH_"))}
        env.update(LOCALAPPDATA=temp, TMP=temp, TEMP=temp, TMPDIR=temp, GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="file",
                   GIT_CONFIG_GLOBAL=str(folder/"empty"), GIT_CEILING_DIRECTORIES=str(folder))
        if (Path.home()/".cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe").exists():
            env["PATH"] = os.pathsep.join([os.environ["SystemRoot"], os.environ["SystemRoot"]+"\\System32"])
        for args, target in [([], "Git workspace"), (["--demo"], "Practice")]:
            process = subprocess.Popen([exe, *args], cwd=folder, env=env)
            try:
                deadline = time.monotonic()+120
                while process.poll() is None and time.monotonic() < deadline:
                    if any(target in title for _, title in app_window(exe)):
                        print("Window OK", target, flush=True)
                        break
                    time.sleep(.25)
                else:
                    raise RuntimeError("No matching window for "+target)
                if args:
                    demo, = [p for p in folder.glob("LXCommitPier-*") if p.is_dir()]
                    for git, expected in [(("log", "-1", "--format=%s"), "Plan a weekend trip"),
                                          (("branch", "--list"), "plan-b"), (("status", "--short"), "??")]:
                        raw = subprocess.check_output(["git", *git], cwd=demo, env=os.environ.copy())
                        assert expected in raw.decode("utf-8")
                    print("Demo repository OK", flush=True)
            finally:
                for _ in range(60):
                    if process.poll() is not None:
                        break
                    for hwnd, _ in app_window(exe):
                        user.PostMessageW(hwnd, 0x0010, 0, 0)
                    time.sleep(.5)
                assert process.wait(timeout=5) == 0
            print("Closed normally")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
