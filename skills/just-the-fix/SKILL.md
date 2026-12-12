---
name: just-the-fix
description: Make the minimal change that does what was asked, without unrequested tests, docs, comments, type annotations, error handling or refactoring. Use for every bug fix or change request in an existing codebase. Based on "Don't Over-Engineer It" (arXiv:2612.04613), where this constraint cut over-engineering by 40% without hurting resolution.
---

# just-the-fix

Coding agents routinely write far more code than a task needs. In a study of
14 agents on SWE-bench Verified, patches 1 to 1.5 times the size of the
reference fix resolved most often (59.6%), against 34.8% for patches over 10
times. A short instruction to make the minimal change cut the excess by 40%.

## Procedure

1. Find the code the task needs and change only that. Do not touch files the
   task does not need.
2. Do not add tests, documentation, comments, type annotations, error
   handling, logging or refactoring unless the user asked for them. Do not
   rename, reformat or reorganise code you are not changing.
3. Run the existing tests to check your change (adding new ones is not part of
   the task unless asked).
4. Check your footprint: `python3 footprint.py` (next to this file) prints the
   lines and files changed by kind: source, tests, docs.
5. If something extra seems worth doing, say so in one line at the end instead
   of doing it.

## Example

```text
$ python3 footprint.py
Changed 5 lines in 2 files: source 2, tests 3, docs 0.
```

Nobody asked for a test, so remove `tests/...` and finish with 2 lines in 1 file.

## Validation

Done when the task works, the existing tests pass, and `footprint.py` shows no
tests or docs that nobody asked for.

## If something goes wrong

- The minimal fix does not work without a wider change: make the smallest
  wider change and say why in one line.
- `footprint.py` fails outside a git repository: skip it and list the files
  you changed instead.
