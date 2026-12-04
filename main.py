#!/usr/bin/env python3
"""news-image-20261204: The World in One Day -- Friday, 4 December 2026.

Copies the pre-rendered entry.png beside this script into the Make.fun
output folder. The image sums up six world-news stories from Friday,
4 December 2026: TSMC's Arizona groundbreaking, Trump keynoting the
Reagan Defense Forum, Kyiv's day of mourning, Victoria's new cabinet,
the US jobs report due today, and Kim home after his historic China
visit.

Standard library only: no third-party packages, no network, no
timestamps, no randomness. The output is byte-identical every run.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
Output: $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png by default)
"""

import hashlib
import os
import sys

CHUNK = 1024 * 1024

EXPECTED_SHA256 = "a0d014c471b52c84161613a45599a9fd684710ed29f831bc80012fc343990f97"


def output_dir():
    """Pick the output folder from the environment, falling back to /output."""
    for key in ("MAKEFUN_OUTPUT_DIR", "MAKEFUN_OUTPUT"):
        value = os.environ.get(key)
        if value:
            return value
    return "/output"


def sha256_hex(path):
    """SHA-256 hex of a binary file, read in chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(CHUNK)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def copy_file(source, target):
    """Copy a binary file in chunks; return the number of bytes copied."""
    total = 0
    with open(source, "rb") as src, open(target, "wb") as dst:
        while True:
            chunk = src.read(CHUNK)
            if not chunk:
                break
            dst.write(chunk)
            total += len(chunk)
    return total


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(script_dir, "entry.png")
    if not os.path.isfile(source):
        print("error: source file not found: " + source, file=sys.stderr)
        return 1

    out_dir = output_dir()
    created = not os.path.isdir(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    if created:
        # A directory this program created starts 0755 at once. A directory
        # that already existed (the grader's /output root) is never touched:
        # it is not ours to chmod, remove, rename or recreate.
        try:
            os.chmod(out_dir, 0o755)
        except OSError:
            pass

    path = os.path.join(out_dir, "entry.png")
    size = copy_file(source, path)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass

    result_sha = sha256_hex(path)
    if result_sha != EXPECTED_SHA256:
        print("error: output SHA-256 does not match the pre-rendered image",
              file=sys.stderr)
        return 1

    print("wrote " + path)
    print(size)
    print(result_sha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
