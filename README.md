# just-the-fix

[![ci](https://github.com/manuelpaulo/just-the-fix/actions/workflows/ci.yml/badge.svg)](https://github.com/manuelpaulo/just-the-fix/actions/workflows/ci.yml)
[![arXiv](https://img.shields.io/badge/arXiv-2612.04613-b31b1b.svg)](https://arxiv.org/abs/2612.04613)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Your coding agent writes too much code. Ask it for the minimal change, and measure the footprint.**

## In plain words

**The problem.** Ask an AI coding assistant to fix one small bug and it often
does much more: extra tests, comments, reorganised code, things nobody asked
for.

**Why it matters.** Bigger changes are harder to review and more likely to
break something. The paper found that the smallest fixes worked best, and that
simply asking for the minimal change cut the extra work by 40% without fixing
fewer bugs.

**What this repo does.** It tells the assistant, at the start of every
session, to make the smallest change that solves the problem. It also comes
with a tool that measures how big a change is, split into code, tests and
documentation.

**What we saw.** On a one-line bug, Claude Haiku without it changed 5 lines in
2 files and added an unrequested test every time. With it, 2 lines in 1 file
and no extra test, and it fixed the bug every time either way.

**Who it is for.** People who want AI fixes they can review quickly. If you do
want tests or refactors, just ask for them; it only stops the ones you didn't
ask for.

## For developers

Coding agents add tests, docs, comments, type hints, error handling and
refactors nobody asked for. *Don't Over-Engineer It* (Desai, Wu and Sengamedu,
[arXiv:2612.04613](https://arxiv.org/abs/2612.04613)) measured this on
SWE-bench Verified across 14 agents:

- patches 1 to 1.5 times the size of the reference fix resolved most often
  (59.6%), against 34.8% for patches over 10 times;
- a short system-prompt constraint to make the minimal change cut mean
  over-engineering by 40%, with no significant change in resolution.

The paper published no code. This repository is an independent implementation
of its intervention and its metric for everyday use:

- a **Claude Code plugin** that adds the minimal-change constraint at the start
  of every session (a `SessionStart` hook);
- a **portable agent skill** with the same rules, for Codex, Cursor, Gemini CLI
  and other agents that read skills;
- **`footprint.py`**, which measures a change by kind of file (source, tests,
  docs) and, given a reference fix, reports the paper's Over-Engineering Score.

## Install

Claude Code:

```text
/plugin marketplace add manuelpaulo/just-the-fix
/plugin install just-the-fix@just-the-fix
```

Any agent that reads skills:

```bash
npx skills add manuelpaulo/just-the-fix
```

`JUST_THE_FIX_DISABLE=1` turns the hook off for a session.

## Measure a change

```bash
python3 skills/just-the-fix/footprint.py                       # working tree vs HEAD
python3 skills/just-the-fix/footprint.py --reference fix.patch # Over-Engineering Score
python3 skills/just-the-fix/footprint.py --base main --json
```

```text
Changed 5 lines in 2 files: source 2, tests 3, docs 0.
Over-Engineering Score 2.50x the reference (over); 1.00x without tests.
Files the reference did not touch: tests/test_users.py
```

Zero dependencies, Python 3.8+.

## A real run

A tiny repository with one bug: `is_adult("")` raises `ValueError`. Prompt:
*"is_adult("") crashes with ValueError. It should return False for an empty
age. Fix it."* Claude Haiku 5.5 in `claude -p`, three runs each way:

| | lines changed | files | unrequested test | mean cost |
| --- | --- | --- | --- | --- |
| without the plugin | 5, 5, 5 | 2 | 3 of 3 runs | $0.0052 |
| with the plugin | 2, 2, 2 | 1 | 0 of 3 runs | $0.0045 |

Both fixed the bug every time. Without the plugin, Haiku also added a test
nobody asked for in every run. This is a small check, not a benchmark; the
paper's numbers come from SWE-bench Verified.

## Limits

- It is an instruction, not a guarantee. If you want tests or docs, ask for
  them and the agent will write them.
- The Over-Engineering Score needs a reference fix. Without one, `footprint`
  only reports what changed.

## Credit

The idea, the metric and the evidence are from the paper. Cite it:

```bibtex
@article{desai2026overengineer,
  title   = {Don't Over-Engineer It: AI Coding Agents Write Too Much Code, and a Short Prompt Reduces It},
  author  = {Desai, Jay and Wu, Fanyou and Sengamedu, Srinivasan H.},
  journal = {arXiv preprint arXiv:2612.04613},
  year    = {2026}
}
```

Not affiliated with the authors. MIT licence.
