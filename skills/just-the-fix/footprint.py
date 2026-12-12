#!/usr/bin/env python3
"""footprint: how much did the agent change, and how much of it was asked for?

Measures a change (the working tree against a git ref) by kind of file:
source, tests, docs. Given the reference fix (a ref or a .patch file), it also
reports the Over-Engineering Score of Desai, Wu and Sengamedu
(arXiv:2612.04613): the agent's changed lines divided by the reference's, and
the files it touched that the reference did not. In the paper, patches 1 to
1.5 times the reference size resolved most often.

  footprint.py                       # working tree vs HEAD
  footprint.py --base main           # vs another ref
  footprint.py --reference fix.patch # with the score
  footprint.py --json

Zero dependencies. Python 3.8+.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

DOC_EXT = {".md", ".rst", ".txt", ".adoc"}


def kind(path: str) -> str:
    p = path.lower()
    name = os.path.basename(p)
    if re.search(r"(^|/)(tests?|spec|__tests__)/", p) or re.match(r"(test_.*|.*_test\.\w+|.*\.(test|spec)\.\w+)$", name):
        return "tests"
    if os.path.splitext(p)[1] in DOC_EXT or p.startswith("docs/") or "/docs/" in p:
        return "docs"
    return "source"


def git(cwd: str, *args: str) -> str:
    return subprocess.run(["git", "-C", cwd] + list(args), capture_output=True, text=True, check=True).stdout


def numstat_from_git(cwd: str, base: str) -> dict:
    files = {}
    for line in git(cwd, "diff", "--numstat", base).splitlines():
        a, d, path = line.split("\t", 2)
        files[path] = (0 if a == "-" else int(a)) + (0 if d == "-" else int(d))
    for path in git(cwd, "ls-files", "--others", "--exclude-standard").splitlines():
        if "__pycache__/" in path or path.endswith((".pyc", ".pyo", ".class", ".o")):
            continue
        try:
            with open(os.path.join(cwd, path), encoding="utf-8", errors="replace") as f:
                files[path] = sum(1 for _ in f)
        except OSError:
            continue
    return files


def numstat_from_patch(text: str) -> dict:
    files, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"\+\+\+ b/(.+)", line)
        if m:
            cur = m.group(1)
            files.setdefault(cur, 0)
        elif line.startswith("--- "):
            continue
        elif cur and (line.startswith("+") or line.startswith("-")):
            files[cur] += 1
    return files


def summary(files: dict) -> dict:
    out = {"files": len(files), "lines": sum(files.values()), "by_kind": {}}
    for k in ("source", "tests", "docs"):
        sel = {p: n for p, n in files.items() if kind(p) == k}
        out["by_kind"][k] = {"files": len(sel), "lines": sum(sel.values())}
    return out


def score(agent: dict, reference: dict) -> dict:
    ref_lines = sum(reference.values()) or 1
    extra_files = sorted(set(agent) - set(reference))
    oes = round(sum(agent.values()) / ref_lines, 2)
    zone = "under" if oes < 1 else "goldilocks (1-1.5x)" if oes <= 1.5 else "over" if oes <= 10 else "far over (>10x)"
    return {"oes": oes, "zone": zone, "extra_files": extra_files,
            "oes_without_tests": round(sum(n for p, n in agent.items() if kind(p) != "tests") / ref_lines, 2)}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="footprint", description=__doc__.split("\n")[0])
    p.add_argument("--base", default="HEAD")
    p.add_argument("--reference", help="reference fix: a git ref (diffed against --base) or a .patch file")
    p.add_argument("--repo", default=".")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    try:
        agent = numstat_from_git(a.repo, a.base)
    except subprocess.CalledProcessError as e:
        print("footprint: git failed: %s" % (e.stderr or e).strip(), file=sys.stderr)
        return 2
    res = {"change": summary(agent)}
    if a.reference:
        if os.path.isfile(a.reference):
            with open(a.reference, encoding="utf-8", errors="replace") as f:
                ref = numstat_from_patch(f.read())
        else:
            ref = {}
            for line in git(a.repo, "diff", "--numstat", a.base, a.reference).splitlines():
                x, y, path = line.split("\t", 2)
                ref[path] = (0 if x == "-" else int(x)) + (0 if y == "-" else int(y))
        res["reference"] = summary(ref)
        res["score"] = score(agent, ref)
    if a.json:
        print(json.dumps(res, indent=2))
        return 0
    c = res["change"]
    print("Changed %d lines in %d files: source %d, tests %d, docs %d." % (
        c["lines"], c["files"], c["by_kind"]["source"]["lines"], c["by_kind"]["tests"]["lines"], c["by_kind"]["docs"]["lines"]))
    if "score" in res:
        s = res["score"]
        print("Over-Engineering Score %.2fx the reference (%s); %.2fx without tests." % (s["oes"], s["zone"], s["oes_without_tests"]))
        if s["extra_files"]:
            print("Files the reference did not touch: " + ", ".join(s["extra_files"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
