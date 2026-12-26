"""Drive actual Tk widgets, event loop and Git. Requires a display."""
import gc
import os
import time
import weakref
import tkinter as tk
import unittest
import lxcommitpier as bd
from tests.support import Sandbox


@unittest.skipUnless(os.name == "nt" or os.environ.get("DISPLAY"), "needs graphical desktop")
class DesktopTests(Sandbox):
    def setUp(self):
        super().setUp()
        self.assertTrue(hasattr(bd, "launch"), "缺少桌面入口")
        self.window = tk.Tk()
        self.addCleanup(self.dispose)
        self.errors = []
        self.window.report_callback_exception = lambda t, e, tb: self.errors.append(e)
        self.ui = bd.launch(self.window)
        self.window.geometry("920x620")
        self.window.update()
        if not self._testMethodName.startswith(("test_switch_", "test_language_", "test_closed_")):
            self.ui.zh.invoke()
            self.window.update()

    def dispose(self):
        # Tcl images and variables must be released by the thread that owns Tcl.
        if hasattr(self, "ui"):
            self.ui.join_worker()
            del self.ui
        self.window.destroy()
        del self.window
        gc.collect()

    def wait(self, condition=lambda: True):
        until = time.monotonic()+90
        while True:
            self.window.update()
            if self.errors:
                raise self.errors[0]
            if not self.ui.busy and condition():
                break
            if time.monotonic() > until:
                self.fail(self.ui.notice.get())
            time.sleep(.02)

    def press(self, button):
        self.assertTrue(button.winfo_viewable(), str(button))
        self.assertGreater(button.winfo_width(), 24)
        self.assertNotEqual(str(button["state"]), "disabled")
        button.invoke()
        self.wait()

    def test_closed_window_drops_tk_resources_before_next_worker(self):
        refs = [weakref.ref(obj) for obj in (self.ui.notice, self.ui.icon, self.window)]
        self.doCleanups()
        self.assertFalse(any(ref() is not None for ref in refs))

    def test_first_session_and_history(self):
        ui = self.ui
        self.press(ui.practice)
        self.assertEqual(self.window.focus_lastfor(), ui.tree)
        self.assertEqual(len(ui.state.changes), 2)
        self.assertIn("+星期六", ui.preview.get("1.0", "end"))
        self.press(ui.stage)
        self.assertTrue(ui.state.staged)
        self.press(ui.stage)
        self.assertFalse(ui.state.staged)
        self.press(ui.stage)
        ui.message.insert(0, "调整出发时间")
        self.press(ui.save)
        repo = ui.repo
        self.assertEqual(self.git("log", "-1", "--format=%s", cwd=repo.root), "调整出发时间")
        self.assertEqual(len(ui.state.changes), 1)
        self.press(ui.history_tab)
        self.assertIn("调整出发时间", ui.preview.get("1.0", "end"))
        self.press(ui.change_tab)
        self.press(ui.stage)
        ui.message.insert(0, "清单")
        self.press(ui.save)
        self.assertFalse(ui.state.changes)
        self.press(ui.branches)
        ui.dialog.field.insert(0, "新行程")
        self.press(ui.dialog.primary)
        self.assertEqual(ui.state.branch, "新行程")
        self.press(ui.branches)
        ui.dialog.choice.set("main")
        self.press(ui.dialog.switch)
        self.assertEqual(ui.state.branch, "main")

    def test_cancel_push_then_retry(self):
        self.seed()
        bare = self.base/"local.git"
        self.git("init", "--bare", bare)
        self.git("remote", "add", "origin", bare)
        ui = self.ui
        ui.open_folder(self.root)
        self.wait()
        self.press(ui.push)
        self.press(ui.dialog.cancel)
        self.assertFalse(self.git("branch", cwd=bare))
        self.press(ui.push)
        self.press(ui.dialog.primary)
        self.assertEqual(self.git("rev-parse", "main", cwd=bare), ui.state.oid)
        self.press(ui.pull)
        self.press(ui.dialog.primary)
        self.assertIn("拉取", ui.notice.get())

    def test_cancel_replacing_partially_staged_file(self):
        self.seed()
        self.write("plan.txt", "index")
        self.git("add", "plan.txt")
        self.write("plan.txt", "working")
        ui = self.ui
        ui.open_folder(self.root)
        self.wait()
        self.press(ui.stage)
        self.assertEqual(self.git("show", ":plan.txt"), "index")
        self.press(ui.dialog.cancel)
        self.assertEqual(self.git("show", ":plan.txt"), "index")
        self.press(ui.stage)
        self.press(ui.dialog.primary)
        self.assertEqual(self.git("show", ":plan.txt"), "working")

    def test_new_repository_identity_and_error_recovery(self):
        ui = self.ui
        ui.open_folder(self.root)
        self.wait()
        self.assertIsNone(ui.repo)
        self.assertIn("Git", ui.notice.get())
        ui.create_folder(self.root)
        self.wait()
        self.write("test", "ok")
        if self.window.focus_get() is not None:
            self.window.event_generate("<F5>")
        else:
            # Background sessions and bare Xvfb may not deliver keyboard events.
            ui.reload.invoke()
        self.wait()
        self.press(ui.stage)
        ui.message.insert(0, "第一次")
        self.press(ui.save)
        ui.dialog.field.insert(0, "Ada")
        ui.dialog.email.insert(0, "ada@example.invalid")
        self.press(ui.dialog.primary)
        self.assertEqual(self.git("log", "-1", "--format=%ae"), "ada@example.invalid")
        self.assertFalse(ui.state.changes)

    def test_switch_does_not_change_repository_or_draft(self):
        from lxcommitpier import language
        ui = self.ui
        self.assertIn("Git workspace", self.window.title())
        self.assertEqual(language.active(), "en")
        self.assertIn("Open", ui.local.cget("text"))
        self.press(ui.practice)
        self.assertIn("Saturday", ui.preview.get("1.0", "end"))
        self.press(ui.stage)
        ui.message.insert(0, "旅行 · draft")
        before = self.git("status", "--porcelain", cwd=ui.repo.root)
        index = self.git("write-tree", cwd=ui.repo.root)
        self.press(ui.zh)
        self.assertIn("练习", self.window.title())
        self.assertEqual(ui.message.get(), "旅行 · draft")
        self.assertTrue(ui.state.staged)
        self.assertEqual(before, self.git("status", "--porcelain", cwd=ui.repo.root))
        self.assertEqual(index, self.git("write-tree", cwd=ui.repo.root))
        self.assertEqual(language.preference().read_text(encoding="utf8"), "zh-CN")
        self.press(ui.history_tab)
        self.assertIn("weekend", ui.preview.get("1.0", "end").lower())
        self.press(ui.en)
        self.assertTrue(ui.history)
        self.assertEqual(language.active(), "en")
        self.assertIn("History", ui.history_tab.cget("text"))
        self.press(ui.change_tab)
        self.assertEqual(ui.message.get(), "旅行 · draft")
        self.press(ui.save)
        self.assertEqual(self.git("log", "-1", "--format=%s", cwd=ui.repo.root), "旅行 · draft")
        self.press(ui.project)
        self.press(ui.zh)
        self.assertTrue(ui.resume.winfo_viewable())
        self.press(ui.resume)
        self.assertIn("练习", self.window.title())

    def test_language_default_persistence_and_read_only_path(self):
        from lxcommitpier import language
        self.assertEqual(language.active(), "en")
        self.press(self.ui.zh)
        language.use("en", save=False)
        self.assertEqual(language.active(), "en")
        language.load()
        self.assertEqual(language.active(), "zh-CN")
        language.preference().write_text("es", encoding="utf8")
        language.load()
        self.assertEqual(language.active(), "en")
        from unittest.mock import patch
        with patch.object(language, "preference", return_value=self.base/"absent.json"/"nested"):
            (self.base/"absent.json").write_text("-", encoding="utf8")
            self.press(self.ui.zh)
            self.assertEqual(language.active(), "zh-CN")
            self.assertIn("本次", self.ui.notice.get())
