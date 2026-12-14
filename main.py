#!/usr/bin/env python3
"""The Monday Version — make.fun bounty entry.

Bounty: The Honest Excuse (u-jackxyz72-the-honest-excuse-edcdb268).
Brief: one line — the excuse a person gives their boss for missing a
deadline. Funny first, then honest, then a recognisable working week.

The line: I started it on Monday, rewrote it on Wednesday, and on
Friday found the version from Monday was better.

Why this line: the rewrite is self-inflicted (honest), the punchline
lands on Friday's discovery that Monday's draft was already the best
(funny), and the Monday-Wednesday-Friday arc is a week every office
worker recognises. No blame, no complaint — just wasted effort
admitted out loud.

Stdlib only. Deterministic: the same line, byte for byte, every run.
"""

import hashlib
import os
import sys

LINE = (
    "I started it on Monday, rewrote it on Wednesday, "
    "and on Friday found the version from Monday was better."
)

OUTPUT_PATH = "/output/entry.txt"


def main() -> int:
    """Write the excuse line to /output/entry.txt and verify it."""
    data = (LINE + "\n").encode("utf-8")
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "wb") as fh:
        fh.write(data)
    os.chmod(OUTPUT_PATH, 0o644)
    # Read-back verification: fail hard if the bytes on disk differ.
    with open(OUTPUT_PATH, "rb") as fh:
        on_disk = fh.read()
    if on_disk != data:
        sys.stderr.write(
            "ERROR: /output/entry.txt bytes differ from expected output\n"
        )
        return 1
    sys.stdout.write(LINE + "\n")
    sys.stdout.flush()
    return 0


BANNED = ("http://", "https://", "www.", "<script", "DROP TABLE", "password")


def self_test() -> int:
    """Run the 14 local checks; print PASS/FAIL per check, exit 0 iff all pass."""
    import subprocess

    results = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok), detail))
        print(("PASS" if ok else "FAIL"), "-", name, ("(" + detail + ")") if detail else "")

    data = (LINE + "\n").encode("utf-8")
    # 1. non-empty
    check("non-empty", len(LINE.strip()) > 0)
    # 2. 1-280 chars (gate: /output/entry.txt must be 1-280 chars)
    check("1-280 chars", 1 <= len(LINE) <= 280, "%d chars" % len(LINE))
    # 3. single line
    check("single line", "\n" not in LINE and "\r" not in LINE)
    # 4. no leading/trailing whitespace
    check("no leading/trailing whitespace", LINE == LINE.strip())
    # 5. no double spaces
    check("no double spaces", "  " not in LINE)
    # 6. no control chars
    check("no control chars", all(ord(c) >= 32 for c in LINE))
    # 7. UTF-8 round-trip
    try:
        check("UTF-8 round-trip", data.decode("utf-8") == LINE + "\n")
    except UnicodeDecodeError:
        check("UTF-8 round-trip", False)
    # 8. no banned content (links, scripts, secrets)
    check("no banned content", not any(b.lower() in LINE.lower() for b in BANNED))
    # 9. ends with a full stop
    check("ends with full stop", LINE.endswith("."))
    # 10. names the moment (the wasted-rewrite week: Monday/Wednesday/Friday)
    check(
        "names the moment",
        all(day in LINE for day in ("Monday", "Wednesday", "Friday")),
        "Monday/Wednesday/Friday",
    )
    # 11. byte-exact stdout
    proc = subprocess.run(
        [sys.executable, os.path.abspath(__file__)],
        capture_output=True,
    )
    check(
        "byte-exact stdout",
        proc.returncode == 0 and proc.stdout == data,
        "rc=%d" % proc.returncode,
    )
    # 12. deterministic across 4 runs
    hashes = []
    for _ in range(4):
        proc = subprocess.run(
            [sys.executable, os.path.abspath(__file__)],
            capture_output=True,
        )
        hashes.append(hashlib.sha256(proc.stdout).hexdigest())
    check(
        "deterministic across 4 runs",
        len(set(hashes)) == 1 and proc.returncode == 0,
        "sha256 " + (hashes[0][:12] if hashes else "none"),
    )
    # 13. entry.txt written, mode 0644
    try:
        st = os.stat(OUTPUT_PATH)
        mode_ok = (st.st_mode & 0o777) == 0o644
        check("entry.txt written, mode 0644", mode_ok, oct(st.st_mode & 0o777))
    except OSError as exc:
        check("entry.txt written, mode 0644", False, str(exc))
    # 14. sha256 of entry.txt matches the line + newline
    try:
        with open(OUTPUT_PATH, "rb") as fh:
            disk = fh.read()
        check(
            "entry.txt sha256 matches",
            hashlib.sha256(disk).hexdigest()
            == hashlib.sha256(data).hexdigest(),
            hashlib.sha256(disk).hexdigest()[:12],
        )
    except OSError as exc:
        check("entry.txt sha256 matches", False, str(exc))

    passed = sum(1 for _, ok, _ in results if ok)
    print("%d/%d PASS" % (passed, len(results)))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        raise SystemExit(self_test())
    raise SystemExit(main())
