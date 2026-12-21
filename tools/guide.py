"""Generate one offline HTML guide from our real Tk screenshots."""
from pathlib import Path
from base64 import b64encode
import sys

root = Path(__file__).resolve().parents[1]


def image(file):
    return "data:image/png;base64,"+b64encode((root/file).read_bytes()).decode()


page = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';img-src data:;style-src 'unsafe-inline'">
<title>上手指南 · XytlxGitQuay</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#142d35;background:#f3f7f7;font:1rem/1.8 "Microsoft YaHei UI","Noto Sans CJK SC",sans-serif;overflow-wrap:anywhere}
header{background:#112f35;color:white}main,.bar,footer{width:min(92%,1000px);margin:auto}
.bar{display:flex;align-items:center;gap:12px;padding:18px 0;flex-wrap:wrap}
.bar img{width:42px}.bar strong{font-size:1.3rem}.bar span{color:#9fe3d2;margin-left:auto;font-size:.95rem}
h1,h2{line-height:1.4;letter-spacing:-.04em}h1{font-size:clamp(1.75rem,4.2vw,2.7rem);margin:0 0 12px}
h2{margin:38px 0 15px}h3{margin:0 0 6px;color:#075f52}p{margin:0 0 12px}
.lead{padding:32px 0 22px}.lead p,footer{color:#526971}
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(min(100%,255px),1fr))}
article{background:white;border-top:4px solid #087565;padding:18px}
code{font: .94em/1.5 Consolas,monospace;color:#075f52;font-weight:bold}
figure{margin:15px 0 24px}figure img{width:100%;height:auto;display:block;border:1px solid #c6d8d6}
figcaption{font-size:.94rem;color:#526971;margin:6px 0}
small{display:block;font-size:.94rem;margin-top:14px}
ol{padding-left:1.6rem}li{margin-bottom:10px}li::marker{color:#087565;font-weight:bold}
details{background:white;margin:10px 0;padding:0 18px 1px}summary{cursor:pointer;padding:12px 0;color:#075f52;font-weight:bold}
footer{padding:32px 0 48px}strong{font-weight:700}details p{max-width:52em}
@media print{details *{display:block}article,figure{break-inside:avoid}}
</style></head><body><header><div class="bar"><img src="@icon" alt=""><strong>XytlxGitQuay</strong>
<span>0.1.1　离线上手指南</span></div></header><main>
<section class="lead"><h1>第一次保存项目版本</h1>
<p>从同一目录中选择适合你的文件。练习时无需账号，所有改动都留在本机。</p></section>
<div class="grid"><article><h3>Debian / Ubuntu</h3>
<p><code>xytlxgitquay_0.1.1_all.deb</code></p>用软件安装器打开，安装后在应用菜单搜索 XytlxGitQuay。建议 Debian 12、Ubuntu 22.04 或更新版本。</article>
<article><h3>其他 Linux 桌面</h3><p><code>XytlxGitQuay-Linux.tar.gz</code></p>完整解压，右键查看 <code>xytlxgitquay.sh</code> 的属性，允许执行后双击并选择“运行”。</article>
<article><h3>Windows 试用</h3><p><code>XytlxGitQuay-Windows-x64.exe</code></p>建议下载同名 ZIP 并完整解压，保留许可文件。双击打开。已包含 Python，另需系统 Git。未签名，请先确认文件来源。</article></div>
<small>Linux 需要 Git 2.34+、Python 3.10+、Tk 8.6、中文字体和图形桌面。下方有打不开时的处理方法。</small>
<h2>先用示例练习</h2>
<p>点左边的“打开练习仓库”。程序会在系统临时目录新建样例，不会打开你的真实项目。系统可能清理临时文件，请勿在这里保存重要资料。</p>
<figure><img src="@home" alt="首页左侧橙色按钮用于打开练习仓库，右侧可选择打开、新建或克隆。"></figure>
<ol><li>点“旅行计划.md”，查看右侧差异。带减号的行将被删除，带加号的行会加入。</li>
<li>点右上角的<strong>暂存文件</strong>。核对左边“已暂存”列表，写下“调整集合时间”，点<strong>提交到本地</strong>。选错时点“取消暂存”即可保留工作文件。</li>
<li>切到<strong>提交历史</strong>，确认最上面的记录。返回“文件变更”，把剩下的行李清单也提交，再点顶栏“分支”创建或切换。</li></ol>
<figure><img src="@staged" alt="当前仅旅行计划已暂存。左下方是填写提交说明的输入框和提交按钮。">
<figcaption>这里已选好旅行计划，未暂存的行李清单不会进入这次提交。两图均为 Windows 同源版实拍窗口。</figcaption></figure>
<h2>打开自己的项目</h2>
<p>点顶部仓库名称回到首页。选择可信的项目文件夹，或用空文件夹新建仓库。用自己的编辑器修改并保存文件，然后按 F5 刷新。若同一文件在两组出现，请先分别查看两个版本，再决定是否替换暂存内容。</p>
<p>提交会保存列表中所有已暂存内容。确认排除了密码和私钥。署名和邮箱会写入历史，推送后其他人可能看到。克隆或同步前请先在系统 Git 配置认证，地址里不要粘贴密码或令牌。</p>
<details><summary>Linux 上打不开怎么办？</summary><p>如果双击只显示文本，在解压后的 XytlxGitQuay 文件夹打开终端，运行 <code>sh ./xytlxgitquay.sh</code>。缺少依赖时，Debian 系列可用 <code>sudo apt install python3 python3-tk git fonts-noto-cjk</code>。若软件安装器不可用，进入安装包目录，执行 <code>sudo apt install ./xytlxgitquay_0.1.1_all.deb</code>。</p></details>
<details><summary>为什么不能推送或拉取？</summary><p>请先处理所有工作区改动。新建仓库默认只有本地副本，需要在其他工具中添加 origin。克隆仓库一般已设置好远端。确认远端地址和分支后再继续。认证失败请先检查 Git 凭据助手、SSH 密钥或访问权限。</p></details>
<details><summary>遇到分叉、冲突或超时怎么办？</summary><p>拉取只允许快进，分叉时停止。请在其他 Git 工具中先核对和解决冲突，再按 F5。发生超时后也要先检查本地和远端历史，避免重复操作。</p></details>
<details><summary>哪些环境验证过？</summary><p>Debian 12 amd64 虚拟机中用 Xvfb 验证了程序安装、图形窗口、Git 流程和卸载。另在 Windows 宿主测试了同源程序。未核验完整 Linux 桌面菜单、软件中心、自动依赖安装或真实平台登录。完整记录见 XytlxGitQuay-Source.zip 中的 docs/TESTING.md。</p></details>
</main><footer>独立 MIT 开源客户端，与 GitHub Desktop 无隶属关系。仅打开可信仓库，Git 可能运行已有的脚本。<br>
源码见 XytlxGitQuay-Source.zip。文件校验见 SHA256SUMS.txt。</footer></body></html>"""
for token, path in (("@icon","xytlxgitquay/icon.png"), ("@home","docs/welcome.png"), ("@staged","docs/staged.png")):
    page = page.replace(token, image(path))
target = Path(sys.argv[1])/"先读我.html"
target.write_text(page, encoding="utf-8", newline="\n")
