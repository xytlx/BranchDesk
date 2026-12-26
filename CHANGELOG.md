# Release history

## 0.2.0 · 2026-12-26

- A new desktop layout for LXCommitPier with clear actions, keyboard focus and support for both English and Simplified Chinese.
- English on first launch, with a local preference where available.
- Updated packaging, verification instructions and demonstration screenshots.

- The project is now called LXCommitPier. Links and package names have changed. Older releases remain available.

## Earlier releases

### v0.1.2 · 2026-12-22

项目名由 XytlxGitQuay 调整为 LXGitQuay，保留历史许可与原始版权声明。

# v0.1.1 · 2026-12-21

原项目名为 BranchDesk，0.1.1 起改用 XytlxGitQuay。保留原有版权署名和历史版本以便追溯。Windows 建议下载 XytlxGitQuay-Windows-x64.zip，解压后保留随附许可。补充[权利与来源说明](RIGHTS.md)，复核发布附件中的许可声明。

# 变更记录

## 0.1.0

首个本地交付版本，采用 MIT 许可。

- 新增中文 Git 桌面工作台、临时练习仓库和离线图文说明。
- 支持本地打开、空目录新建、克隆、工作文件和暂存差异、整文件暂存与取消、本地提交、历史查看和分支操作。
- 拉取只允许快进。推送与拉取需要确认。冲突和进行中的 Git 操作会阻止写入。
- 提供 Debian 安装包、Linux 便携包、Windows x64 同源试用版和独立源码包。
- 验收期间修复了跨窗口 Tk 对象清理和 Debian 包缺少父目录条目的问题。详见 [测试记录](docs/TESTING.md)。
