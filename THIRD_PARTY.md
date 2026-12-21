# 第三方组件

XytlxGitQuay 代码和图标按 MIT 许可发布。项目独立开发，与 GitHub、GitHub Desktop 和 Git 项目无隶属或背书关系。

- 所有版本通过子进程调用用户系统中的 Git（GPL-2.0）。程序不捆绑 Git，不复制官方客户端代码、图形或商标。详见 [Git 许可](https://github.com/git/git/blob/master/COPYING)。
- Linux 运行依赖系统 Python、Tcl/Tk 与系统字体。它们由发行版提供，分别遵循原许可。无需额外的 Python 包。
- Windows 试用版随附 CPython 3.12、Tcl/Tk 8.6 运行库及必要的动态库。使用 PyInstaller 的未修改引导程序及其引导程序例外条款。随包提供的 `LICENSES-Windows.txt` 收录运行库许可和相关声明，请连同试用版保留。
- Pillow 只用于开发阶段从几何图形绘制原创图标、生成窗口截图，没有作为应用依赖。应用不联网下载字体、遥测或加载网页。
