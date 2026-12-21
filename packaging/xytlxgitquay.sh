#!/bin/sh
set -eu
warn() {
    printf '%s\n' "$1" >&2
    if command -v zenity >/dev/null 2>&1; then
        zenity --error --title=XytlxGitQuay --text="$1" || :
    elif command -v kdialog >/dev/null 2>&1; then
        kdialog --error "$1" || :
    elif command -v xmessage >/dev/null 2>&1; then
        xmessage -center "$1" || :
    fi
    exit 1
}
base=$(CDPATH= cd -P -- "${0%/*}" && pwd)
if [ "$base" = /usr/bin ]; then base=/usr/share/xytlxgitquay; fi
[ -r "$base/start.py" ] || warn '找不到 XytlxGitQuay 文件，请完整解压或重新安装。'
cd "$base"
command -v git >/dev/null 2>&1 || warn '缺少 Git，请先安装 git 2.34 或更高版本。'
python3 -EsB -c 'import sys, tkinter; sys.exit(sys.version_info < (3, 10) or tkinter.TkVersion < 8.6)' 2>/dev/null ||
    warn '需要 Python 3.10 或更高版本和 Tk 8.6。Debian / Ubuntu 请安装 python3 和 python3-tk。'
exec python3 -EsB "$base/start.py" "$@"
