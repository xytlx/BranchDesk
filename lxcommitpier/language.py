"""The language file contains only 'en' or 'zh-CN'. No repository data is stored."""
import os
from pathlib import Path
import tempfile

_active = "en"


def active():
    return _active


def tr(english, chinese):
    return chinese if _active == "zh-CN" else english


def preference():
    key = "LOCALAPPDATA" if os.name == "nt" else "XDG_CONFIG_HOME"
    root = os.environ.get(key, "")
    folder = Path(root) if root and Path(root).is_absolute() else Path.home()/".config"
    return folder/"LXCommitPier"/"language.txt"


def load():
    global _active
    _active = "en"
    try:
        path = preference()
        if path.is_file() and not path.is_symlink() and path.stat().st_size <= 16:
            if path.read_text(encoding="utf8").strip() == "zh-CN":
                _active = "zh-CN"
    except (OSError, RuntimeError, UnicodeError):
        pass


def use(code, save=True):
    global _active
    if code not in ("en", "zh-CN"):
        raise ValueError("Unsupported language")
    _active = code
    if not save:
        return True
    tmp = None
    try:
        path = preference()
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.parent.is_symlink() or path.is_symlink():
            return False
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            f.write(code)
        tmp.replace(path)
        return True
    except (OSError, RuntimeError):
        return False
    finally:
        if tmp is not None:
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
