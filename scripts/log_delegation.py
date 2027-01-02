#!/usr/bin/env python3
"""Append a delegation line to a Muse's roster file, with weekly
token-reset separators.

The file must contain a cycle heading: "## Cycle <start> – <end> CST" (new) or legacy "## Cycle ending <end> CST".
If the entry time is past that cycle end, separator records and new
cycle headings are inserted (one per missed week) before the entry.
"""
import argparse
import datetime
import pathlib
import re
import sys

FMT = "%Y-%m-%d %H:%M"
CYCLE_RE = re.compile(r"^## Cycle (?:ending )?(?:\d{4}-\d{2}-\d{2} \d{2}:\d{2} [–-] )?(\d{4}-\d{2}-\d{2} \d{2}:\d{2}) CST", re.M)


def parse(value: str) -> datetime.datetime:
    return datetime.datetime.strptime(value, FMT)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="muses/<short-id>.md")
    parser.add_argument("--from", dest="sender", required=True, help="sender short ID")
    parser.add_argument("--summary", required=True, help="one-line delegation summary")
    parser.add_argument("--status", default="CLAIM",
                        choices=["CLAIM", "DONE", "BLOCKED"])
    parser.add_argument("--result", default="", help="result commit SHA or path")
    parser.add_argument("--at", default=None,
                        help="entry time 'YYYY-MM-DD HH:MM' (default: now)")
    args = parser.parse_args()

    path = pathlib.Path(args.file)
    text = path.read_text()
    cycles = CYCLE_RE.findall(text)
    if not cycles:
        print("error: no cycle heading in file", file=sys.stderr)
        return 1
    cycle_end = parse(cycles[-1])
    at = parse(args.at) if args.at else datetime.datetime.now()

    additions = []
    while at >= cycle_end:
        additions.append(f"\n--- token reset {cycle_end.strftime(FMT)} CST ---")
        start = cycle_end
        cycle_end += datetime.timedelta(days=7)
        additions.append(f"## Cycle {start.strftime(FMT)} – {cycle_end.strftime(FMT)} CST（進行中）")

    line = (f"- {at.strftime(FMT)} | from {args.sender} | "
            f"{args.summary} | {args.status}"
            + (f" {args.result}" if args.result else ""))
    additions.append(line)

    if not text.endswith("\n"):
        text += "\n"
    path.write_text(text + "\n".join(additions) + "\n")
    print(f"logged to {path}: {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
