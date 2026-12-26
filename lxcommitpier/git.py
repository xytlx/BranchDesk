"""The Git boundary. All paths from porcelain are NUL-delimited and literal."""
from dataclasses import dataclass
from .language import tr
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
from urllib.parse import urlsplit


class Problem(Exception):
    """A recoverable failure with a user-facing explanation."""


LIMIT = 160000
def cutoff():
    return tr("\n\n… Preview shortened. Open the file in an editor for the rest.", "\n\n… 预览已截短，请用编辑器查看完整内容。")
PATCH = ["--no-ext-diff", "--no-textconv", "--no-color"]


def executable():
    git = shutil.which("git")
    if os.name == "nt" and not git:
        for path in [Path(os.environ.get("ProgramFiles", "C:/Program Files"))/"Git/cmd/git.exe",
                     Path.home()/".cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe"]:
            if path.is_file():
                return str(path)
    if not git:
        raise Problem(tr("Git is missing. Install Git 2.34 or newer and reopen LXCommitPier.", "找不到 Git。请先安装 Git 2.34 或更高版本，然后重新打开 LXCommitPier。"))
    return git


def error(raw):
    msg = raw.decode("utf-8", "replace")
    for terms, hint in [
        (("authentication", "publickey", "permission denied", "username", "terminal prompts",
          "could not read password", "host key verification", "403", "401"),
         tr("Authentication or permission failed. Check the Git credential helper or SSH setup, host and access.", "认证或权限检查失败。请在系统 Git 中配置凭据助手或 SSH 密钥，核实主机和访问权限。")),
        (("not a git repository", "must be run in a work tree"),
         tr("No Git working tree. Choose a project containing .git or create one in an empty folder.", "没有找到 Git 工作区。请选择含 .git 的项目文件夹，或在空文件夹中新建。")),
        (("dubious ownership",), tr("Git declined access. Check where this folder came from and who owns it.", "Git 拒绝访问此文件夹。请先核对来源和所有者。")),
        (("not possible to fast-forward", "diverging", "non-fast-forward", "fetch first", "[rejected]"),
         tr("Cannot fast-forward or push. Check the remote history. Resolve divergence in another Git tool, then refresh.", "无法快进或推送被拒绝。请先检查远端历史，分叉时在其他 Git 工具中合并后刷新。")),
        (("would be overwritten", "would be removed"),
         tr("Local files could be overwritten. Back up the files elsewhere, then check branch differences.", "本地文件可能被覆盖。请先在其他位置备份这些文件，再检查分支差异。")),
        (("already exists",), tr("Name already exists. Choose another.", "名称已存在。请选择其他名称。")),
        (("index.lock",), tr("Git is busy. Wait for other operations to finish and refresh.", "Git 正在占用工作区。请等待其他操作完成后刷新。")),
        (("could not resolve", "unable to access", "could not read from remote", "repository not found"),
         tr("Check the address, connection and repository access.", "无法访问仓库。请核对地址、网络和 Git 访问权限。")),
    ]:
        if any(term in msg.lower() for term in terms):
            return Problem(hint)
    detail = re.sub(r"\S+://\S+|(?i:authorization|token|password)\S*.*", tr("[hidden]", "[已隐藏]"), msg)
    return Problem(tr("Git could not finish. Check workspace permissions, refresh and try again.\n", "Git 未能完成操作。请检查工作区和权限，刷新后再试。\n") + detail.strip()[:450])


def run(folder, *args, optional=False, preview=False, network=False, isolated=False):
    env = os.environ.copy()
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_PREFIX",
                "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE",
                "GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL",
                "GIT_CONFIG_COUNT", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG", "GIT_EXTERNAL_DIFF"):
        env.pop(key, None)
    env.update(GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="Never", LC_ALL="C",
               GIT_PAGER="cat", GIT_NO_LAZY_FETCH="1")
    env.setdefault("GIT_ALLOW_PROTOCOL", "file:https:ssh")
    if isolated:
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file")
        env.pop("GIT_TEMPLATE_DIR", None)
    cmd = [executable(), "--no-pager", "--literal-pathspecs", "--no-optional-locks",
           "-c", "core.quotepath=false", "-c", "color.ui=false", "-c", "submodule.recurse=false", *args]
    try:
        # Large patches go to an anonymous temporary file to bound UI memory.
        with tempfile.TemporaryFile() if preview else _pipe() as target:
            result = subprocess.run(cmd, cwd=folder, env=env, shell=False, stdin=subprocess.DEVNULL,
                                    stdout=target, stderr=subprocess.PIPE, timeout=180 if network else 45,
                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if result.returncode:
                if optional and result.returncode == 1:
                    return b""
                raise error(result.stderr)
            if preview:
                target.seek(0)
                data = target.read(LIMIT+1)
                return data[:LIMIT] + (cutoff().encode() if len(data) > LIMIT else b"")
            return result.stdout
    except subprocess.TimeoutExpired:
        raise Problem(tr("Git timed out. Check both local and remote status before retrying.", "Git 操作超时。请先刷新并核对本地和远端状态，避免重复操作。")) from None
    except OSError:
        raise Problem(tr("Cannot run Git. Check the installation, folder path and permissions.", "无法运行 Git。请检查 Git 安装、文件夹路径和读写权限。")) from None


def _pipe():
    from contextlib import nullcontext
    return nullcontext(subprocess.PIPE)


def text(data):
    return data.decode("utf-8", "replace").rstrip("\n")


def location(value):
    """Accept a local path or a narrow set of credential-free remotes."""
    if not value or value.startswith("-") or any(ord(c) < 32 for c in value):
        raise Problem(tr("Enter a trusted repository address.", "请填写可信的仓库地址。"))
    if Path(value).is_absolute() or value.startswith(("./", "../")):
        return value
    try:
        u = urlsplit(value)
        if (u.scheme in ("https", "ssh", "file") and u.path and (u.hostname or u.scheme == "file")
                and u.password is None and not u.query and not u.fragment and "\\" not in value
                and (u.username is None or (u.scheme == "ssh" and re.fullmatch(r"[\w.-]+", u.username)))):
            return value
    except ValueError:
        pass
    if re.fullmatch(r"[\w.-]+@[\w.-]+:[\w./~-]+", value):
        return value
    raise Problem(tr("Use HTTPS, SSH or an absolute local path. Remove passwords, tokens and query strings.", "请用 HTTPS、SSH 或本地绝对路径。地址中不能包含密码、令牌或查询参数。"))


@dataclass(frozen=True)
class Change:
    path: str
    code: str
    staged: bool
    old: str = ""
    index: str = ""

    @property
    def label(self):
        return {"?": tr("Added", "新增"), "A": tr("Added", "新增"), "D": tr("Deleted", "删除"), "M": tr("Modified", "修改"), "T": tr("Type", "类型"),
                "R": tr("Renamed", "改名"), "C": tr("Copied", "复制"), "U": tr("Conflict", "冲突")}.get(self.code, tr("Changed", "变更"))


@dataclass
class State:
    branch: str
    oid: str
    branches: list
    changes: list
    block: str
    upstream: str
    counts: str

    @property
    def staged(self):
        return [c for c in self.changes if c.staged]


@dataclass(frozen=True)
class Entry:
    oid: str
    date: str
    author: str
    title: str


@dataclass(frozen=True)
class Plan:
    action: str
    branch: str
    remote: str
    url: str
    oid: str


class Repo:
    def __init__(self, root, isolated=False):
        self.root = root
        self.isolated = isolated

    def git(self, *args, **kw):
        if not (self.root/".git").exists():
            raise Problem(tr("The original .git directory moved or is unavailable. Reopen the correct repository.", "原仓库的 .git 已移动或不可用。请重新打开正确的仓库。"))
        return run(self.root, *args, isolated=self.isolated, **kw)

    @classmethod
    def open(cls, folder, isolated=False):
        raw = run(folder, "rev-parse", "--show-toplevel", isolated=isolated)
        return cls(Path(os.fsdecode(raw.removesuffix(b"\n"))).resolve(), isolated)

    @staticmethod
    def destination(folder):
        path = Path(folder).resolve()
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            raise Problem(tr("Choose an empty folder to avoid overwriting files.", "为避免覆盖文件，请选择一个空文件夹。"))
        return path

    @classmethod
    def init(cls, folder, isolated=False):
        path = cls.destination(folder)
        path.mkdir(exist_ok=True)
        run(path, "init", "-b", "main", isolated=isolated)
        return cls.open(path, isolated)

    @classmethod
    def clone(cls, source, folder):
        path = cls.destination(folder)
        run(path.parent, "clone", "--no-hardlinks", "--", location(source), str(path), network=True)
        return cls.open(path)

    def state(self):
        records = iter(self.git("status", "--porcelain=v2", "-z", "--branch", "--ahead-behind",
                                "--renames", "--untracked-files=all").split(b"\0"))
        info, rows, block = {}, [], ""
        for raw in records:
            if not raw:
                continue
            line = os.fsdecode(raw)
            if line.startswith("# "):
                key, _, value = line[2:].partition(" ")
                info[key] = value
            elif line.startswith("? "):
                rows.append(Change(line[2:], "?", False))
            elif line.startswith("u "):
                rows.append(Change(line.split(" ", 10)[-1], "U", False))
                block = tr("Resolve conflicts and finish the merge in your other Git tool, then refresh.", "存在冲突。请在其他 Git 工具中解决并完成合并，再刷新。")
            elif line.startswith(("1 ", "2 ")):
                parts = line.split(" ", 9 if line[0] == "2" else 8)
                old = os.fsdecode(next(records)) if line[0] == "2" else ""
                x, y = parts[1]
                if x != ".":
                    rows.append(Change(parts[-1], x, True, old, parts[4] + ":" + parts[7]))
                if y != ".":
                    rows.append(Change(parts[-1], y, False))
        branch = info.get("branch.head", "")
        oid = info.get("branch.oid", "")
        branches = text(self.git("for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads")).splitlines()
        gitdir = Path(os.fsdecode(self.git("rev-parse", "--absolute-git-dir").removesuffix(b"\n")))
        if not block and any((gitdir/name).exists() for name in (
                "MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-apply",
                "rebase-merge", "BISECT_START", "sequencer")):
            block = tr("Finish the pending Git operation in its original tool, then refresh.", "其他 Git 操作尚未完成。请先在原工具中处理，再刷新。")
        return State("" if branch == "(detached)" else branch, "" if oid == "(initial)" else oid,
                     branches, rows, block, info.get("branch.upstream", ""), info.get("branch.ab", ""))

    def diff(self, row):
        if row.code == "?":
            path = self.root/row.path
            if path.parent.resolve() != path.parent or not stat.S_ISREG(path.lstat().st_mode):
                return tr("Link or nested repository. Target not read.", "链接或嵌套仓库，未读取目标内容。")
            with path.open("rb") as src:
                data = src.read(LIMIT+1)
            if b"\0" in data:
                return tr("Binary file. No text preview.", "二进制文件，无法预览文本。")
            return data[:LIMIT].decode("utf-8", "replace") + (cutoff() if len(data) > LIMIT else "")
        paths = [row.path] + ([row.old] if row.old else [])
        return text(self.git("diff", *PATCH, *(["--cached"] if row.staged else []), "--", *paths,
                             preview=True))

    def guard(self, clean=False):
        state = self.state()
        if state.block:
            raise Problem(state.block)
        if clean and state.changes:
            raise Problem(tr("Commit or save pending changes elsewhere. Refresh before continuing.", "工作区还有改动。请先提交，或在其他工具中妥善保存后刷新。"))
        return state

    def toggle(self, row, expected=None):
        state = self.guard()
        if expected and (state.branch, state.oid, state.staged) != (expected.branch, expected.oid, expected.staged):
            raise Problem(tr("The branch or stage changed. Refresh and review.", "分支或暂存内容已改变，请刷新后核对。"))
        if row not in state.changes:
            raise Problem(tr("The file changed. Refresh before retrying.", "文件状态已变，请刷新后重试。"))
        if not row.staged:
            self.git("add", "--", row.path)
        elif not state.oid:
            self.git("rm", "--cached", "--", row.path)
        else:
            paths = [row.path] + ([row.old] if row.old and row.code == "R" else [])
            self.git("restore", "--staged", "--", *paths)

    def identity(self):
        return tuple(text(self.git("config", "--get", "user."+k, optional=True)) for k in ("name", "email"))

    def commit(self, message, expected, author):
        if not message.strip():
            raise Problem(tr("Enter a short description of the changes.", "请填写本次改动的说明。"))
        name, email = (s.strip() for s in author)
        if not name or "@" not in email or any(c in name+email for c in "\r\n<>"):
            raise Problem(tr("Enter a valid author name and email. They appear in the commit history.", "请填写有效的署名和邮箱。它们会出现在提交记录中。"))
        state = self.guard()
        if (state.branch, state.oid, state.staged) != (expected.branch, expected.oid, expected.staged):
            raise Problem(tr("The branch or stage changed. Refresh and verify before committing.", "分支或暂存内容已改变。请刷新后核对，再提交。"))
        if not state.branch or not state.staged:
            raise Problem(tr("Switch to a local branch and stage files first.", "请先切到本地分支并暂存文件。"))
        self.git("-c", "user.name="+name, "-c", "user.email="+email, "commit", "-m", message.strip())

    def history(self):
        raw = self.git("log", "-100", "-z", "--format=%H%x00%as%x00%an%x00%s")
        parts = raw.decode("utf-8", "replace").split("\0")
        return [Entry(*parts[i:i+4]) for i in range(0, len(parts)-1, 4)]

    def show(self, oid):
        if not re.fullmatch(r"[a-f0-9]{40,64}", oid):
            raise Problem(tr("Invalid commit ID. Refresh the project.", "无效提交编号，请刷新。"))
        return text(self.git("show", *PATCH, "--stat", "--patch", "--format=%s%n%an · %as%n%H%n%b",
                             oid, "--", preview=True))

    def switch(self, name, create=False):
        state = self.guard(clean=True)
        if not state.oid:
            raise Problem(tr("Make the first commit before creating a branch.", "请先完成第一次提交，再创建分支。"))
        if not name or name.startswith("-") or name == "HEAD" or (not create and name not in state.branches):
            raise Problem(tr("Choose a local branch or type a valid new name.", "请选择本地分支或输入有效的新名称。"))
        try:
            self.git("check-ref-format", "refs/heads/"+name)
        except Problem:
            raise Problem(tr("Invalid branch name. Try letters, numbers, hyphens or slashes.", "分支名无效。建议使用字母、数字、短横线或斜线。")) from None
        self.git("checkout", "--no-guess", "--no-overwrite-ignore", *(["-b"] if create else []), name, "--")

    def plan(self, action):
        state = self.guard(clean=True)
        if action not in ("pull", "push") or not state.branch or not state.oid:
            raise Problem(tr("Switch to a local branch with at least one commit.", "请先切换到有提交记录的本地分支。"))
        key = "branch."+state.branch
        remote = text(self.git("config", "--get", key+".remote", optional=True)) or "origin"
        tracking = text(self.git("config", "--get-all", key+".merge", optional=True))
        if tracking and tracking != "refs/heads/"+state.branch:
            raise Problem(tr("The upstream branch name differs. Check the mapping in another Git tool.", "上游分支与本地名称不同，请在其他 Git 工具中核对映射。"))
        if (not re.fullmatch(r"[\w][\w./-]*", remote)
                or remote not in text(self.git("remote")).splitlines()):
            raise Problem(tr("No remote configured. Local repositories stay on this computer. Configure origin in another Git tool first.", "没有可用远端。新建仓库只保存在本机，可先在其他 Git 工具中添加 origin。"))
        pushing = action == "push"
        urls = text(self.git("remote", "get-url", *(["--push"] if pushing else []), "--all", remote)).splitlines()
        mirror = self.git("config", "--bool", "--get", "remote."+remote+".mirror", optional=True)
        if len(urls) != 1 or mirror.strip() == b"true":
            raise Problem(tr("Multiple URLs or mirror remotes must be reviewed in another Git tool.", "多地址或镜像远端不支持一键同步，请用其他 Git 工具核对。"))
        return Plan(action, state.branch, remote, location(urls[0]), state.oid)

    def sync(self, plan):
        if self.plan(plan.action) != plan:
            raise Problem(tr("The target or commit changed. Refresh and confirm again.", "同步目标或提交已变化，请刷新并重新确认。"))
        ref = "refs/heads/"+plan.branch
        if plan.action == "push":
            self.git("push", "--no-follow-tags", "--recurse-submodules=no", "-u", plan.remote,
                     ref+":"+ref, network=True)
        else:
            self.git("fetch", "--no-tags", "--no-prune", "--no-recurse-submodules", "--refmap=",
                     plan.remote, ref, network=True)
            if self.plan(plan.action) != plan:
                raise Problem(tr("The working tree changed. Refresh and confirm again.", "工作区已变化，请刷新并重新确认。"))
            self.git("merge", "--ff-only", "--no-autostash", "--no-overwrite-ignore", "FETCH_HEAD")


def demo():
    repo = Repo.init(tempfile.mkdtemp(prefix="LXCommitPier-"), isolated=True)
    repo.git("config", "--local", "user.name", tr("Demo user", "练习用户"))
    repo.git("config", "--local", "user.email", "demo@example.invalid")
    md = repo.root/tr("Itinerary.md", "旅行计划.md")
    md.write_bytes(tr("# Weekend by the sea\n\nSaturday  09:00  Meet at the pier\nSunday    16:00  Head home\n", "# 周末去看海\n\n星期六  09:00  码头集合\n星期日  16:00  回家\n").encode())
    repo.git("add", "--", md.name)
    repo.git("commit", "-m", tr("Plan a weekend trip", "写下周末的行程"))
    repo.git("branch", "plan-b")
    md.write_bytes(tr("# Weekend by the sea\n\nSaturday  08:30  Meet at the pier\nSaturday  17:00  Watch the sunset\nSunday    16:00  Head home\n", "# 周末去看海\n\n星期六  08:30  码头集合\n星期六  17:00  海边看日落\n星期日  16:00  回家\n").encode())
    (repo.root/tr("Packing.txt", "行李清单.txt")).write_bytes(tr("Camera\nCharger\nSun hat\n", "相机\n充电器\n遮阳帽\n").encode())
    return repo
