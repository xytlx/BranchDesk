"""Small native Tk controls, shared colors and dialog lifecycle."""
from .language import tr
import tkinter as tk
from tkinter import ttk, font

INK = "#1a273d"
MUTED = "#51647c"
DARK = "#101f36"
DEEP = "#192e4e"
PAPER = "#ffffff"
MIST = "#eff3f9"
TEAL = "#2358a5"
HOVER = "#133e7d"
PALE = "#dfedff"
LINE = "#d7e1ee"
ORANGE = "#91ebd4"
RUST = "#983f2c"
UI = "TkDefaultFont"
MONO = "TkFixedFont"


def setup(w):
    global UI, MONO, CJK
    names = set(font.families(w))
    UI = next((f for f in ("Microsoft YaHei UI", "Noto Sans CJK SC", "WenQuanYi Micro Hei",
                            "Source Han Sans CN") if f in names), "sans-serif")
    CJK = UI
    if "Segoe UI" in names:
        UI = tr("Segoe UI", CJK)
    MONO = next((f for f in ("Cascadia Mono", "Consolas", "DejaVu Sans Mono") if f in names), UI)
    w.option_add("*Font", (UI, 11))
    w.option_add("*TCombobox*Listbox.font", (UI, 11))
    style = ttk.Style(w)
    style.theme_use("clam")
    style.configure("Treeview", font=(UI, 11), background=PAPER, fieldbackground=PAPER,
                    foreground=INK, rowheight=36, borderwidth=0, lightcolor=PAPER, darkcolor=PAPER)
    style.map("Treeview", background=[("selected", PALE)], foreground=[("selected", HOVER)])
    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    style.configure("TCombobox", padding=6, arrowsize=16, bordercolor=LINE)
    style.map("TCombobox", fieldbackground=[("readonly", PAPER)])
    style.configure("TScrollbar", background=LINE, troughcolor=MIST, arrowsize=13, borderwidth=0,
                    arrowcolor=MUTED, lightcolor=LINE, darkcolor=LINE)
    style.configure("Horizontal.TProgressbar", background=TEAL, troughcolor=PALE, borderwidth=0)


def frame(parent, bg=PAPER, **kw):
    return tk.Frame(parent, bg=bg, **kw)


def rule(parent):
    frame(parent, LINE, height=1).pack(fill="x")


def label(parent, text="", size=11, color=INK, bold=False, **kw):
    return tk.Label(parent, text=text, font=(UI, size, "bold" if bold else "normal"), fg=color,
                    bg=kw.pop("bg", parent["bg"]), anchor="w", justify="left", bd=0,
                    padx=0, pady=0, **kw)


def button(parent, title, command, kind="soft", *, x=14, y=8, size=10):
    bg, fg, over = {
        "soft": (MIST, INK, "#e3eaf5"), "main": (TEAL, PAPER, HOVER),
        "nav": (DEEP, PAPER, "#2d4877"), "light": (PALE, HOVER, "#c5dcfc"),
        "plain": (PAPER, MUTED, MIST), "sun": (ORANGE, DARK, "#c4f7e8")
    }[kind]
    b = tk.Button(parent, text=title, command=command, cursor="hand2", font=(UI, size, "bold"),
                  relief="flat", overrelief="flat", bd=0, padx=x, pady=y, bg=bg, fg=fg, takefocus=1,
                  activebackground=over, activeforeground=fg, disabledforeground="#849698",
                  highlightthickness=1, highlightbackground=bg, highlightcolor="#c06b22")
    b.base = bg
    b.over = over
    b.bind("<Enter>", lambda e: b.config(bg=b.over) if b["state"] == "normal" else None)
    b.bind("<Leave>", lambda e: b.config(bg=b.base))
    b.bind("<Return>", lambda e: b.invoke())
    b.bind("<FocusIn>", lambda e: b.config(relief="solid", bd=1, padx=x-1, pady=y-1))
    b.bind("<FocusOut>", lambda e: b.config(relief="flat", bd=0, padx=x, pady=y))
    return b


def entry(parent):
    return tk.Entry(parent, bg=PAPER, fg=INK, insertbackground=TEAL, selectbackground=TEAL,
                    highlightthickness=1, highlightbackground="#a1b2cc", highlightcolor=TEAL,
                    bd=6, relief="flat", font=(UI, 11))


def short(s, count=24):
    return s if len(s) <= count else s[:count//2]+"…"+s[-count//2:]


def clean(s):
    return s.encode("utf-8", "backslashreplace").decode().replace("\n", "↵").replace("\t", "⇥").replace("\r", "")


class Dialog:
    def __init__(self, root, title, description):
        win = self.win = tk.Toplevel(root, bg=PAPER)
        win.withdraw()
        win.transient(root)
        win.title("LXCommitPier  ·  "+title)
        win.resizable(False, False)
        win.bind("<Escape>", lambda e: win.destroy())
        self.body = frame(win)
        self.body.pack(fill="both", padx=28, pady=(24, 8))
        label(self.body, title, 16, bold=True).pack(fill="x")
        label(self.body, description, color=MUTED, wraplength=460).pack(fill="x", pady=(10, 8))
        self.error = label(win, color=RUST, wraplength=460)
        self.error.pack(fill="x", padx=28)
        self.bar = frame(win)
        self.bar.pack(fill="x", padx=28, pady=(10, 24))

    def input(self, caption, value=""):
        label(self.body, caption, 10, bold=True).pack(fill="x", pady=(10, 6))
        box = entry(self.body)
        box.insert(0, value)
        box.pack(fill="x")
        return box

    def show(self, action=None, command=None, focus=None):
        action = action or tr("Got it", "知道了")
        self.primary = button(self.bar, action, command or self.win.destroy, "main")
        self.primary.pack(side="right")
        if command:
            self.cancel = button(self.bar, tr("Cancel", "取消"), self.win.destroy)
            self.cancel.pack(side="right", padx=10)
        win = self.win
        root = win.master
        win.update_idletasks()
        w = max(510, win.winfo_reqwidth())
        h = win.winfo_reqheight()
        x = max(0, root.winfo_rootx() + (root.winfo_width()-w)//2)
        y = max(0, root.winfo_rooty() + (root.winfo_height()-h)//2)
        win.geometry(f"{w}x{h}+{x}+{y}")
        win.deiconify()
        win.grab_set()
        (focus or (self.cancel if command else self.primary)).focus_set()
