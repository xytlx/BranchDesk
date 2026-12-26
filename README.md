# LXCommitPier

A graphical client for Git on Linux and Windows with a disposable practice repository.

[**Debian package**](https://github.com/xytlx/LXCommitPier/releases/latest/download/lxcommitpier_0.2.0_all.deb) · [Portable Linux archive](https://github.com/xytlx/LXCommitPier/releases/latest/download/LXCommitPier-Linux.tar.gz) · [Windows x64](https://github.com/xytlx/LXCommitPier/releases/latest/download/LXCommitPier-Windows-x64.exe) · [Chinese guide](README.zh-CN.md)

![The LXCommitPier workspace using demonstration data](docs/preview.png)

## Getting started

Use the Debian package, extract the Linux archive, or download the unsigned Windows x64 build. Git must be installed separately. The interface starts in English. Switch to Simplified Chinese in the app. If local preference storage is unavailable, the switch works for the current session.

1. Open **Open practice project**. The itinerary and packing list are temporary. They do not require an account.
2. Select the itinerary. Review the lines that changed and choose **Stage file**. Staging selects the whole file. Read the confirmation carefully if a file already has staged changes.
3. Write a short explanation and choose **Commit locally**. Check **History**. A local commit stays on your computer. Pushing sends the committed history and author information to a remote.
4. Try a trusted repository when you are ready. Press F5 after an external edit. Use one Git client at a time. Back up important files before switching branches.

![Staged changes in the practice project](docs/staged.png)

## Choosing a build

- **Linux** requires Git 2.34+, Python 3.10+, Tk 8.6 and X11 or XWayland. Install a Chinese font for Simplified Chinese. Run `sh ./lxcommitpier.sh` in the extracted folder if the file manager opens a text editor. Debian users can install the package from a local file. Remove the installed package with `sudo apt remove lxcommitpier`.
- **Windows x64** users can [download the ZIP with license notices](https://github.com/xytlx/LXCommitPier/releases/latest/download/LXCommitPier-Windows-x64.zip). Install Git first. Extract everything, check the SHA-256 sum and open the EXE. The Windows package includes its own Python runtime.
- **Offline guide** with illustrations in both languages is available as [QuickStart.html](https://github.com/xytlx/LXCommitPier/releases/latest/download/QuickStart.html).

Only open trusted repositories. Git can run hooks and filters. Use a configured credential helper or SSH. Do not enter secrets in an address, stage private files or push before checking the destination. Synchronization requires a clean worktree. Pulls are fast-forward only. Resolve conflicts in another tool. English and Simplified Chinese use one small preference file in the user's local configuration folder. Switching languages leaves your work and messages in their original language.

## Project history

This utility was previously called LXGitQuay. Existing release tags and history are retained. Update any bookmarks.

## Verification and support

The latest release provides the downloadable files and SHA256SUMS.txt. Keep the old version and export important data before upgrading. Check the new copy before retiring the previous one. For bug reports, include a small synthetic example and the app version. Never post private files or credentials.

[Build and test](docs/verification.md) · [Release notes](CHANGELOG.md) · [Rights and credits](RIGHTS.md) · [MIT license](LICENSE)
