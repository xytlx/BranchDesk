#!/bin/sh
set -eu
warn() {
    printf '%s\n' "$1" >&2
    if command -v zenity >/dev/null 2>&1; then
        zenity --error --title=LXCommitPier --text="$1" || :
    elif command -v kdialog >/dev/null 2>&1; then
        kdialog --error "$1" || :
    elif command -v xmessage >/dev/null 2>&1; then
        xmessage -center "$1" || :
    fi
    exit 1
}
base=$(CDPATH= cd -P -- "${0%/*}" && pwd)
if [ "$base" = /usr/bin ]; then base=/usr/share/lxcommitpier; fi
[ -r "$base/start.py" ] || warn 'LXCommitPier files are missing. Extract all files or reinstall.'
cd "$base"
command -v git >/dev/null 2>&1 || warn 'Please install Git 2.34 or newer.'
python3 -EsB -c 'import sys, tkinter; sys.exit(sys.version_info < (3, 10) or tkinter.TkVersion < 8.6)' 2>/dev/null ||
    warn 'Requires Python 3.10+ and Tk 8.6. Install python3 and python3-tk on Debian or Ubuntu.'
exec python3 -EsB "$base/start.py" "$@"
