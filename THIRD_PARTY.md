# Distribution notes

LXCommitPier is independent of Git and GitHub. The original code and geometric icon are under the MIT license. Historical attribution is retained in LICENSE.

- All builds invoke the user's Git installation through a separate process. Git is not bundled. See the [Git license](https://github.com/git/git/blob/master/COPYING).
- The Linux package uses the system Python, Tcl/Tk, Git and fonts. It contains no copies of those components.
- The Windows x64 build includes CPython 3.12, Tcl/Tk 8.6, supporting libraries and the unmodified PyInstaller bootloader under its executable exception. See LICENSES-Windows.txt for the runtime notices and terms. Keep those notices and LICENSE with any copies.
- Pillow is used only for building original icons and collecting screenshots. No fonts, Git repositories, third-party logos or services are distributed.
