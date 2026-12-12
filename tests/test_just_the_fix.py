"""Offline tests for the hook and footprint."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hooks"))
sys.path.insert(0, os.path.join(HERE, "..", "skills", "just-the-fix"))
import footprint as fp  # noqa: E402
import minimal_change as mc  # noqa: E402

HOOK = os.path.join(HERE, "..", "hooks", "minimal_change.py")


class HookTest(unittest.TestCase):
    def tearDown(self):
        os.environ.pop("JUST_THE_FIX_DISABLE", None)

    def test_adds_context_at_session_start(self):
        p = subprocess.run([sys.executable, HOOK], input=json.dumps({"hook_event_name": "SessionStart"}),
                           capture_output=True, text=True)
        out = json.loads(p.stdout)["hookSpecificOutput"]
        self.assertEqual(out["hookEventName"], "SessionStart")
        self.assertIn("minimal change", out["additionalContext"])
        self.assertIn("Do not add tests", out["additionalContext"])

    def test_disable(self):
        os.environ["JUST_THE_FIX_DISABLE"] = "1"
        self.assertIsNone(mc.output({}))

    def test_fails_open(self):
        p = subprocess.run([sys.executable, HOOK], input="not json", capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout), (0, ""))


class FootprintTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        g = lambda *a: subprocess.run(["git", "-C", self.d] + list(a), check=True, capture_output=True)  # noqa: E731
        g("init", "-q")
        g("config", "user.email", "t@t")
        g("config", "user.name", "t")
        os.makedirs(os.path.join(self.d, "src"))
        with open(os.path.join(self.d, "src", "app.py"), "w") as f:
            f.write("def f():\n    return 1\n")
        g("add", ".")
        g("commit", "-qm", "init")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def test_kinds(self):
        self.assertEqual(fp.kind("src/app.py"), "source")
        self.assertEqual(fp.kind("tests/test_app.py"), "tests")
        self.assertEqual(fp.kind("pkg/app_test.go"), "tests")
        self.assertEqual(fp.kind("web/a.spec.ts"), "tests")
        self.assertEqual(fp.kind("README.md"), "docs")

    def test_working_tree_with_new_test_file(self):
        with open(os.path.join(self.d, "src", "app.py"), "w") as f:
            f.write("def f():\n    return 2\n")
        os.makedirs(os.path.join(self.d, "tests"))
        with open(os.path.join(self.d, "tests", "test_app.py"), "w") as f:
            f.write("from app import f\n\ndef test_f():\n    assert f() == 2\n")
        s = fp.summary(fp.numstat_from_git(self.d, "HEAD"))
        self.assertEqual(s["by_kind"]["source"]["lines"], 2)
        self.assertEqual(s["by_kind"]["tests"]["lines"], 4)

    def test_score_against_patch(self):
        ref = fp.numstat_from_patch("--- a/src/app.py\n+++ b/src/app.py\n@@ -1,2 +1,2 @@\n def f():\n-    return 1\n+    return 2\n")
        self.assertEqual(ref, {"src/app.py": 2})
        s = fp.score({"src/app.py": 2, "tests/test_app.py": 10}, ref)
        self.assertEqual(s["oes"], 6.0)
        self.assertEqual(s["oes_without_tests"], 1.0)
        self.assertEqual(s["zone"], "over")
        self.assertEqual(s["extra_files"], ["tests/test_app.py"])
        self.assertEqual(fp.score({"src/app.py": 3}, ref)["zone"], "goldilocks (1-1.5x)")


if __name__ == "__main__":
    unittest.main()
