---
name: just-the-fix
description: Make the minimal change that does what was asked, without unrequested tests, docs, comments, type annotations, error handling or refactoring. Use for every bug fix or change request in an existing codebase. Based on "Don't Over-Engineer It" (arXiv:2612.04613), where this constraint cut over-engineering by 40% without hurting resolution.
---

# just-the-fix

Coding agents routinely write far more code than a task needs. In a study of
14 agents on SWE-bench Verified, patches 1 to 1.5 times the size of the
reference fix resolved most often (59.6%), against 34.8% for patches over 10
times. A short instruction to make the minimal change cut the excess by 40%.

## Rules

- Change only the code needed for the task. Do not touch files the task does not need.
- Do not add tests, documentation, comments, type annotations, error handling,
  logging or refactoring unless the user asked for them.
- Do not rename, reformat or reorganise code you are not changing.
- If you think something extra is worth doing, say so in one line at the end
  instead of doing it.
- Running existing tests to check your change is fine; adding new ones is not,
  unless asked.

## Check your footprint

`footprint.py` (next to this file) measures the change against `HEAD`:

```bash
python3 footprint.py            # lines and files by kind: source, tests, docs
```

If tests or docs show up and nobody asked for them, remove them before you
finish.
