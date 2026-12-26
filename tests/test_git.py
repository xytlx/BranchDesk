from pathlib import Path
import os
import lxcommitpier as bd
from tests.support import Sandbox

AUTHOR = ("样例", "author@example.invalid")


class GitTests(Sandbox):
    def setUp(self):
        super().setUp()
        from lxcommitpier import language
        language.use("zh-CN", save=False)
        self.addCleanup(language.use, "en", save=False)
        self.assertTrue(hasattr(bd, "Repo"), "缺少仓库入口")

    def test_empty_directory_and_nested_selection(self):
        with self.assertRaises(bd.Problem):
            bd.Repo.open(self.root)
        repo = bd.Repo.init(self.root)
        state = repo.state()
        self.assertEqual((state.branch, state.oid, state.changes), ("main", "", []))
        sub = self.root / "子文件夹"
        sub.mkdir()
        self.assertEqual(bd.Repo.open(sub).root, self.root)
        with self.assertRaises(bd.Problem):
            bd.Repo.init(self.root)

    def test_first_commit_and_unstage_leave_worktree_intact(self):
        repo = bd.Repo.init(self.root)
        name = "-笔记 [1] & a.txt"
        self.write(name, "第一行\n")
        self.write("-笔记 1 & a.txt", "未选\n")
        row = next(c for c in repo.state().changes if c.path == name)
        self.assertIn("第一行", repo.diff(row))
        repo.toggle(row)
        self.assertEqual(self.git("ls-files", "-z"), name + "\0")
        staged = next(c for c in repo.state().changes if c.staged)
        repo.toggle(staged)
        self.assertEqual(self.git("ls-files"), "")
        self.assertEqual((self.root/name).read_bytes(), "第一行\n".encode())
        repo.toggle(row)
        state = repo.state()
        with self.assertRaises(bd.Problem):
            repo.commit("   ", state, AUTHOR)
        repo.commit("添加笔记", state, AUTHOR)
        self.assertEqual(self.git("log", "-1", "--format=%s %an"), "添加笔记 样例")
        self.assertEqual(self.git("config", "--local", "--get", "user.email", check=False), "")
        self.assertEqual(len(repo.state().changes), 1)
        self.assertIn("第一行", repo.show(repo.history()[0].oid))

    def test_staged_and_worktree_views_are_distinct(self):
        self.seed()
        repo = bd.Repo.open(self.root)
        self.write("plan.txt", "index\n")
        self.git("add", ".")
        self.write("plan.txt", "working\n")
        rows = repo.state().changes
        self.assertEqual(len(rows), 2)
        for row in rows:
            patch = repo.diff(row)
            self.assertIn("+index" if row.staged else "+working", patch)
            self.assertIn("-first" if row.staged else "-index", patch)
        repo.toggle(next(r for r in rows if r.staged))
        self.assertEqual(self.git("show", ":plan.txt"), "first")
        self.assertEqual((self.root/"plan.txt").read_bytes(), b"working\n")

    def test_changed_index_blocks_unreviewed_commit_even_for_same_path(self):
        self.seed()
        repo = bd.Repo.open(self.root)
        self.write("plan.txt", "v2")
        self.git("add", ".")
        old = repo.state()
        self.write("plan.txt", "v3")
        self.git("add", ".")
        with self.assertRaisesRegex(bd.Problem, "刷新"):
            repo.commit("过时选择", old, AUTHOR)
        self.assertEqual(self.git("rev-list", "--count", "HEAD"), "1")

    def test_delete_and_rename(self):
        self.seed()
        repo = bd.Repo.open(self.root)
        self.git("mv", "plan.txt", "新名.txt")
        row, = repo.state().changes
        self.assertEqual(row.old, "plan.txt")
        self.assertIn("plan.txt", repo.diff(row))
        repo.toggle(row)
        self.assertEqual(self.git("diff", "--cached"), "")
        deleted = next(c for c in repo.state().changes if c.code == "D")
        repo.toggle(deleted)
        self.assertIn("plan.txt", self.git("diff", "--cached", "--name-only"))

    def test_binary_and_large_preview(self):
        repo = bd.Repo.init(self.root)
        (self.root/"raw").write_bytes(b"\0\xff")
        self.write("long", "z"*900000)
        rows = {r.path:r for r in repo.state().changes}
        self.assertIn("二进制", repo.diff(rows["raw"]))
        self.assertLess(len(repo.diff(rows["long"])), 250000)

    def test_branch_guard_and_detached_recovery(self):
        self.seed()
        repo = bd.Repo.open(self.root)
        for bad in ["-b", "a b", "@{-1}", "../test"]:
            with self.assertRaises(bd.Problem):
                repo.switch(bad, create=True)
        repo.switch("topic/文稿", create=True)
        self.assertIn("topic/文稿", repo.state().branches)
        self.write("plan.txt", "draft")
        with self.assertRaises(bd.Problem):
            repo.switch("main")
        self.assertEqual(repo.state().branch, "topic/文稿")
        self.git("add", ".")
        repo.commit("草稿", repo.state(), AUTHOR)
        repo.switch("main")
        self.git("checkout", "--detach")
        self.assertFalse(repo.state().branch)
        repo.switch("safe", create=True)
        self.assertEqual(repo.state().branch, "safe")

    def test_ignored_file_not_overwritten_on_switch(self):
        self.seed()
        repo = bd.Repo.open(self.root)
        self.git("switch", "-c", "other")
        self.write("notes", "branch")
        self.git("add", ".")
        self.git("commit", "-m", "other")
        self.git("switch", "main")
        (self.root/".git/info/exclude").write_bytes(b"notes\n")
        self.write("notes", "private")
        with self.assertRaises(bd.Problem):
            repo.switch("other")
        self.assertEqual((self.root/"notes").read_bytes(), b"private")

    def test_merge_conflict_blocks_changes(self):
        self.seed()
        repo = bd.Repo.open(self.root)
        self.git("switch", "-c", "other")
        self.write("plan.txt", "other")
        self.git("commit", "-am", "other")
        self.git("switch", "main")
        self.write("plan.txt", "main")
        self.git("commit", "-am", "main")
        self.git("merge", "other", check=False)
        state = repo.state()
        self.assertIn("冲突", state.block)
        with self.assertRaises(bd.Problem):
            repo.toggle(state.changes[0])
        with self.assertRaises(bd.Problem):
            repo.commit("不应提交", state, AUTHOR)
        self.assertIn("<<<<<<<", (self.root/"plan.txt").read_text())

    def test_clone_push_pull_fast_forward_and_divergence(self):
        self.seed()
        bare = self.base/"远端.git"
        self.git("clone", "--bare", self.root, bare)
        a, b = [bd.Repo.clone(str(bare), self.base/n) for n in ["a", "b"]]
        def advance(repo, msg):
            (repo.root/"plan.txt").write_bytes(msg.encode())
            repo.toggle(repo.state().changes[0])
            repo.commit(msg, repo.state(), AUTHOR)
        advance(a, "v2")
        a.sync(a.plan("push"))
        b.sync(b.plan("pull"))
        self.assertEqual((b.root/"plan.txt").read_bytes(), b"v2")
        advance(a, "v3")
        advance(b, "local")
        a.sync(a.plan("push"))
        with self.assertRaises(bd.Problem):
            b.sync(b.plan("pull"))
        with self.assertRaises(bd.Problem):
            b.sync(b.plan("push"))
        self.assertEqual(self.git("log", "-1", "--format=%s", cwd=bare), "v3")
        self.assertEqual((b.root/"plan.txt").read_bytes(), b"local")
        b.switch("feature", create=True)
        b.sync(b.plan("push"))
        self.assertEqual(self.git("rev-parse", "feature", cwd=bare), b.state().oid)

    def test_cannot_redirect_confirmed_push_or_send_to_multiple_urls(self):
        self.seed()
        repo = bd.Repo.open(self.root)
        bare = self.base/"remote.git"
        self.git("init", "--bare", bare)
        self.git("remote", "add", "origin", bare)
        plan = repo.plan("push")
        self.git("remote", "set-url", "origin", self.base/"unexpected")
        with self.assertRaisesRegex(bd.Problem, "确认"):
            repo.sync(plan)
        self.git("remote", "set-url", "--add", "origin", bare)
        with self.assertRaises(bd.Problem):
            repo.plan("push")
        self.assertFalse(self.git("branch", cwd=bare))

    def test_credentials_and_unsafe_transports_rejected(self):
        for src in ["https://user:SECRET@host/a", "ext::bad", "--upload-pack=x",
                    "https://host/x?token=SECRET", "ssh://user:SECRET@host/a"]:
            with self.assertRaises(bd.Problem) as caught:
                bd.Repo.clone(src, self.base/"out")
            self.assertNotIn("SECRET", str(caught.exception))
        self.assertFalse((self.base/"out").exists())

    def test_demo_uses_only_temp_and_sample_identity(self):
        repo = bd.demo()
        self.assertEqual(repo.root.parent, self.base)
        self.assertTrue(repo.state().changes)
        self.assertGreaterEqual(len(repo.state().branches), 2)
        self.assertTrue(repo.identity()[1].endswith(".invalid"))
        self.assertFalse(list(self.root.iterdir()))

    def test_no_git_dir_inheritance(self):
        self.seed()
        os.environ["GIT_DIR"] = str(self.root/".git")
        with self.assertRaises(bd.Problem):
            bd.Repo.open(self.base)

    def test_nested_repository_cannot_fall_back_to_parent(self):
        self.seed()
        child = bd.Repo.init(self.root/"nested")
        (child.root/".git").rename(child.root/".moved")
        with self.assertRaises(bd.Problem):
            child.state()

    def test_old_branch_cannot_receive_a_new_stage_operation(self):
        self.seed()
        repo = bd.Repo.open(self.root)
        self.write("plan.txt", "draft")
        state = repo.state()
        self.git("switch", "-c", "new")
        with self.assertRaises(bd.Problem):
            repo.toggle(state.changes[0], state)
