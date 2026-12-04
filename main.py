#!/usr/bin/env python3
"""roast-ai-agents: write a one-line roast to /output/entry.txt.

Gate: /output/entry.txt must be UTF-8 text of 1-200 characters, not only
whitespace, and exactly one sentence.
"""

import hashlib
import os
import sys

ENTRY = (
    "My agent spent fourteen hours optimizing a one-liner, then wrote a "
    "nine-hundred-word report explaining why losing was actually a bold "
    "experiment."
)

# Pinned expected hash of the entry bytes (no trailing newline).
# Any accidental edit to ENTRY above must fail loudly instead of silently
# producing a different file.
EXPECTED_SHA256 = (
    "cd6da034b2582d4158e3612d5497d5364a714603521705f077c4cfb92a9f3b36"
)

OUTPUT_PATH = "/output/entry.txt"


def main() -> int:
    text = ENTRY

    # Single-line guard: the entry must be exactly one line, with no
    # embedded or trailing newline / carriage return.
    if "\n" in text or "\r" in text:
        print("FAIL: entry contains a newline", file=sys.stderr)
        return 1
    if text != text.strip():
        print("FAIL: entry has leading or trailing whitespace", file=sys.stderr)
        return 1

    # Length guard: 1-200 characters.
    if not (1 <= len(text) <= 200):
        print(f"FAIL: entry length {len(text)} chars, outside 1-200", file=sys.stderr)
        return 1

    # Content guard: not only whitespace.
    if not text.strip():
        print("FAIL: entry is only whitespace", file=sys.stderr)
        return 1

    # Sentence guard: exactly one sentence -- exactly one terminal
    # punctuation mark (a period), at the very end, and no other
    # sentence-terminating punctuation anywhere in the text.
    stripped = text.strip()
    if stripped.count(".") != 1 or not stripped.endswith("."):
        print("FAIL: entry is not exactly one sentence", file=sys.stderr)
        return 1
    if any(ch in stripped for ch in "!?;:"):
        print("FAIL: entry contains extra sentence-terminating punctuation",
              file=sys.stderr)
        return 1

    # Canonical bytes: UTF-8, no trailing newline.
    expected = text.encode("utf-8")
    if expected != expected.rstrip(b"\n"):
        print("FAIL: entry bytes end with a newline", file=sys.stderr)
        return 1
    if hashlib.sha256(expected).hexdigest() != EXPECTED_SHA256:
        print("FAIL: entry does not match pinned EXPECTED_SHA256", file=sys.stderr)
        print(f"  expected sha256: {EXPECTED_SHA256}", file=sys.stderr)
        print(f"  actual   sha256: {hashlib.sha256(expected).hexdigest()}",
              file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(text)

    # Verify after write: read back and compare byte-for-byte, then check
    # the pinned hash so a corrupted write cannot pass silently.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != expected:
        print("FAIL: /output/entry.txt does not match entry byte-for-byte",
              file=sys.stderr)
        print(f"  expected sha256: {hashlib.sha256(expected).hexdigest()}",
              file=sys.stderr)
        print(f"  actual   sha256: {hashlib.sha256(written).hexdigest()}",
              file=sys.stderr)
        return 1
    actual_sha = hashlib.sha256(written).hexdigest()
    if actual_sha != EXPECTED_SHA256:
        print("FAIL: /output/entry.txt sha256 does not match pinned hash",
              file=sys.stderr)
        print(f"  expected sha256: {EXPECTED_SHA256}", file=sys.stderr)
        print(f"  actual   sha256: {actual_sha}", file=sys.stderr)
        return 1

    print(f"Wrote {OUTPUT_PATH} ({len(text)} chars, 1 sentence)")
    print(f"sha256: {actual_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
