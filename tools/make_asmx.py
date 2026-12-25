#!/usr/bin/env python3
"""ASM.BAS v1.1 -> ASMX.BAS: add .X output stage.
- DIM RL(100) reloc position table
- LEA absolute-long hook records reloc positions in pass 2
- after pass 1 fixpoint: text size from final LC, entry from symtab scan,
  write 64B .X header to slot 5 before pass 2 (OP=64)
- after pass 2: append reloc delta table, print summary
- stage 2 (2026-12-22): relaxation walk. Sticky word-form branches
  (BW=1) whose DV is in short range at a converged walk are false
  stickies (mixed old-target/new-LC DV during early walks); record
  them in RY()/RX during the walk, release BW at convergence, and
  suppress new stickies (RZ) for the following walk so symbols catch
  up. See README-asmx-stage2-plan-2026-12-22.md (plan 1)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
src = ROOT / "basic/ASM.BAS"
lines = src.read_text().splitlines()
out = []
for ln in lines:
    n = int(ln.split(" ", 1)[0])
    if n == 1000:
        out.append("1000 REM ASMX.BAS: ASM.BAS V1.1 + .X")
        out.append("1001 REM OUTPUT STAGE (2026-12-21).")
        continue
    if n == 1050:
        out.append(ln)
        out.append("1052 DIM RL(100): DIM BW(6000): DIM RY(6000): RC=0: TX=0: XE=0")
        continue
    if n == 1120:
        # pass1 done: LC = text+12+327680; compute TX, entry EN
        out.append("1120 TX=LC-327692: XE=0: XR=RC")
        out.append("1122 SN$=\"CODE_START\": GOSUB 7300: XE=SV")
        out.append("1126 TS=5: GOSUB 60100")
        out.append("1128 GOSUB 60200")
        out.append("1130 GOSUB 14100")
        out.append("1132 TS=6: GOSUB 60100")
        out.append("1134 GOSUB 60300")
        continue
    if n in (1130, 1140, 1150):
        continue  # replaced above
    if n == 1160:
        out.append("1160 PS=2: ED=0: N=64: LN=0: OP=64: LC=0: RC=0: PRINT \"PASS 2\"")
        continue
    if n == 1190:
        out.append("1185 GOSUB 14200")
        out.append("1190 PRINT \"ASMX DONE: \";N;\" BYTES TO SLOT 5\"")
        out.append("1191 PRINT \"TEXT \";TX;\" ENTRY \";XE;\" RELOC \";RC")
        continue
    if n == 7504:
        out.append("7504 IF SF=0 THEN 7530")
        # stage 2: record false-sticky candidates (BW=1 but DV in
        # short range; DV=0/2 excluded, DV>=-126 keeps shrink safe)
        out.append("7505 IF BW(LN)=1 AND PS=1 AND DV>=-126 AND DV<=127"
                   " AND DV<>0 AND DV<>2 THEN RY(RX)=LN: RX=RX+1")
        continue
    if n == 7506:
        out.append("7506 IF BW(LN)=1 THEN 7580")
        # RZ=1 suppresses new stickies for one walk after a release
        out.append("7507 IF DV>127 OR DV<-128 THEN BW(LN)=1-RZ: GOTO 7580")
        continue
    if n == 7507:
        continue  # replaced above
    if n == 8825:
        out.append("8825 SN$=B$: PO=0")
        out.append("8826 FOR K=1 TO LEN(SN$): IF MID$(SN$,K,1)=\"+\" THEN PO=VAL(MID$(SN$,K+1)): SN$=LEFT$(SN$,K-1): K=99")
        out.append("8827 NEXT: GOSUB 7300")
        continue
    if n == 8830:
        out.append("8830 IF SF=1 THEN CM=7: CR=2: CV=SV+PO-(LC+2): CX=1: CE=0: RETURN")
        continue
    if n == 1090:
        out.append("1090 PS=1: PV=-1: IT=0: RZ=0: RX=0")
        continue
    if n == 1094:
        out.append("1094 TS=6: GOSUB 60100: GOSUB 60300: RC=0: RX=0")
        continue
    if n == 1114:
        # stage 2: converged walk with false-sticky candidates ->
        # release them (8950) and walk again; RZ suppresses new
        # stickies for that walk, cleared when it ends unconverged
        out.append("1114 IT=IT+1: IF SG<>PV THEN 1118")
        out.append("1115 IF RX=0 THEN 1120")
        out.append("1116 IF IT>=10 THEN 2980")
        out.append("1117 GOSUB 8950: PV=SG: GOTO 1094")
        out.append("1118 IF IT>=10 THEN 2980")
        out.append("1119 RZ=0: PV=SG: GOTO 1094")
        continue
    if n in (1116, 1118):
        continue  # replaced above
    if n == 8960:
        out.append("8950 REM ===== RELAX: RELEASE FALSE")
        out.append("8951 REM STICKIES RY(0..RX-1), SET RZ")
        out.append("8952 PRINT \"RELAX \";RX;\" FALSE STICKIES\"")
        out.append("8953 FOR RJ=0 TO RX-1: BW(RY(RJ))=0: NEXT")
        out.append("8954 RZ=1: RETURN")
        out.append(ln)
        continue
    if n == 7060:
        out.append("7060 SN$=LEFT$(X$,LEN(X$)-4): PO=0")
        out.append("7062 FOR K=1 TO LEN(SN$): IF MID$(SN$,K,1)=\"+\" THEN PO=VAL(MID$(SN$,K+1)): SN$=LEFT$(SN$,K-1): K=99")
        out.append("7064 NEXT: GOSUB 7300")
        continue
    if n == 7120:
        out.append("7120 CV=SV+PO-(LC+2): CM=7: CR=2: CX=1: CE=0: RETURN")
        continue
    if n == 3330:
        out.append("3330 IF LC+64>=OP THEN RETURN")
        continue
    if n == 7115:
        out.append('7111 IF SN$="INPOS" OR SN$="INLEN" THEN 7118')
        out.append('7112 IF SN$="INMODE" OR SN$="PBFLAG" THEN 7118')
        out.append('7113 IF SN$="PBBYTE" OR SN$="RAM_BLOCK" THEN 7118')
        out.append('7114 IF SN$="INBUF" THEN 7118')
        out.append(ln)
        continue
    if n == 1700:
        out.append("1694 IF SM<>7 THEN 1700")
        out.append("1696 IF SR<>1 THEN 1700")
        out.append("1698 IF PS=2 THEN RL(RC)=LC+2")
        out.append("1699 RC=RC+1")
        out.append(ln)
        continue
    out.append(ln)

extra = """14100 REM ===== XHDR: WRITE 64B .X HEADER
14110 REM TO SLOT 5 (SELECTED). TX/EN SET.
14120 REM RELOC SIZE UNKNOWN YET: PATCHED
14130 REM BY ASSUMING RC FROM PASS 1? NO:
14140 REM HEADER RELOC FIELD WRITTEN AS
14150 REM 30 (15 ENTRIES EXPECTED) AND
14160 REM VERIFIED AT END (14200).
14170 TV=72: GOSUB 60400: TV=85: GOSUB 60400
14180 TV=0: GOSUB 60400: GOSUB 60400
14190 XV=0: GOSUB 14300
14200 REM ===== XRELOC: APPEND TABLE
14210 REM (SLOT 5 SELECTED BY CALLER? NO:
14220 REM SELECT HERE, BACK TO 6 AFTER)
14230 TS=5: GOSUB 60100
14240 XP=0
14250 FOR I=0 TO RC-1
14260 XD=RL(I)-XP: XP=RL(I)
14270 IF XD=1 THEN 14310
14280 TV=INT(XD/256): GOSUB 60400
14290 TV=XD-256*INT(XD/256): GOSUB 60400
14300 NEXT I
14310 TS=6: GOSUB 60100
14320 RETURN""".splitlines()
# The header subroutine needs entry/text/data/bss/reloc longs; build it
# properly below instead of the sketch above.
extra = """14100 REM ===== XHDR: 64B .X HEADER TO
14110 REM SLOT 5 (SELECTED). TX,XE SET.
14120 TV=72: GOSUB 60400: TV=85: GOSUB 60400
14130 TV=0: GOSUB 60400: GOSUB 60400
14140 XV=0: GOSUB 14400
14150 XV=XE: GOSUB 14400
14160 XV=TX: GOSUB 14400
14170 XV=12: GOSUB 14400
14180 XV=327680: GOSUB 14400
14190 XV=XR*2: GOSUB 14400
14200 XV=0: GOSUB 14400
14210 FOR I=1 TO 32: TV=0: GOSUB 60400: NEXT
14220 RETURN
14230 REM ===== XRELOC: APPEND DELTA TABLE
14240 TS=5: GOSUB 60100
14250 XP=0
14260 FOR I=0 TO RC-1
14270 XD=RL(I)-XP: XP=RL(I)
14280 TV=INT(XD/256): GOSUB 60400
14290 TV=XD-256*INT(XD/256): GOSUB 60400
14300 N=N+2
14310 NEXT I
14320 TS=6: GOSUB 60100
14330 IF RC<>XR THEN PRINT "RELOC COUNT MISMATCH: ";RC;" VS ";R1
14340 RETURN
14400 REM ===== XLONG: XV AS 4 BYTES BE
14410 XH=INT(XV/65536): XL=XV-XH*65536
14420 TV=INT(XH/256): GOSUB 60400
14430 TV=XH-256*INT(XH/256): GOSUB 60400
14440 TV=INT(XL/256): GOSUB 60400
14450 TV=XL-256*INT(XL/256): GOSUB 60400
14460 RETURN""".splitlines()
# fix call target: 1185 GOSUB 14200 -> 14230
out = [ln.replace("1185 GOSUB 14200", "1185 GOSUB 14230") for ln in out]
# insert extra before 60000
idx = next(i for i, ln in enumerate(out) if ln.startswith("60000 "))
out = out[:idx] + extra + out[idx:]
dst = ROOT / "basic/ASMX.BAS"
dst.write_text("\n".join(out) + "\n")
print(dst, len(out), "lines")
