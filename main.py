#!/usr/bin/env python3
"""The Office One-Liner Open — make.fun entry.

Writes one line to entry.txt (one line, no trailing newline, UTF-8,
1-280 characters). The grader sets MAKEFUN_OUTPUT_DIR to its own output
directory, so write there; fall back to /output when the variable is
unset. Also write a copy beside this script for local runs.
Standard library only.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LINE = "The new hire asked what we do. We've been in a meeting about it since Monday."

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    # Grader sets MAKEFUN_OUTPUT_DIR to its own output directory; honor it,
    # falling back to /output when the variable is unset (local runs).
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    targets = [os.path.join(out_dir, "entry.txt")]
    if os.path.isdir("/output"):
        targets.append(os.path.join("/output", "entry.txt"))
    targets.append(os.path.join(here, "entry.txt"))
    for path in targets:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(LINE)

if __name__ == "__main__":
    main()
