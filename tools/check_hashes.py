#!/usr/bin/env python3
"""Pin verification for ehbasic68k-selfhost inputs and outputs.

EhBASIC itself is not shipped: you supply Lee Davison's Ver 3.52
generic source, shape it (SEIKEI*.BAS or asm68k2.py --ehbasic352),
and assemble it (ASM.BAS / ASMX.BAS / ASMX-H.BAS).  This tool checks
each stage against the known-good size/hash pins in one command.

Usage:
  python3 tools/check_hashes.py            # scan cwd for known names
  python3 tools/check_hashes.py FILE...    # check the given files

Text files are newline-normalized before hashing (Lee originals are
CRLF, shaped inputs are LF), so a copy that passed through a Windows
editor does not false-alarm; the report says when normalization was
needed.  Binaries are hashed as-is.

Exit status: 0 = everything checked is OK,
             1 = a mismatch (or an unrecognized file),
             2 = nothing mismatched, but expected files are missing.
"""
import hashlib
import sys
from pathlib import Path

# label, known file names (lowercase), size, md5, sha256 (or None),
# canonical newline for text pins (None = binary, hash as-is)
PINS = [
    ("Lee 3.52 generic source (.asm)",
     ["basic68k.asm", "lee352-generic-basic68k.asm"],
     287542, "aba008aa7e1758f9997450ab238a1f23",
     "99f84aa5ee252c326fcc9574b710c416f514eac691f7fe3adb1fccd324ca460f",
     b"\r\n"),
    ("Lee 3.52 generic source (.inc)",
     ["basic68k.inc", "lee352-generic-basic68k.inc"],
     6137, "aa5f86b177c4ab6ffe308e2a21f2d80f",
     "b9f4d01b7c56af85f5c9dcec44d5345b8d8d5efdbb3761f3f03bb39a4b4bd5b0",
     b"\r\n"),
    ("shaped input, Human68k (SEIKEI.BAS output)",
     ["slot6.txt", "ehbasic-x68-send.txt"],
     86681, "5bd0aee9b212e755b988c4b25b693760", None, b"\n"),
    ("shaped input, board (SEIKEI-BOARD.BAS output)",
     ["board352.txt", "board352-sim.txt"],
     84802, "7da431dc32bde8f7d97db4d81566158b", None, b"\n"),
    ("EHBASIC.X (Human68k executable)",
     ["ehbasic.x"],
     14016, "ea4f277cef69fc02569457aad6c493a0", None, None),
    ("board binary (EMUC, EhBASIC 3.52)",
     ["ehbasic-board-352.bin", "ehbasic-board.bin", "board352.bin"],
     13774, "11e3887debe877d627a320ec9937e641", None, None),
]


def normalize(data, newline):
    """Return data with newlines converted to the canonical form."""
    lf = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return lf if newline == b"\n" else lf.replace(b"\n", newline)


def check(path, pin):
    """Return (status, detail) for path against one pin."""
    label, _names, size, md5, sha256, newline = pin
    data = path.read_bytes()
    note = ""
    if newline is not None:
        canon = normalize(data, newline)
        if canon != data:
            note = f" (newlines normalized to " \
                   f"{'CRLF' if newline == b'\r\n' else 'LF'})"
            data = canon
    got_md5 = hashlib.md5(data).hexdigest()
    ok = len(data) == size and got_md5 == md5
    if ok and sha256 is not None:
        ok = hashlib.sha256(data).hexdigest() == sha256
    if ok:
        return "OK", f"{len(data)} bytes, md5 {got_md5}{note}"
    return "NG", (f"got {len(data)} bytes, md5 {got_md5}{note}; "
                  f"pin is {size} bytes, md5 {md5}")


def pin_for_name(name):
    low = name.lower()
    for pin in PINS:
        if low in pin[1]:
            return pin
    return None


def main(argv):
    worst = 0
    if argv:
        for arg in argv:
            path = Path(arg)
            if not path.is_file():
                print(f"MISSING  {arg}")
                worst = max(worst, 2)
                continue
            pin = pin_for_name(path.name)
            if pin is None:
                # Unknown name: see if the content matches any pin.
                for cand in PINS:
                    status, _ = check(path, cand)
                    if status == "OK":
                        pin = cand
                        break
                if pin is None:
                    data = path.read_bytes()
                    print(f"UNKNOWN  {arg}: {len(data)} bytes, "
                          f"md5 {hashlib.md5(data).hexdigest()} "
                          f"(no pin matches)")
                    worst = max(worst, 1)
                    continue
            status, detail = check(path, pin)
            print(f"{status:7s}  {arg}  [{pin[0]}]  {detail}")
            if status != "OK":
                worst = max(worst, 1)
        return worst

    # No arguments: look for the known names in the current directory.
    here = {p.name.lower(): p for p in Path.cwd().iterdir() if p.is_file()}
    for pin in PINS:
        label, names = pin[0], pin[1]
        found = next((here[n] for n in names if n in here), None)
        if found is None:
            print(f"MISSING  {' / '.join(names)}  [{label}]  "
                  f"(user-supplied or generated; not in cwd)")
            worst = max(worst, 2)
            continue
        status, detail = check(found, pin)
        print(f"{status:7s}  {found.name}  [{label}]  {detail}")
        if status != "OK":
            worst = max(worst, 1)
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
