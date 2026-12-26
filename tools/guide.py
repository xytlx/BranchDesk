"""Build a local illustrated guide. All images and text come from this distribution."""
from base64 import b64encode
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
destination = Path(sys.argv[1])
destination.mkdir(exist_ok=True, parents=True)
body = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';img-src data:;style-src 'unsafe-inline';script-src 'unsafe-inline'">
<title>LXCommitPier · Quick start</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#162640;background:#f1f5fa;font:17px/1.65 "Segoe UI","Microsoft YaHei UI",sans-serif}
header{background:#11233e;color:white}.bar,main{width:min(1080px,92vw);margin:auto}
.bar{display:flex;align-items:center;gap:12px;padding:20px 0}.bar img{width:42px}.bar strong{font-size:1.3rem;margin-right:auto}
button{font:inherit;font-size:15px;border:1px solid #627596;border-radius:7px;background:transparent;padding:6px 16px;color:inherit;cursor:pointer}
button[aria-pressed=true]{background:#9aebd7;color:#0a2d45;font-weight:600;border-color:transparent}button:focus-visible{outline:3px solid #ffa35f;outline-offset:3px}
main{padding:40px 0 60px}h1,h2{line-height:1.25;letter-spacing:-.025em;text-wrap:balance}h1{font-size:2.55rem;max-width:22em;margin:0 0 22px}
h2{margin:33px 0 14px;font-size:1.44rem}article{background:#fff;border-top:4px solid #2862ad;padding:22px;border-radius:4px}
ul{padding-left:1.4em}li{margin-block:10px}p,li,article{max-width:88ch;overflow-wrap:anywhere}p{margin:10px 0 18px}
figure{margin:20px 0}figure img{width:100%;height:auto;border:1px solid #b7c7dd;display:block;border-radius:10px;box-shadow:0 8px 28px #2b537817}
figcaption{font-size:15px;color:#43566e;margin:14px 0}small{color:#215899;font-size:.9rem;letter-spacing:.06em;font-weight:700}code{font-size:.94em;color:#124984}
html[lang="en"] [lang="zh-CN"],html[lang="zh-CN"] [lang="en"]{display:none}
</style></head>
<body>
<header><div class="bar"><img src="@@icon" alt=""><strong>LXCommitPier</strong><button data-lang="en" aria-pressed="true">English</button><button data-lang="zh-CN" aria-pressed="false">简体中文</button></div></header>
<main>
<section lang="en"><small>0.2.0 &nbsp; / &nbsp; QUICK START</small>
<h1>Save your first version with a practice project.</h1>
<article>Install Git 2.34 or newer first. No account is needed for practice. Use the sample files to learn, as temporary files may be removed by your system.</article>
<h2>1. Open LXCommitPier</h2>
<ul><li><strong>Debian.</strong> Use your package installer to open <code>lxcommitpier_0.2.0_all.deb</code>. Find LXCommitPier in the application menu.</li>
<li><strong>Portable Linux.</strong> Install Python 3.10+ and Tk 8.6. Extract the entire archive, then run <code>sh ./lxcommitpier.sh</code> from the folder. Both Linux builds use X11 or XWayland.</li>
<li><strong>Windows x64.</strong> Check the download against SHA256SUMS.txt, extract the Windows ZIP with its notices and open <code>LXCommitPier-Windows-x64.exe</code>. This program is unsigned.</li></ul>
<figure><img src="@@welcome" alt="The start screen with Open practice project on the left"><figcaption>Choose Open practice project. A new temporary folder holds an itinerary and packing list.</figcaption></figure>
<h2>2. Check what changed</h2><p>Select Itinerary.md. Green lines are additions and red lines are removals. Choose Stage file. This selects the whole current file for your next snapshot. Unstage to keep the edits for later.</p>
<figure><img src="@@staged" alt="The staged itinerary with a message ready to commit"><figcaption>The itinerary is staged. The packing list will stay out of this commit.</figcaption></figure>
<h2>3. Commit and inspect</h2><p>Type a short message, choose Commit locally, then check History. A commit saves a local version. Use F5 after editing files in another program.</p>
<h2>Working with real files</h2><p>Make a backup and open only trusted repositories. Git can execute configured scripts. Review staged files and author details. Push sends committed history to a remote. Check the destination and never put credentials in an address. Resolve conflicts elsewhere. Only fast-forward pulls are supported.</p></section>
<section lang="zh-CN"><small>0.2.0 &nbsp; / &nbsp; 快速上手</small>
<h1>用练习仓库保存第一个版本</h1>
<article>先安装 Git 2.34 或更新版本。练习无需账号，临时目录可能被清理，请勿在里面放重要文件。</article>
<h2>1. 打开程序</h2><ul><li><strong>Debian</strong>　用软件安装器打开 <code>lxcommitpier_0.2.0_all.deb</code>，再到应用菜单搜索 LXCommitPier。</li>
<li><strong>Linux 便携版</strong>　准备 Python 3.10+ 和 Tk 8.6，完整解压后在该文件夹运行 <code>sh ./lxcommitpier.sh</code>。两种 Linux 包都需要 X11 或 XWayland，中文显示需要中文字体。</li>
<li><strong>Windows x64</strong>　对照 SHA256SUMS.txt 核对文件后，完整解压 ZIP，保留许可文件，双击 <code>LXCommitPier-Windows-x64.exe</code>。此版本未签名。</li></ul>
<figure><img src="@@welcome" alt="初次启动的英文页面，右上方有简体中文开关"><figcaption>首次打开为英文。点击右上方「简体中文」，再点左侧「打开练习仓库」。</figcaption></figure>
<h2>2. 看清改动</h2><p>点旅行计划，绿色是新增，红色是删除。点「暂存文件」选中当前文件的全部改动，取消暂存后，修改仍保存在工作文件里。</p>
<figure><img src="@@staged" alt="英文模式下已暂存的旅行计划示例"><figcaption>英文示例中只暂存了旅行计划，行李清单不会被一起提交。</figcaption></figure>
<h2>3. 提交并检查</h2><p>写一句提交说明，点「提交到本地」。进入「提交历史」检查刚保存的版本。在其他软件修改文件后，按 F5 刷新。</p>
<h2>使用真实项目时</h2><p>先备份。Git 可能运行仓库设置的脚本，只打开可信项目。核对暂存的文件、署名和同步地址。推送会向远端发送已提交的历史，请勿把密码或令牌写入地址。拉取只支持快进，有冲突请到其他工具解决。</p></section>
</main>
<script>
const buttons = document.querySelectorAll('button[data-lang]');
for (const b of buttons) b.addEventListener('click', () => {
  document.documentElement.lang = b.dataset.lang;
  document.title = 'LXCommitPier · ' + (b.dataset.lang === 'en' ? 'Quick start' : '快速上手');
  for (const item of buttons) item.setAttribute('aria-pressed',String(item === b));
});
</script></body></html>
"""
for key, name in [('icon','lxcommitpier/icon.png'), ('welcome','docs/welcome.png'), ('staged','docs/staged.png')]:
    body = body.replace('@@'+key, 'data:image/png;base64,'+b64encode((root/name).read_bytes()).decode())
(destination/"QuickStart.html").write_text(body, encoding="utf8", newline="\n")
