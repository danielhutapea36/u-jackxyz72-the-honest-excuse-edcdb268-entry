#!/usr/bin/env python3
"""The Honest Excuse.

Competition: u-jackxyz72-the-honest-excuse-edcdb268
Prints exactly one line (and nothing else) on stdout.

Usage:
    python3 main.py               # print the line and write /output/entry.txt
    python3 main.py --self-test   # run the self-test checks

The grader reads ONLY /output/entry.txt (UTF-8, 1-280 chars). Printing
to stdout alone is not enough: an earlier entry in this family printed
the line but never wrote the file, so the grader's run produced no
/output/entry.txt and the entry was gated invalid. main() therefore
writes the file on every run and chmods it 0644 explicitly.
"""

import hashlib
import os
import stat
import subprocess
import sys
import tempfile

LINE = "I missed the deadline because I kept the document open all week, which felt like working on it."

# The grader's artifact path. Overridable for local testing only via
# ENTRY_OUTPUT (the grader never sets it); the default is what counts.
OUTPUT_PATH = os.environ.get("ENTRY_OUTPUT", "/output/entry.txt")
OUTPUT_MODE = 0o644

# sha256 of LINE + trailing newline (96 bytes), recorded in README.md.
OUTPUT_SHA256 = "481eb7820f53226ba95e9e12114c5a018a9638d8e75374545d36f8de0018791b"

BANNED = ["fuck", "shit", "bitch", "damn", "hell", "crap", "asshole", "bastard"]

# The exact moment from the brief: the excuse for MISSING A DEADLINE
# (not for being late). The too-honest admission is that keeping the
# document open all week felt like working on it -- the work never
# actually happened, and the speaker knows it. One true detail, no
# profanity, no complaint about anyone else: the joke is on the speaker.
#
# Originality: field fetched live 14 Dec 2026 ~11:06 WIB -- 0
# submissions, so 0 collisions vs the live field by construction.
# Checked against 12 own earlier lines (both boss lines, all 9 rejected
# boss drafts, the 2am-deck line): 0 five-word / 0 four-word collisions.
# 9 other drafts were checked the same way; only c2 failed (1 four-word
# collision, "about the deck and", vs our own 2am-deck line) -- see
# README.md for the full candidate table.


def write_output() -> str:
    """Write LINE + newline to OUTPUT_PATH, chmod 0644, return the path.

    Verifies by reading the file back: if the bytes on disk differ from
    what was written, raise instead of exiting 0 silently -- a quiet
    success with no artifact is exactly how a sibling entry failed
    (grader found no /output/entry.txt and gated the entry invalid).
    """
    data = (LINE + "\n").encode("utf-8")
    parent = os.path.dirname(OUTPUT_PATH)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as f:
        f.write(data)
    os.chmod(OUTPUT_PATH, OUTPUT_MODE)
    with open(OUTPUT_PATH, "rb") as f:
        on_disk = f.read()
    if on_disk != data:
        raise RuntimeError(
            f"{OUTPUT_PATH}: read-back mismatch "
            f"({len(on_disk)} bytes on disk, {len(data)} written)")
    return OUTPUT_PATH


def _check(name, ok, failures):
    print(("PASS" if ok else "FAIL") + f"  {name}")
    if not ok:
        failures.append(name)
    return ok


def self_test() -> int:
    failures = []
    # 1. Non-empty.
    _check("line is non-empty", len(LINE) > 0, failures)
    # 2. Gate range: 1-280 characters (competition limit).
    _check("line is 1-280 chars", 1 <= len(LINE) <= 280, failures)
    # 3. Exactly one line: no newline inside.
    _check("line is a single line", "\n" not in LINE and "\r" not in LINE, failures)
    # 4. No leading whitespace.
    _check("no leading whitespace", LINE == LINE.lstrip(), failures)
    # 5. No trailing whitespace.
    _check("no trailing whitespace", LINE == LINE.rstrip(), failures)
    # 6. No double spaces.
    _check("no double spaces", "  " not in LINE, failures)
    # 7. No control characters.
    _check("no control characters", all(ord(c) >= 32 for c in LINE), failures)
    # 8. UTF-8 round-trip: encode, decode, identical.
    _check("UTF-8 round-trip identical",
           LINE.encode("utf-8").decode("utf-8") == LINE, failures)
    # 9. No banned content (profanity / slurs).
    lowered = LINE.lower()
    _check("no banned content", not any(w in lowered for w in BANNED), failures)
    # 10. Ends with a full stop: one complete sentence.
    _check("ends with a full stop", LINE.endswith("."), failures)
    # 11. Names the exact moment from the brief: the document kept open
    #     all week, mistaken for work on the missed deadline.
    _check("names the moment (document open all week, missed deadline)",
           "document" in LINE and "week" in LINE and "deadline" in LINE,
           failures)
    # 12. stdout is exactly the line plus one newline, byte-exact.
    #     All subprocess runs in this self-test point ENTRY_OUTPUT at a
    #     scratch file, so the shared /output on this machine is never
    #     clobbered; the code path is identical either way.
    tmp = tempfile.mkdtemp(prefix="honest-excuse-test-")
    target = os.path.join(tmp, "entry.txt")
    env = dict(os.environ, ENTRY_OUTPUT=target)
    out = subprocess.run([sys.executable, __file__],
                         capture_output=True, check=True, env=env).stdout
    _check("stdout is exactly line + newline (byte-exact)",
           out == (LINE + "\n").encode("utf-8"), failures)
    # 13. Determinism: 4 separate runs produce byte-identical output.
    runs = [subprocess.run([sys.executable, __file__],
                           capture_output=True, check=True, env=env).stdout
            for _ in range(4)]
    _check("deterministic across 4 runs",
           all(r == runs[0] for r in runs), failures)
    # 14. The run writes entry.txt (exit 0, file exists, mode 0644) and
    #     its bytes are exactly LINE + newline (sha256 matches the
    #     recorded output hash, see README.md).
    proc = subprocess.run([sys.executable, __file__],
                          capture_output=True, env=env)
    blob = open(target, "rb").read() if os.path.isfile(target) else b""
    mode = stat.S_IMODE(os.stat(target).st_mode) if os.path.isfile(target) else None
    _check("entry.txt written, mode 0644, byte-identical + sha256 matches",
           proc.returncode == 0 and os.path.isfile(target) and mode == 0o644
           and blob == (LINE + "\n").encode("utf-8")
           and hashlib.sha256(blob).hexdigest() == OUTPUT_SHA256,
           failures)
    print(f"self-test: {14 - len(failures)}/14 passed")
    return 0 if not failures else 1


def main() -> int:
    sys.stdout.write(LINE + "\n")
    write_output()
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        raise SystemExit(self_test())
    raise SystemExit(main())
