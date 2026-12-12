#!/usr/bin/env python3
"""just-the-fix: a SessionStart hook that asks the agent for the minimal change.

Implements the system-prompt constraint from Desai, Wu and Sengamedu, "Don't
Over-Engineer It: AI Coding Agents Write Too Much Code, and a Short Prompt
Reduces It" (arXiv:2612.04613). In the paper, a short constraint like this cut
mean patch over-engineering by 40% across 14 models, without a significant
change in resolution. The wording below is ours; the paper's idea is the same.

JUST_THE_FIX_DISABLE=1 turns it off. Fails open: on any error, prints nothing.
"""
import json
import os
import sys

CONSTRAINT = """Make the minimal change that does what was asked.
- Change only the code needed for the task. Do not touch files the task does not need.
- Do not add tests, documentation, comments, type annotations, error handling, logging or refactoring unless the user asked for them.
- Do not rename, reformat or reorganise code you are not changing.
- If you think something extra is worth doing, say so in one line at the end instead of doing it.
Running existing tests to check your change is fine; adding new ones is not, unless asked."""


def output(event: dict):
    if os.environ.get("JUST_THE_FIX_DISABLE") == "1":
        return None
    return {"hookSpecificOutput": {"hookEventName": event.get("hook_event_name") or "SessionStart",
                                   "additionalContext": CONSTRAINT}}


def main() -> int:
    try:
        raw = sys.stdin.read()
        event = json.loads(raw) if raw.strip() else {}
        out = output(event)
        if out:
            print(json.dumps(out))
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
