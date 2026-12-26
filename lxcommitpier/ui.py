"""Tk application. No calls into Tcl from worker threads."""
from .language import tr
from . import language
import gc
import queue
import re
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from . import VERSION, Repo, Problem, demo
from . import widgets as w
from .widgets import (frame, label, button, entry, rule, Dialog, clean, short, DARK, DEEP,
                      PAPER, LINE, MUTED, MIST, INK, PALE, TEAL, HOVER, RUST, ORANGE)


class App:
    def __init__(self, root):
        self.win, self.repo, self.state = root, None, None
        self.busy = self.history = False
        self.active = None
        self.rows = {}
        self.author = ("", "")
        self.drafts = {}
        self.runner = None
        self.notice = tk.StringVar(master=root)
        self.dialog = None
        language.load()
        w.setup(root)
        self.icon = tk.PhotoImage(master=root, file=str(Path(__file__).with_name("icon.png")))
        root.iconphoto(True, self.icon)
        self.mark = self.icon.subsample(4)
        root.title(tr("LXCommitPier   ·   Git workspace", "LXCommitPier   ·   Git 工作台"))
        root.configure(bg=MIST)
        root.geometry(f"{min(1190,root.winfo_screenwidth()-48)}x{min(770,root.winfo_screenheight()-92)}")
        root.minsize(866, 560)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<F5>", lambda e: self.refresh())
        root.bind("<Control-o>", lambda e: self.choose())
        root.bind("<Control-Return>", lambda e: self.commit())
        root.bind("<F1>", lambda e: self.help())
        self.build_panels()

    def build_panels(self):
        root = self.win
        footer = self.footer = frame(root, MIST)
        footer.pack(side="bottom", fill="x")
        self.feedback = label(footer, textvariable=self.notice, size=10, color=MUTED, wraplength=800)
        self.feedback.pack(fill="x", padx=20, pady=9)
        self.line = frame(root, LINE, height=3)
        self.line.pack(side="bottom", fill="x")
        self.progress = ttk.Progressbar(self.line, mode="indeterminate")
        self.top = frame(root, DARK)
        self.top.pack(fill="x")
        label(self.top, image=self.mark).pack(side="left", padx=(22, 9), pady=16)
        label(self.top, "LXCommitPier", 16, PAPER, True).pack(side="left")
        button(self.top, tr("Help", "使用帮助"), self.help, "nav", size=10).pack(side="right", padx=(8, 20))
        langs = frame(self.top, DEEP)
        langs.pack(side="right", padx=6, pady=9)
        self.en = button(langs, "English", lambda: self.translate("en"),
                         "sun" if language.active()=="en" else "nav", x=10, y=5, size=10)
        self.zh = button(langs, "简体中文", lambda: self.translate("zh-CN"),
                         "sun" if language.active()=="zh-CN" else "nav", x=10, y=5, size=10)
        self.zh.configure(font=(w.CJK, 10, "bold"))
        self.en.pack(side="left", padx=2, pady=2)
        self.zh.pack(side="left", padx=2, pady=2)
        label(self.top, "v"+VERSION, 10, "#b7c8e2").pack(side="left", padx=14)
        self.home = frame(root, MIST)
        self.work = frame(root)
        self.home.pack(fill="both", expand=True)
        self.welcome()
        self.workspace()
        self.tell(tr("No account needed for local work. Only open trusted repositories. Git can run scripts configured by a repository.", "本地操作无需账号。请只打开来源可信的仓库，Git 可能执行仓库配置的脚本。"))

    def translate(self, code):
        if self.locked() or code == language.active():
            return
        saved = language.use(code)
        in_project = bool(self.work.winfo_manager())
        selected = self.active
        self.remember()
        for section in (self.top, self.footer, self.line, self.home, self.work):
            section.destroy()
        self.active = self.dialog = None
        self.rows.clear()
        self.win.title(tr("LXCommitPier   ·   Git workspace", "LXCommitPier   ·   Git 工作台"))
        w.setup(self.win)
        self.build_panels()
        if self.repo:
            self.message.insert(0, self.drafts.get(self.repo.root, ""))
            if in_project:
                self.home.pack_forget()
                self.work.pack(fill="both", expand=True)
                self.update(tr("Refreshing", "正在刷新"), prefer=selected)
            else:
                self.resume.pack(fill="x", pady=(10,0))
        if not saved:
            self.tell(tr("Language changed for this session only.", "语言选择仅本次有效。"))
        (self.en if code=="en" else self.zh).focus_set()

    def tell(self, message, issue=False):
        self.notice.set(message)
        self.feedback.config(fg=RUST if issue else MUTED)

    def locked(self):
        return self.busy or self.win.grab_current() is not None

    def join_worker(self):
        if self.runner is not None:
            self.runner.join()
            self.runner = None

    def job(self, caption, work, success):
        if self.locked():
            return
        self.busy = True
        self.tell(caption+"…")
        self.progress.place(relwidth=1, relheight=1)
        self.progress.start(14)
        self.win.config(cursor="watch")
        self.controls()
        result = queue.Queue()

        def worker():
            try:
                result.put((work(), None))
            except (OSError, Problem, UnicodeError) as exc:
                result.put((None, str(exc)))
            except Exception as exc:
                result.put((None, tr("Refresh and check the repository. Error type ", "未完成操作，请刷新并检查仓库状态。错误类型 ")+type(exc).__name__))

        def finish():
            if self.runner.is_alive():
                self.win.after(30, finish)
                return
            self.join_worker()
            payload, error = result.get()
            self.progress.stop()
            self.progress.place_forget()
            self.win.config(cursor="")
            self.busy = False
            self.controls()
            if error:
                self.tell(error, True)
            else:
                success(payload)

        # Reclaim old Tk callback cycles on the UI thread before starting Git.
        gc.collect()
        self.runner = threading.Thread(target=worker, name="LXCommitPier Git")
        self.runner.start()
        self.win.after(30, finish)

    def welcome(self):
        panel = frame(self.home, MIST)
        panel.place(relx=.5, rely=.5, anchor="center", relwidth=.94, relheight=.91)
        intro = frame(panel, DEEP)
        intro.place(x=0, y=0, relwidth=.46, relheight=1)
        art = tk.Canvas(intro, bg=DEEP, bd=0, highlightthickness=0)
        art.place(relwidth=1, relheight=1)
        art.bind("<Configure>", self.draw)
        copy = frame(intro, DEEP)
        copy.place(relx=.08, rely=.09)
        label(copy, tr("L O C A L    /    G I T", "G I T    /    本 地 工 作 台"), 10, "#98ead2", True).pack(anchor="w")
        label(copy, tr("Review changes.\nSave a version.", "看清改动，\n再保存一个版本。"), 22, PAPER, True).pack(anchor="w", pady=(16, 12))
        label(copy, tr("Practice with a weekend itinerary.", "从一份旅行计划开始，练习暂存和提交。"), 10, "#d3deed").pack(anchor="w")
        self.practice = button(copy, tr("Open practice project   →", "打开练习仓库   →"), lambda: self.load(demo, tr("Preparing practice files", "正在准备示例")), "sun")
        self.practice.pack(anchor="w", pady=(18, 8))
        label(copy, tr("Practice files are temporary. Keep real work elsewhere.", "仅在系统临时目录创建示例，可能被系统清理。"), 9, "#d3deed").pack(anchor="w")
        actions = frame(panel)
        actions.place(relx=.46, rely=0, relwidth=.54, relheight=1)
        content = frame(actions)
        content.place(relx=.1, rely=.5, anchor="w", relwidth=.8)
        label(content, tr("Start a project", "开始工作"), 19, bold=True).pack(anchor="w")
        label(content, tr("A repository is a folder with version history.", "仓库就是带版本记录的项目文件夹。"), size=10, color=MUTED).pack(anchor="w", pady=(6, 20))
        self.local = button(content, tr("Open local repository", "打开本地仓库"), self.choose, "main", y=10)
        self.local.pack(fill="x")
        self.new = button(content, tr("Create repository", "新建仓库"), lambda: self.choose(True), y=10)
        self.new.pack(fill="x", pady=(12, 4))
        label(content, tr("Start in an empty folder on this computer.", "选择空文件夹，在本机开始记录版本。"), 10, MUTED).pack(anchor="w")
        self.clone_btn = button(content, tr("Clone repository", "克隆仓库"), self.clone, y=10)
        self.clone_btn.pack(fill="x", pady=(15, 4))
        label(content, tr("Copy a local project or a remote repository.", "从远端地址或本地路径复制项目。"), 10, MUTED).pack(anchor="w")
        self.resume = button(content, tr("Back to current project", "返回当前仓库"), self.back, "plain", y=5, size=10)
        self.local.focus_set()

    @staticmethod
    def draw(event):
        c, width, height = event.widget, event.width, event.height
        c.delete("all")
        # A stylized branch graph. The endpoints remain visible at the minimum window size.
        base = height-40
        spread = min(132, max(64, height*.20))
        for y in range(max(0,int(base-spread-55)),height):
            fraction=(height-y)/max(1,spread+95)
            color="#%02x%02x%02x" % (round(27-2*fraction),round(57-11*fraction),round(102-24*fraction))
            c.create_line(0,y,width,y,fill=color)
        for x in range(12,width,20):
            for y in range(int(base-spread),height,20):
                c.create_rectangle(x,y,x+1,y+1,fill="#3a577f",outline="")
        lines = [(-.05,1.1,0,"#89e8ce"),(.08,.79,.55,"#86b9ff"),(.43,1.28,1,"#ffbf83")]
        for start,stop,shift,color in lines:
            left,right=width*start,width*stop
            y=base-spread*shift
            curve=(left,base,left+32,base,left+60,y,right-60,y,right-32,base,right,base)
            for thick,tint in ((9,"#203c60"),(3,color)):
                c.create_line(*curve,smooth=True,width=thick,fill=tint)
        for x,offset,fill in ((.10,0,ORANGE),(.38,0,ORANGE),(.76,0,ORANGE),(.93,0,ORANGE),
                              (.30,.55,"#86b9ff"),(.49,.55,"#86b9ff"),(.69,1,"#ffbf83"),(.92,1,"#ffbf83")):
            x,y=x*width,base-offset*spread
            c.create_oval(x-9,y-9,x+9,y+9,outline="#1d3658",fill="#1d3658")
            c.create_oval(x-5,y-5,x+5,y+5,outline=fill,fill=DEEP,width=3)

    def workspace(self):
        bar = frame(self.work)
        bar.pack(fill="x", padx=18, pady=12)
        self.project = button(bar, "", self.homepage, x=10)
        self.project.pack(side="left")
        self.branches = button(bar, "", self.branch_dialog, "light", x=10)
        self.branches.pack(side="left", padx=8)
        self.push = button(bar, tr("↑  Push", "↑  推送"), lambda: self.sync("push"))
        self.push.pack(side="right")
        self.pull = button(bar, tr("↓  Pull", "↓  拉取"), lambda: self.sync("pull"))
        self.pull.pack(side="right", padx=8)
        self.reload = button(bar, tr("Refresh  F5", "刷新  F5"), self.refresh, "plain")
        self.reload.pack(side="right")
        rule(self.work)
        self.path = label(self.work, size=10, color=MUTED, bg=MIST)
        self.path.config(padx=18)
        self.path.pack(fill="x", ipady=7)
        rule(self.work)
        body = frame(self.work, LINE)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, minsize=330, weight=1)
        body.columnconfigure(1, minsize=480, weight=3)
        body.rowconfigure(0, weight=1)
        left = frame(body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 1))
        right = frame(body)
        right.grid(row=0, column=1, sticky="nsew")
        tabs = frame(left, MIST)
        tabs.pack(fill="x", padx=13, pady=13)
        self.change_tab = button(tabs, tr("Changes", "文件变更"), lambda: self.tab(False), "light")
        self.history_tab = button(tabs, tr("History", "提交历史"), lambda: self.tab(True))
        for tab in (self.change_tab, self.history_tab):
            tab.pack(side="left", fill="x", expand=True)
        self.hint = label(left, size=10, color=MUTED, wraplength=302)
        self.hint.pack(fill="x", padx=17, pady=(0, 9))
        self.composer = frame(left)
        rule(self.composer)
        hdr = frame(self.composer)
        hdr.pack(fill="x", padx=15, pady=(9, 5))
        label(hdr, tr("Commit message", "提交说明"), 10, bold=True).pack(side="left")
        self.by = button(hdr, tr("Set author", "设置署名"), self.identity, "plain", size=10, x=5, y=3)
        self.by.pack(side="right")
        self.message = entry(self.composer)
        self.message.pack(fill="x", padx=16, ipady=3)
        self.save = button(self.composer, tr("Commit locally", "提交到本地"), self.commit, "main")
        self.save.pack(fill="x", padx=16, pady=(10, 15))
        rule(left)
        self.listbox = frame(left, PAPER)
        self.listbox.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(self.listbox, columns=("state", "item"), selectmode="browse",
                                 show="tree", height=3, takefocus=True)
        self.tree.column("#0", width=0, stretch=False)
        self.tree.column("state", width=89, stretch=False, anchor="center")
        self.tree.column("item", width=180)
        scroll = ttk.Scrollbar(self.listbox, command=self.tree.yview)
        self.tree.config(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.select)
        self.tree.bind("<space>", lambda e: self.toggle())
        self.tree.bind("<FocusIn>", lambda e: self.listbox.config(highlightthickness=1, highlightbackground=TEAL))
        self.tree.bind("<FocusOut>", lambda e: self.listbox.config(highlightthickness=0))
        self.tree.tag_configure("group", background=MIST, foreground=MUTED, font=(w.UI, 10, "bold"))
        self.tree.tag_configure("staged", foreground=TEAL)
        self.tree.tag_configure("deleted", foreground=RUST)
        title = frame(right)
        title.pack(fill="x", padx=19, pady=14)
        self.stage = button(title, tr("Stage file", "暂存文件"), self.toggle, "main")
        self.stage.pack(side="right", padx=(10, 0))
        self.filename = label(title, size=13, bold=True, width=1)
        self.filename.pack(fill="x", expand=True)
        self.caption = label(title, size=10, color=MUTED, width=1)
        self.caption.pack(fill="x", expand=True, pady=(3, 0))
        rule(right)
        self.info = label(right, size=10, color=MUTED, bg=MIST, width=1)
        self.info.config(padx=19)
        self.info.pack(fill="x", ipady=7)
        rule(right)
        space = frame(right)
        space.pack(fill="both", expand=True)
        self.preview = tk.Text(space, font=(w.MONO, 11), undo=False, wrap="none", bd=0, height=2, width=1,
                               padx=16, pady=12, spacing1=3, spacing3=3, relief="flat", fg=INK, bg=PAPER,
                               highlightthickness=1, highlightcolor=TEAL, highlightbackground=PAPER,
                               state="disabled", cursor="xterm", selectbackground=TEAL, inactiveselectbackground=TEAL)
        for axis, side, fill in [("x", "bottom", "x"), ("y", "right", "y")]:
            sb = ttk.Scrollbar(space, orient="horizontal" if axis=="x" else "vertical",
                               command=getattr(self.preview, axis+"view"))
            sb.pack(side=side, fill=fill)
            self.preview.config(**{axis+"scrollcommand": sb.set})
        self.preview.pack(fill="both", expand=True)
        for tag, fg, bg in [("+", "#096644", "#e3f7ed"), ("-", "#9b3528", "#ffeceb"),
                            ("meta", MUTED, MIST), ("@", "#265784", "#e7f1fc"), ("note", MUTED, PAPER)]:
            self.preview.tag_configure(tag, foreground=fg, background=bg)
        self.preview.tag_configure("note", font=(w.UI, 11), spacing3=7)

    def controls(self):
        for b in (self.en, self.zh, self.local, self.new, self.clone_btn, self.practice, self.resume, self.project,
                  self.reload, self.branches, self.pull, self.push, self.by, self.history_tab,
                  self.change_tab, self.stage, self.save):
            b.config(state="disabled" if self.busy else "normal")
        if self.state is None:
            return
        if self.history or self.state.block or self.active is None or self.active.code == "U":
            self.stage.config(state="disabled")
        if not self.state.staged or self.state.block or not self.state.branch:
            self.save.config(state="disabled")
        self.message.config(state="disabled" if self.busy else "normal")

    def homepage(self):
        if self.locked():
            return
        self.work.pack_forget()
        self.resume.pack(fill="x", pady=(10, 0))
        self.home.pack(fill="both", expand=True)
        self.tell(tr("Choose a trusted repository or return to the current one.", "选择项目，或返回当前仓库。只打开来源可信的仓库。"))

    def back(self):
        self.home.pack_forget()
        self.work.pack(fill="both", expand=True)
        # pack() schedules mapping for the next event. Refresh the active
        # repository directly, even when the rebuilt panel is not yet mapped.
        self.update(tr("Refreshing", "正在刷新"))

    def choose(self, create=False):
        if self.locked():
            return
        path = filedialog.askdirectory(parent=self.win, mustexist=True,
                                       title=tr("Choose an empty folder for the new repository", "选择空文件夹来新建仓库") if create else tr("Open a trusted Git project", "打开可信的 Git 项目文件夹"))
        if path:
            (self.create_folder if create else self.open_folder)(path)

    def open_folder(self, folder):
        self.load(lambda: Repo.open(folder), tr("Opening local repository", "正在打开本地仓库"))

    def create_folder(self, folder):
        self.load(lambda: Repo.init(folder), tr("Creating repository", "正在新建仓库"))

    def clone(self):
        if self.locked():
            return
        d = self.dialog = Dialog(self.win, tr("Clone repository", "克隆仓库"), tr("Copy a trusted project to this computer. Use credentials configured in Git. Keep passwords and tokens out of the address.", "复制可信的仓库到本机。请使用系统 Git 已配置的认证，地址中不要填写密码或令牌。"))
        d.field = d.input(tr("HTTPS, SSH or an absolute local path", "HTTPS、SSH 地址或本地仓库绝对路径"))
        def submit():
            source = d.field.get().strip()
            try:
                from .git import location
                location(source)
            except Problem as e:
                d.error.config(text=str(e))
                return
            dest = filedialog.askdirectory(parent=d.win, title=tr("Choose an empty destination folder", "选择接收项目的空文件夹"), mustexist=True)
            if dest:
                d.win.destroy()
                self.load(lambda: Repo.clone(source, dest), tr("Cloning repository", "正在克隆，请稍候"))
        d.show(tr("Choose destination and clone", "选择空文件夹并克隆"), submit, d.field)

    def load(self, get_repo, title):
        def read():
            repo = get_repo()
            return repo, repo.state(), repo.identity()
        def ready(result):
            self.remember()
            self.repo, state, self.author = result
            self.history = False
            self.home.pack_forget()
            self.work.pack(fill="both", expand=True)
            self.message.delete(0, "end")
            self.message.insert(0, self.drafts.get(self.repo.root, ""))
            self.render(state)
            self.win.after_idle(self.tree.focus_set)
        self.job(title, read, ready)

    def remember(self):
        if self.repo:
            self.drafts[self.repo.root] = self.message.get()

    def refresh(self, note=""):
        if self.repo and self.work.winfo_ismapped() and not self.locked():
            self.update(tr("Refreshing", "正在刷新"), note=note)

    def update(self, title, operation=None, note="", prefer=None, clear=False):
        def work():
            if operation:
                operation()
            state = self.repo.state()
            return state, self.repo.history() if self.history and state.oid else []
        def done(result):
            if clear:
                self.message.delete(0, "end")
            self.render(*result, note=note, prefer=prefer)
        self.job(title, work, done)

    def tab(self, history):
        if self.locked():
            return
        self.history = history
        self.active = None
        self.refresh()

    def render(self, state, entries=(), note="", prefer=None):
        self.state = state
        repo = self.repo
        name = tr("Practice", "练习仓库") if repo.isolated else repo.root.name or str(repo.root)
        branch = state.branch or tr("Detached HEAD", "分离的 HEAD")
        self.win.title(f"{name}  ·  {branch}    —    LXCommitPier")
        self.project.config(text=tr("Repo   ", "仓库   ")+short(name, 10)+"  ▾")
        self.branches.config(text=tr("Branch   ", "分支   ")+short(branch, 11)+"  ▾")
        self.by.config(text=short(self.author[0], 10) or tr("Set author", "设置署名"))
        upstream = tr("Local only", "仅本地") if not state.upstream else tr("Tracking ", "跟踪 ")+state.upstream
        match = re.fullmatch(r"\+(\d+) -(\d+)", state.counts)
        if match:
            upstream += tr(f"   ·   Ahead {match[1]}   Behind {match[2]} (local)", f"   ·   领先 {match[1]}   落后 {match[2]}（本地记录）")
        folder = tr("Practice project  ·  Temporary folder", "练习仓库  ·  系统临时文件夹") if repo.isolated else short(clean(str(repo.root)), 65)
        self.path.config(text=short(upstream, 46)+"      /      "+folder)
        self.change_tab.config(text=tr("Changes", "文件变更") + f"   {len(set(r.path for r in state.changes))}")
        for b, selected in ((self.change_tab, not self.history), (self.history_tab, self.history)):
            b.base = PALE if selected else MIST
            b.config(bg=b.base, fg=HOVER if selected else MUTED, highlightbackground=b.base)
        self.save.config(text=tr(f"Commit locally   ·   {len(state.staged)}", f"提交到本地   ·   {len(state.staged)} 个文件"))
        self.tree.delete(*self.tree.get_children())
        self.rows.clear()
        self.active = None
        self.composer.pack_forget()
        if self.history:
            self.stage.pack_forget()
            self.hint.config(text=tr(f"Recent commits   ·   {len(entries)}", f"当前分支最近 {len(entries)} 条记录"))
            for item in entries:
                self.add_row(item, item.oid[:7], clean(item.title))
        else:
            self.composer.pack(side="bottom", fill="x", before=self.listbox)
            if not self.stage.winfo_manager():
                self.stage.pack(side="right", padx=(10, 0), before=self.filename)
            self.hint.config(text=tr("Select to preview. Space toggles staging.", "单击查看差异，空格键暂存或取消"))
            for staged, heading in [(False, tr("Unstaged", "未暂存")), (True, tr("Staged", "已暂存"))]:
                group = [c for c in state.changes if c.staged == staged]
                if not group:
                    continue
                self.tree.insert("", "end", values=(heading, len(group)), tags=("group",))
                for c in group:
                    self.add_row(c, c.label, clean(c.path), "staged" if staged else "deleted" if c.code=="D" else "")
        if not state.branch:
            note = tr("No local branch. Use Branch to create or switch.", "当前未在本地分支上，请用「分支」创建或切换。")
        self.status = state.block or note or (tr("Practice mode   ·   Stage files, enter a short message and commit locally.", "练习模式   ·   暂存想记录的文件，写一句说明，再提交到本地。") if repo.isolated
                                            else tr("Only staged changes are committed. Press F5 after editing a file elsewhere.", "只会提交已暂存的内容。外部编辑后请按 F5 刷新。"))
        self.controls()
        self.tell(self.status, bool(state.block))
        if not self.rows:
            self.filename.config(text=tr("No commits yet", "还没有提交") if not state.oid else tr("No pending changes", "没有未提交的改动"))
            self.caption.config(text=tr("Your working tree is clean", "当前没有需要处理的文件") if not self.history else tr("Current branch", "当前分支"))
            self.stage.config(text=tr("Stage file", "暂存文件"), state="disabled")
            self.info.config(text=tr("Next steps", "下一步"))
            self.paint(tr("Create or edit a file in the project, then refresh with F5.\n\n", "在项目文件夹中创建或修改文件，再按 F5 刷新。\n\n") +
                       tr("1. Select a file and review its changes.\n2. Stage the files to save.\n3. Enter a message and commit locally.", "1. 选择文件，查看修改内容。\n2. 暂存想要记录的文件。\n3. 填写说明，提交到本地。"), plain=True)
            return
        key = next((k for k,r in self.rows.items() if r == prefer), next(iter(self.rows)))
        if prefer and isinstance(prefer, tuple):
            key = next((k for k,r in self.rows.items() if (r.path,r.staged)==prefer), key)
        self.tree.selection_set(key)
        self.tree.focus(key)
        self.tree.see(key)
        self.select()

    def add_row(self, obj, key, title, tag=""):
        iid = self.tree.insert("", "end", values=(key, title), tags=(tag,))
        self.rows[iid] = obj

    def select(self, event=None):
        sel = self.tree.selection()
        if self.busy or not sel:
            return
        obj = self.rows.get(sel[0])
        if not obj:
            self.active = None
            self.controls()
            return
        if self.active == obj:
            return
        self.active = obj
        history = self.history
        if history:
            self.filename.config(text=clean(obj.title))
            self.caption.config(text=f"{clean(obj.author)}   ·   {obj.date}   ·   {obj.oid[:10]}")
        else:
            self.filename.config(text=clean(obj.path))
            self.caption.config(text=(tr("Staged   ·   Included in the next commit", "已暂存  ·  将随提交保存") if obj.staged else tr("Unstaged   ·   Outside the next commit", "未暂存  ·  尚未加入提交"))
                                + (tr("    Previously ", "    原名 ")+clean(obj.old) if obj.old else ""))
            self.stage.config(text=tr("Unstage", "取消暂存") if obj.staged else tr("Stage file", "暂存文件"))
        self.info.config(text=tr("Reading…", "正在读取…"))
        self.paint("")
        def finish(data):
            if self.tree.selection() != sel:
                self.select()
                return
            plain = not history and obj.code == "?"
            self.info.config(text=tr("New file preview", "新文件预览") if plain else tr("Diff       +  Added lines        −  Removed lines", "差异预览      +  新增行        −  删除行"))
            self.paint(data or tr("No text changes to display.", "没有可显示的文本差异。"), plain=plain)
            self.tell(self.status, bool(self.state.block))
        self.job(tr("Reading file", "正在读取内容"), lambda: self.repo.show(obj.oid) if history else self.repo.diff(obj), finish)

    def paint(self, data, plain=False):
        box = self.preview
        box.config(state="normal")
        box.delete("1.0", "end")
        if plain:
            box.insert("end", data, "note")
        else:
            for line in data.splitlines()[:4000]:
                tag = "meta" if line == "---" or line.startswith(("diff --", "index ", "+++ ", "--- ")) else line[:1]
                box.insert("end", line+"\n", tag if tag in ("+", "-", "@", "meta") else "")
            if data.count("\n") > 4000:
                box.insert("end", tr("\n… Showing the first 4,000 lines.", "\n… 仅显示前 4000 行。"), "note")
        box.config(state="disabled")
        box.xview_moveto(0)
        box.yview_moveto(0)

    def toggle(self):
        if self.locked() or self.history or not self.active:
            return
        row = self.active
        def apply():
            self.update(tr("Updating stage", "正在更新暂存区"), lambda: self.repo.toggle(row, self.state),
                        tr("Unstaged. Your working file is unchanged.", "已取消暂存，工作文件保持原样。") if row.staged else tr("Staged. Type a message and commit locally when ready.", "已暂存该文件。填写说明后，可以提交到本地。"),
                        (row.path, not row.staged))
        if any(c.path == row.path and c.staged != row.staged for c in self.state.changes):
            action = tr("Unstage", "取消暂存") if row.staged else tr("Update stage", "更新暂存")
            d = self.dialog = Dialog(self.win, tr("Confirm ", "确认")+action, clean(row.path)+
                tr("\n\nThe working and staged versions differ. Continuing removes the previous staged version. Your working file stays unchanged.", "\n\n此文件的工作版本和暂存版本不同。继续操作会移除原有暂存版本，工作文件保持原样。"))
            def confirm():
                d.win.destroy()
                apply()
            d.show(tr("Confirm ", "确认")+action, confirm)
        else:
            apply()

    def identity(self, then=False):
        if self.locked():
            return
        d = self.dialog = Dialog(self.win, tr("Commit author", "提交署名"), tr("Your name and email appear in commit history and can become public after a push. They apply during this session only. Git settings stay unchanged.", "姓名和邮箱将写入提交历史，推送后他人可见。本次打开期间使用，不修改 Git 配置。"))
        d.field = d.input(tr("Name or nickname", "姓名或昵称"), self.author[0])
        d.email = d.input(tr("Email (you can use a private relay address)", "邮箱（可用托管平台提供的隐私邮箱）"), self.author[1])
        def accept():
            pair = d.field.get().strip(), d.email.get().strip()
            if not pair[0] or "@" not in pair[1] or any(c in "".join(pair) for c in "<>\r\n"):
                d.error.config(text=tr("Enter a valid name and email.", "请填写有效的姓名和邮箱。"))
                return
            self.author = pair
            self.by.config(text=short(pair[0], 11))
            d.win.destroy()
            if then:
                self.commit()
        d.show(tr("Use author and commit", "使用此署名并提交") if then else tr("Use author", "使用此署名"), accept, d.field)

    def commit(self):
        if self.locked() or self.history or not self.repo or not self.work.winfo_ismapped():
            return
        msg = self.message.get()
        if not self.state.staged:
            self.tell(tr("Stage the files to include first.", "请先暂存要保存的文件。"), True)
        elif not msg.strip():
            self.tell(tr("Enter a commit message, such as “Change the meeting time”.", "请先写一句提交说明，例如「更新行程时间」。"), True)
            self.message.focus_set()
        elif not all(self.author):
            self.identity(True)
        else:
            self.update(tr("Committing", "正在提交"), lambda: self.repo.commit(msg, self.state, self.author),
                        tr("Saved locally. Open History to see your commit.", "已提交到本地。点击「提交历史」查看记录。"), clear=True)

    def branch_dialog(self):
        if self.locked():
            return
        d = self.dialog = Dialog(self.win, tr("Manage branches", "管理分支"), tr("Switching updates working files. Commit all changes before creating or switching branches.", "切换会更新工作文件。请先提交全部改动，再切换到其他分支或创建新分支。"))
        label(d.body, tr("Local branch", "本地分支"), 10, bold=True).pack(fill="x", pady=(10, 6))
        line = frame(d.body)
        line.pack(fill="x")
        d.choice = ttk.Combobox(line, state="readonly", values=self.state.branches, font=(w.UI, 11))
        d.choice.set(self.state.branch)
        d.choice.pack(side="left", fill="x", expand=True)
        def switch(create=False):
            name = d.field.get().strip() if create else d.choice.get()
            if not name or (create and name in self.state.branches):
                d.error.config(text=tr("Select a branch or enter an unused name.", "请选择已有分支，或输入未使用的新名称。"))
                return
            if self.state.changes or not self.state.oid:
                d.error.config(text=tr("Commit your changes before managing branches.", "请先提交工作区的改动，再管理分支。"))
                return
            d.win.destroy()
            self.update(tr("Switching branches", "正在切换"), lambda: self.repo.switch(name, create), tr("Switched to ", "当前分支为 ")+name)
        d.switch = button(line, tr("Switch", "切换"), switch)
        d.switch.pack(side="right", padx=(10, 0))
        d.field = d.input(tr("New branch name (from the current version)", "新分支名称（从当前版本开始）"))
        d.show(tr("Create and switch", "创建并切换"), lambda: switch(True), d.field)

    def sync(self, action):
        def confirm(plan):
            pushing = action == "push"
            title = tr("Push", "推送") if pushing else tr("Pull", "拉取")
            hint = (tr("Send commits to the remote branch with the same name and set up tracking. Others may see the files and author details.", "将本地已提交的历史发送到远端同名分支，并设置跟踪关系。其他人可能看到文件与署名。")
                    if pushing else tr("Fetch the branch with the same name. Local files can advance only by a fast-forward. Divergent histories stop the operation.", "下载同名分支，仅允许快进更新本地工作文件。历史分叉时会停止。"))
            d = self.dialog = Dialog(self.win, tr("Confirm ", "确认")+title, hint + tr("\n\nRemote     ", "\n\n远端    ")+plan.remote+"\n"+plan.url+
                                     tr("\n\nBranch     ", "\n\n分支    ")+plan.branch+tr("\nLocal commit     ", "\n本地版本    ")+plan.oid[:12])
            def go():
                d.win.destroy()
                self.update(tr("Running ", "正在")+title, lambda: self.repo.sync(plan), title+tr(" complete. Check History.", "完成，请核对提交历史。"))
            self.tell(tr("Awaiting confirmation. Cancel to leave the remote untouched.", "等待确认。取消不会连接远端。"))
            d.show(tr("Confirm ", "确认")+title, go)
        self.job(tr("Checking synchronization target", "正在核对同步目标"), lambda: self.repo.plan(action), confirm)

    def help(self):
        if self.locked():
            return
        d = self.dialog = Dialog(self.win, "LXCommitPier   "+VERSION,
            tr("Independent open-source Git client. No affiliation with GitHub Desktop.\n\n", "独立开源 Git 客户端，与 GitHub Desktop 无隶属关系。\n\n") +
            tr("Start with Open practice project. These files are temporary.\n\n", "第一次使用可点「打开练习仓库」。文件位于系统临时目录，请勿用于长期保存。\n\n") +
            tr("Stage selects files for a commit. Unstage keeps the working copy. A file listed twice has changed since staging. Staging again updates its selected version.\n\n", "暂存相当于选中本次要保存的文件。取消暂存不会丢弃工作文件。若同一文件出现两次，说明暂存后又编辑过。再次暂存会用当前文件更新已选内容。\n\n") +
            tr("Commits are local. Review files and author details first. Keep secrets out of commits. Configure a remote and authentication in Git before Pull or Push. Resolve conflicts in another tool.\n\n", "提交只保存在本地。请先核对文件和署名，避免提交密码或私钥。拉取和推送需要可用的远端，认证交给系统 Git。出现冲突时请到原工具解决。\n\n") +
            tr("Select the repository name to return home. Ctrl+O opens, F5 refreshes, Space toggles staging, Ctrl+Enter commits, Esc closes dialogs.", "点仓库名称可返回首页。Ctrl+O 打开，F5 刷新，空格暂存或取消，Ctrl+回车提交，Esc 关闭对话框。"))
        d.show()

    def close(self):
        if self.busy:
            self.tell(tr("Wait for the current operation before closing.", "请等待当前操作结束后再关闭。"))
            return
        self.remember()
        if any(self.drafts.values()):
            d = self.dialog = Dialog(self.win, tr("Close workspace", "关闭工作台"), tr("Closing discards draft messages. Files and staged changes will remain.", "尚有未提交的说明草稿。关闭会清空草稿，文件与暂存内容会保留。"))
            d.show(tr("Discard drafts and close", "放弃说明并关闭"), self.win.destroy)
        else:
            self.win.destroy()
