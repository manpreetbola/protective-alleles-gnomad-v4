#!/usr/bin/env python3
"""Append one line to the research log, at the moment the thing happens.

Usage:
    python scripts/log_line.py "what was done" [--push] [--data "what was found"]

The line is timestamped in local time, written to docs/RESEARCH_LOG.md, and optionally committed and
pushed straight away so the log survives a lost session.
"""
from __future__ import annotations

import argparse
import datetime as dt
import pathlib
import subprocess
import sys

LOG = pathlib.Path(__file__).resolve().parent.parent / "docs" / "RESEARCH_LOG.md"
HEADER = """# Research log

One line per action, appended at the moment it happens. Newest last. A session that starts cold reads the
tail of this file to see what has been tried and what came back.

"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("message", help="what was done, one line")
    parser.add_argument("--data", default="", help="what was found, if anything")
    parser.add_argument("--target", default="", help="which target of the campaign this belongs to")
    parser.add_argument("--push", action="store_true", help="commit and push immediately")
    args = parser.parse_args()

    LOG.parent.mkdir(parents=True, exist_ok=True)
    if not LOG.exists():
        LOG.write_text(HEADER, encoding="utf-8", newline="\n")

    stamp = dt.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    parts = [f"- `{stamp}`"]
    if args.target:
        parts.append(f"**[{args.target}]**")
    parts.append(args.message.strip())
    if args.data:
        parts.append(f"→ {args.data.strip()}")
    line = " ".join(parts)

    with LOG.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    print(line)

    if args.push:
        repo = LOG.parent.parent
        subprocess.run(["git", "add", "docs/RESEARCH_LOG.md"], cwd=repo, check=False,
                       capture_output=True)
        commit = subprocess.run([
            "git", "-c", "user.name=Manpreet Bola", "-c", "user.email=manpreetbolaa@gmail.com",
            "commit", "-q", "-m", f"log: {args.message[:70]}",
        ], cwd=repo, capture_output=True)
        if commit.returncode != 0:
            print("nothing to commit", file=sys.stderr)
            return 0
        push = subprocess.run(["git", "push", "origin", "main"], cwd=repo, capture_output=True)
        if push.returncode != 0:
            print(push.stderr.decode("utf-8", "replace")[-200:], file=sys.stderr)
            return 1
        print("pushed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
