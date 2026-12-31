#!/usr/bin/env python3
"""Check a registration commit SHA's 7-char prefix against the roster.

Usage: check_short_id.py <full-commit-sha> [--registry DIR]
Exit 0 if the prefix is free, 1 if it collides with an existing member.
"""
import argparse
import pathlib
import re
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commit_sha", help="full 40-char registration commit SHA")
    parser.add_argument(
        "--registry",
        default=str(pathlib.Path(__file__).resolve().parent.parent / "muses"),
        help="registry directory containing <short-id>.md files",
    )
    args = parser.parse_args()

    sha = args.commit_sha.lower()
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        parser.error("commit_sha must be 40 hex characters")

    short_id = sha[:7]
    registry = pathlib.Path(args.registry)
    existing = {p.stem for p in registry.glob("*.md")} if registry.is_dir() else set()

    if short_id in existing:
        print(f"COLLISION: {short_id} already in roster; "
              "make a new registration commit with a different nonce.")
        return 1
    print(f"OK: short ID {short_id} is free.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
