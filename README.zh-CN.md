# LXCommitPier · Linux 图形化 Git 客户端

原名 LXGitQuay，自 0.2.0 起使用 LXCommitPier。请更新收藏。

新版首次启动显示英文。选择「简体中文」即可切换，重新打开时会尝试沿用上次的选择。

[English](README.md) · [下载 0.2.0](https://github.com/xytlx/LXCommitPier/releases/tag/v0.2.0) · [验证记录](docs/verification.md)

> [权利与来源](RIGHTS.md) · [下载最新版](https://github.com/xytlx/LXCommitPier/releases/latest)　原项目名为 BranchDesk，0.1.1 版名为 XytlxGitQuay，0.1.2 版为 LXGitQuay，0.2.0 版为 LXCommitPier。保留原有版权署名和历史版本以便追溯。Windows 建议下载 LXCommitPier-Windows-x64.zip，解压后保留随附许可。


用中文管理本地 Git 项目。选择文件，核对改动，写下一句说明，就能把当前版本保存在本机。练习仓库自带旅行计划和行李清单，无需账号。

LXCommitPier 是独立的 MIT 开源项目，与 GitHub 和 GitHub Desktop 无隶属关系。需求线索来自 [GitHub Desktop 的 Linux 需求讨论](https://github.com/desktop/desktop/issues/1525)。本项目使用系统 Git，界面和图标独立制作。

![练习仓库中，旅行计划已暂存，行李清单尚未暂存](docs/staged.png)

## 选择文件

| 使用环境 | 交付文件 | 打开方式 |
| --- | --- | --- |
| Debian 12 / Ubuntu 22.04 或更新版本 | `lxcommitpier_0.2.0_all.deb` | 用软件安装器打开，安装后在应用菜单搜索 LXCommitPier |
| 其他 Linux 图形桌面 | `LXCommitPier-Linux.tar.gz` | 完整解压，允许 `lxcommitpier.sh` 执行，双击并选择运行 |
| Windows x64 试用 | `LXCommitPier-Windows-x64.exe` | 准备好 Git 后双击，无需安装 Python |
| 首次使用 | `QuickStart.html` | 双击打开离线图文指南 |
| 查看或修改源码 | `LXCommitPier-Source.zip` | 解压后阅读本文件和 [测试记录](docs/verification.md) |

Linux 两包为与处理器架构无关的 Python 程序，依赖系统 Git 2.34+、Python 3.10+、Tk 8.6、中文字体，以及 X11 或 XWayland 图形会话。实测架构为 amd64。若软件安装器不可用，在安装包所在文件夹打开终端，执行以下命令。

```sh
sudo apt install ./lxcommitpier_0.2.0_all.deb
```

如果便携版双击只打开文本编辑器，在解压后的 LXCommitPier 文件夹里打开终端，执行 `sh ./lxcommitpier.sh`。Debian 系列可先用 `sudo apt install python3 python3-tk git fonts-noto-cjk` 补齐依赖。缺少桌面通知工具时，启动错误会写到终端。

Windows 试用包未签名，含 Python 与 Tcl/Tk，运行时会临时解压。应用优先寻找 PATH 中的 Git，也识别标准安装位置和当前用户已有的 Codex Git 运行时。缺少 Git 时请先从 [Git 下载页](https://git-scm.com/downloads) 安装 Git 并重新启动程序。请保留同目录中的 `LICENSES-Windows.txt`。建议获取包含完整声明的 Windows ZIP。

## 从练习开始

![从首页进入练习仓库](docs/welcome.png)

1. 点击 **打开练习仓库**。它只在系统临时目录新建一份独立样例，有示例署名和两个本地分支。每次都会新建，程序退出后不会主动删除，系统可能清理。不要存放真实工作。
2. 阅读旅行计划中带减号和加号的行，点击 **暂存文件**。想改选可点 **取消暂存**。在左下写“调整集合时间”，点 **提交到本地**。
3. 在 **提交历史** 查看刚才的记录。回到文件变更，暂存行李清单并提交。工作区干净后点 **分支**，选择 `plan-b` 并切换，或输入名称创建并切换到新分支。

## 日常操作

- **已有项目**　选择本地仓库或它的子目录，核对顶部真实仓库路径。点击仓库名可返回首页。只打开可信项目，Git 可能运行项目配置的钩子、过滤器或凭据助手。
- **新建项目**　在空文件夹中初始化 `main` 分支，用编辑器把文件保存到该目录，回到程序按 F5。首次提交后即可管理分支。新建仓库只有本地版本，添加远端请使用其他 Git 工具配置 `origin`。
- **克隆项目**　填写不含密码、令牌的 HTTPS / SSH 地址或本地仓库绝对路径，选择空目录。克隆和同步会访问目标地址。失败后请核对目录，程序不会擅自清空。
- **查看和暂存**　单击一行查看对应差异。按空格或用按钮切换暂存。一个文件同时出现在两组时，表示暂存后又修改过。再次暂存会用当前内容覆盖旧暂存版本。先备份仍需保留的版本。
- **提交**　每次提交保存整个已暂存列表，包括其他工具已暂存的文件。核对没有密码、私钥和隐私数据后填写单行说明。程序优先读取 Git 署名；可改为仅此次打开期间使用的署名。姓名与邮箱写入历史并可能随推送公开。
- **同步**　工作区干净后选择拉取或推送，在确认框核对远端地址、分支和本地提交。取消不会发起该次同步。仅支持单地址、非镜像远端上的同名分支。优先使用当前分支的跟踪远端，未配置时使用 `origin`。推送会设置跟踪关系，发送该分支可达的提交历史。拉取先下载再只允许快进更新，无法快进时本地工作文件不合并，已取回的对象可能留在 Git 中。领先和落后数字来自本地跟踪记录，可能滞后。
- **出错时**　先按 F5 核对实际状态。认证请在系统 Git 中预先设置凭据助手或 SSH 密钥和主机信任。程序没有密码输入框或密码库。分叉、冲突、未结束的合并或变基需要在其他 Git 工具中处理。超时、网络错误或外部操作后，应先核对双方历史再重试。

| 快捷键 | 操作 |
| --- | --- |
| Ctrl+O | 选择已有项目 |
| F5 | 重新读取当前状态 |
| 空格 | 文件列表中暂存或取消暂存 |
| Ctrl+回车 | 提交已暂存内容 |
| F1 / Esc | 打开帮助 / 关闭对话框 |

## 范围与限制

- 当前分支展示最近 100 条记录。文本预览按 UTF-8 读取，超出约 160 KB 的内容会截断，补丁最多显示 4000 行。二进制文件不提供图像对比。大仓库读取状态可能较慢。
- 首版以普通工作区、整文件暂存为主。没有行级暂存、冲突编辑器、子模块管理、远端配置、历史改写、删除分支或强制推送。分支切换及同步需要干净工作区，包括未跟踪文件。
- 按 F5 刷新，不监听外部编辑。应用会复核分支、暂存区和同步目标，但多个 Git 进程仍可能竞态。操作时请勿同时编辑或在其他工具中修改仓库。Git 子进程使用独立参数数组，使用现有 Git 配置，无法为不可信仓库提供沙箱。
- 应用不做遥测，不记录最近打开的路径或密码。已配置的 Git 组件可能有独立的网络与凭据行为。关闭程序会清空提交说明草稿，文件和暂存内容保留。
- 已在 Windows 宿主、Debian 12 amd64 虚拟机加 Xvfb 下测试。未覆盖实体 Linux 桌面、应用菜单、软件中心、依赖自动安装、真实托管平台认证和屏幕阅读器。建议屏幕至少 1024 × 720。详见 [实测记录](docs/verification.md)。

## 从源码运行和构建

Python 标准库即可运行 Linux 程序与测试。测试会创建临时仓库，覆盖全局和系统 Git 配置来源，并只允许本地文件协议。GUI 用例需要显示环境，无显示时会跳过。

```sh
python3 start.py
python3 -m unittest discover -v
python3 tools/build.py linux dist
```

可选 Windows 构建依赖 PyInstaller，验证过 6.22.3。图标已经生成，重新绘制时可用 Pillow 运行 `tools/icon.py`。在独立构建环境运行以下命令，传入与本机运行库相符的 OpenSSL 许可文本路径。

```text
python tools/notices.py . /path/to/openssl/LICENSE
python tools/windows.py dist
python tools/smoke_windows.py dist/LXCommitPier-Windows-x64.exe
```

在 Linux 或 Windows 可用 `python3 tools/guide.py dist` 生成图文说明。在已提交的 Git 源码仓库里，`python3 tools/build.py source dist` 从 HEAD 生成源码包。成品目录仅应包含平铺的发布文件，用 `python3 tools/build.py sums dist` 生成清单。Linux 在发布目录可用 `sha256sum -c SHA256SUMS.txt` 核对。校验和只验证文件一致性。

卸载安装版可在软件管理器中移除 LXCommitPier，或执行 `sudo apt remove lxcommitpier`。便携版关闭后移除程序文件夹即可。不要删除自己的项目目录。

[MIT 许可](LICENSE) · [第三方声明](THIRD_PARTY.md) · [变更记录](CHANGELOG.md)
