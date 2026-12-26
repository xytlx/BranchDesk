# LXCommitPier 0.2.0 checks

Use a separate working directory and Git 2.34 or later. A graphical display, Python 3.10+ and Tk 8.6 are needed. The tests use temporary repositories, test identities and local file remotes. Run the following from the source root.

```text
python -m unittest -v tests.test_gui tests.test_git tests.test_release
python tools/build.py linux dist
python tools/guide.py dist
```

A full graphical run has 24 checks. A skipped GUI test is not a successful desktop check. Coverage includes language changes on the home screen and in an active worktree, staged blobs and text preserved when switching languages, commit history, conflicts, changing branches, paths with spaces and fast-forward synchronization. Network authentication and system package stores are outside this test.

The native tests were run on Windows x64 with Python 3.12 and Tk 8.6. For Linux, a minimal Debian 12 amd64 guest with Git 2.39.5, Python 3.11.2 and Xvfb ran 23 Git and Tk tests against the installed module. Both the Debian package and portable launcher showed an application window. The installed executable and desktop entry disappeared on removal. This does not certify a physical Linux desktop, other distributions or architectures.

## Windows build

Use an isolated Windows x64 environment with CPython, Tcl/Tk and PyInstaller 6.22.3. Supply the OpenSSL license file matching your Python library, check all runtime notices, then build. Use an empty output directory. Never publish a build with mismatched notices.

```text
python tools/notices.py . /path/to/openssl/LICENSE.txt
python tools/windows.py dist
python tools/smoke_windows.py dist/LXCommitPier-Windows-x64.exe
```

The smoke test launches a fresh copy, checks the welcome and practice windows and inspects a sample commit. The Windows executable is unsigned. To recreate the icons, run `python tools/icon.py` with Pillow installed. The original [historical test record](TESTING.md) refers to an earlier version.
