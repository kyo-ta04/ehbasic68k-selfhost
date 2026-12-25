#!/usr/bin/env python3
# ASMX.BAS (stage2) -> ASMX-H.BAS (Human68k minimal self-gen)
# Replaces: kernel install (1070-1080), READLN (5000-5090),
# tape library (60000-60740), kernel DATA (9200-9250),
# adds flush at 1193. Body otherwise unchanged.
import pathlib, sys

here = pathlib.Path(__file__).parent
root = here.parent
src = (root / "basic/ASMX.BAS").read_text().splitlines()
# kernel.bin is generated, not shipped: build it from kernel/kernel.s
#   python3 tools/asm68k2.py kernel/kernel.s --bin tools/kernel.bin
kpath = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else here / "kernel.bin"
if not kpath.exists():
    sys.exit(f"{kpath} not found; generate it first:\n"
             "  python3 tools/asm68k2.py kernel/kernel.s --bin tools/kernel.bin")
kb = kpath.read_bytes()
ksum = sum(kb)

def lineno(line):
    return int(line.split()[0])

out = []
for line in src:
    n = lineno(line)
    if 1070 <= n <= 1080:
        continue
    if 5000 <= n <= 5090:
        continue
    if 9200 <= n <= 9250:
        continue
    if n >= 60000:
        continue
    out.append(line)
    if n == 1192:
        out.append("1193 POKE MQ,5: X=USR(0)")

install = [
    "1070 KQ=RAMBASE+261120: MQ=KQ+1024: BQ=KQ+1280",
    "1072 REM -- HUMAN: INSTALL SLOTKERN",
    "1073 REM -- AT INBUF (RAMBASE+$3FC00).",
    f"1074 FOR I=0 TO {len(kb)-1}: READ B: POKE KQ+I,B: NEXT",
    f"1075 KS=0: FOR I=0 TO {len(kb)-1}: KS=KS+PEEK(KQ+I): NEXT",
    f"1076 IF KS={ksum} THEN 1078",
    '1077 PRINT "KERNEL SUM BAD";KS: END',
    "1078 LOKE RAMBASE+8,KQ",
    "1079 TS=6: GOSUB 60100",
    "1080 GOSUB 60300",
]

readln = [
    "5000 REM ===== READLN: ONE LINE FROM SLOT 6",
    "5010 REM HUMAN: SLOTKERN CMD 6, BUF BQ.",
    "5030 L$=\"\": EF=0",
    "5040 POKE MQ,6: X=USR(0)",
    "5050 KC=LEEK(MQ+4): KS=DEEK(MQ+8)",
    "5060 IF KC=0 THEN 5080",
    "5070 FOR KJ=0 TO KC-1: L$=L$+CHR$(PEEK(BQ+KJ)): NEXT",
    "5075 IF KS=2 THEN 5040",
    "5078 RETURN",
    "5080 IF KS=1 THEN EF=1",
    "5090 RETURN",
]

lib = [
    "60000 REM ===== SLOT LIBRARY (HUMAN FILE)",
    "60010 REM SLOT5=SLOT5.X SLOT6=SLOT6.TXT",
    "60020 REM VIA SLOTKERN USR MAILBOX MQ.",
    "60030 REM TS=SLOT IN TV=BYTE IN/OUT TE=ERR",
    "60100 REM ===== TSEL: SELECT SLOT TS",
    "60110 POKE MQ,1: POKE MQ+1,TS: X=USR(0)",
    "60120 TE=PEEK(MQ+2): RETURN",
    "60200 REM ===== TNEW: NEW SLOT5 FILE",
    "60210 POKE MQ,2: X=USR(0): GOSUB 60800: RETURN",
    "60300 REM ===== TREW: REWIND SLOT6",
    "60310 POKE MQ,3: X=USR(0): GOSUB 60800: RETURN",
    "60400 REM ===== TPUT: WRITE BYTE TV",
    "60410 POKE MQ,4: POKE MQ+3,TV: X=USR(0): RETURN",
    "60500 REM ===== TGET: NOT USED",
    "60510 TV=0: RETURN",
    "60600 REM ===== TLEN: NOT USED",
    "60610 TL=0: RETURN",
    "60700 REM ===== TSUM: FOLD BYTE TV INTO TU",
    "60710 TU=INT(TU/2)+32768*(TU AND 1)",
    "60720 TU=TU+TV",
    "60730 IF TU>65535 THEN TU=TU-65536",
    "60740 RETURN",
    "60800 REM ===== SLOT ERROR CHECK",
    "60810 IF PEEK(MQ+2)=0 THEN RETURN",
    '60820 PRINT "SLOT ERR ";PEEK(MQ+2): END',
]

data = []
n = 9200
for i in range(0, len(kb), 12):
    data.append(f"{n} DATA " + ",".join(str(b) for b in kb[i:i+12]))
    n += 10

# insert install after 1067, readln before 5200, data before 10000-ish
# (first line >9250), lib at end. Simplest: rebuild sorted by line no.
all_lines = out + install + readln + data + lib
all_lines.sort(key=lineno)
nums = [lineno(l) for l in all_lines]
assert len(nums) == len(set(nums)), "duplicate line numbers"
assert max(len(l) for l in all_lines) < 200, max(len(l) for l in all_lines)

text = "\r\n".join(all_lines) + "\r\nRUN\r\n"
(root / "basic/ASMX-H.BAS").write_bytes(text.encode())
print(f"ASMX-H.BAS {len(text)} bytes, {len(all_lines)} lines, "
      f"kernel {len(kb)}B sum {ksum}")
