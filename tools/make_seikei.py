#!/usr/bin/env python3
"""Generate SEIKEI.BAS (stage 1/2/3 variants) for EhBASIC X68K.
Stage1: mechanical only. Stage2: +expr/dialect. Stage3: +wrapper/VCC_RET.
Final deliverable is stage3. Output CRLF (stdin preload needs CRLF)."""
import sys
from pathlib import Path
HERE=Path(__file__).parent
ROOT=HERE.parent
STAGE=int(sys.argv[1]) if len(sys.argv)>1 else 3
IO=sys.argv[2] if len(sys.argv)>2 else "human"  # human|sim
# kernel2.bin is generated, not shipped: build it from kernel/kernel2.s
#   python3 tools/asm68k2.py kernel/kernel2.s --bin tools/kernel2.bin
kpath=HERE/"kernel2.bin"
if IO=="human" and not kpath.exists():
    sys.exit(f"{kpath} not found; generate it first:\n"
             "  python3 tools/asm68k2.py kernel/kernel2.s --bin tools/kernel2.bin")
kernel=kpath.read_bytes() if kpath.exists() else b""
# Wrapper fixed DATA: recovered from the shipped basic/SEIKEI.BAS
# (string DATA = HEADER 6 + wrapper + TAIL 16), so regeneration
# needs no shaped EhBASIC input file.
import re as _re
_data=[m.group(1) for ln in (ROOT/"basic/SEIKEI.BAS").read_text().splitlines()
       if (m:=_re.match(r'\d+ DATA "(.*)"$', ln))]
wrapper=_data[6:-16]
assert wrapper and wrapper[0]=="VEC_OUT", "wrapper DATA not found in basic/SEIKEI.BAS"
HEADER=["NOVAR EQU 0","FLASH_SUPPORT EQU 0","NOBRK EQU 0"," CPU 68000"," SUPMODE ON"," ORG $00000000"]
TAIL=["INPOS"," DC.L 0","INLEN"," DC.L 0","INMODE"," DC.B 0","PBFLAG"," DC.B 0","PBBYTE"," DC.B 0"," DC.B 0","RAM_BLOCK"," DS.B $40000","INBUF"," DS.B 65536"," END CODE_START"]
TOKEN=[
 (" CMP.W #(IBUFFE-IBUFFS-1),D1"," CMP.W #255,D1"),
 (" CMP.B #(TK_DATA-$3A),D0"," CMP.B #73,D0"),
 (" SUB.B #(TK_REM-$3A),D0"," SUB.B #85,D0"),
 (" CMP.B #(TK_TAB-$80),D0"," CMP.B #40,D0"),
 (" ADD.B #(TK_GT-TK_PLUS),D0"," ADD.B #10,D0"),
 (" MOVEQ #(TK_LT-TK_PLUS)*4,D1"," MOVEQ #48,D1"),
 (" MOVEQ #(TK_GT-TK_PLUS)*4,D1"," MOVEQ #40,D1"),
 (" MOVE.W #(TK_EQUAL-TK_PLUS)*4,D1"," MOVE.W #44,D1"),
 (" ADDQ.W #(SSTRL-SVARL),A0"," ADDQ.W #4,A0"),
]
SPECIAL=[
 (" MOVEQ #TK_ELSE,D3"," MOVE.B #TK_ELSE,D3"),
 (" MOVEQ #TK_IF,D4"," MOVE.B #TK_IF,D4"),
 (" BCC.S LAB_185E"," BCC LAB_185E"),
 (" ADD.B #8,D0"," ADDQ.B #8,D0"),
 (" SUB.B #1,NUMEXP(A3)"," SUBQ.B #1,NUMEXP(A3)"),
 (" MOVE. D2,D6"," MOVE.W D2,D6"),
 (" MOVE.L #1<<30,D1"," MOVE.L #1073741824,D1"),
 ("LAB_CN DC.B 'Can''t continue',$00","LAB_CN DC.B \"Can't continue\",$00"),
]

lines=[]
def emit(no,text): lines.append((no,text))

# ---- main ----
emit(1000,"REM SEIKEI.BAS: LEE 3.52 ORIGINAL")
emit(1002,"REM -> SLOT6.TXT (ASMX-H INPUT).")
emit(1004,f"REM STAGE {STAGE} (2026-12-23).")
emit(1006,"REM IN: BASIC68K.INC + .ASM")
emit(1008,"REM OUT: SLOT6.TXT. IO="+IO.upper()+".")
if IO=="human":
    emit(1010,"REM -- IO INIT (HUMAN: KERNEL2)")
    emit(1020,"KQ=RAMBASE+261120: MQ=KQ+1024: BQ=KQ+1280")
    emit(1030,f"FOR I=0 TO {len(kernel)-1}: READ B: POKE KQ+I,B: NEXT")
    emit(1040,f"KS=0: FOR I=0 TO {len(kernel)-1}: KS=KS+PEEK(KQ+I): NEXT")
    emit(1050,f"IF KS={sum(kernel)} THEN 1060")
    emit(1055,'PRINT "KERNEL SUM BAD";KS: END')
    emit(1060,"LOKE RAMBASE+8,KQ")
else:
    emit(1010,"REM -- IO INIT (SIM: TAPE PORTS)")
    emit(1020,"INSL=6")
emit(1065,"OL=0: IL=0")
emit(1070,'N$="SLOT6.TXT": CM=8: GOSUB 9000')
emit(1080,"FOR I=1 TO 6: READ O$: GOSUB 8000: NEXT")
emit(1090,'PRINT "HEADER DONE"')
# inc phase
emit(1100,'N$="BASIC68K.INC": CM=7: GOSUB 9000')
emit(1110,"IS=0")
emit(1120,"GOSUB 7000: IF EF=1 THEN 1400")
emit(1130,"IL=IL+1: IF (IL AND 255)=0 THEN GC=FRE(0)")
emit(1140,"GOSUB 5000: IF M$=\"\" THEN 1120")
emit(1150,'IF M$=" OFFSET 0" THEN O$=" ORG $0000": GOSUB 8000: GOTO 1120')
emit(1160,'IF LEFT$(M$,9)="FILE_BYTE" THEN 1250')
emit(1170,'IF LEFT$(M$,7)="FILE_ID" THEN 1250')
emit(1180,'IF M$=" DC.W 0" AND IS=1 THEN 1120')
emit(1190,'IF M$=" ORG" THEN 1120')
emit(1200,'IF LEFT$(M$,8)="RAM_ADDR" THEN 1280')
emit(1210,'IF LEFT$(M$,8)="RAM_SIZE" THEN 1280')
if STAGE>=2: emit(1220,"GOSUB 6000")
emit(1230,"O$=M$: GOSUB 8000: GOTO 1120")
emit(1250,'IF IS=0 THEN O$=" ALIGN 2": GOSUB 8000: IS=1')
emit(1260,"GOTO 1120")
emit(1280,'IF IS<2 THEN O$="RAM_SIZE EQU $40000": GOSUB 8000: IS=2')
emit(1290,"GOTO 1120")
emit(1400,'O$=" ORG $00000000": GOSUB 8000')
emit(1410,'PRINT "INC DONE, LINES";OL')
if STAGE>=3:
    emit(1420,"FOR I=1 TO 150: READ O$: GOSUB 8000: NEXT")
    emit(1430,'PRINT "WRAPPER DONE"')
# asm phase: skip to LAB_COLD
emit(1500,'N$="BASIC68K.ASM": CM=7: GOSUB 9000')
emit(1510,"GOSUB 7000: IF EF=1 THEN 2900")
emit(1520,"IL=IL+1: GOSUB 5000")
emit(1530,'IF M$<>"LAB_COLD" THEN 1510')
emit(1540,"SK=0: VC=0: F5=0: O$=M$: GOSUB 8000")
emit(1600,"GOSUB 7000: IF EF=1 THEN 2000")
emit(1610,"IL=IL+1: IF (IL AND 255)=0 THEN GC=FRE(0)")
emit(1620,"IF (IL AND 1023)=0 THEN PRINT \"IN\";IL;\" OUT\";OL")
emit(1630,"GOSUB 5000: IF M$=\"\" THEN 1600")
emit(1640,'IF LEFT$(M$,6)=" IFEQ " THEN SK=0: GOTO 1600')
emit(1650,'IF LEFT$(M$,6)=" IFNE " THEN SK=1: GOTO 1600')
emit(1660,'IF M$=" ENDC" THEN SK=0: GOTO 1600')
emit(1670,'IF SK=1 AND M$<>" BEQ.S LAB_INCT" THEN 1600')
emit(1680,'IF LEFT$(M$,5)=" END " THEN 2000')
emit(1690,'IF M$=" END" THEN 2000')
if STAGE>=2:
    emit(1700,'IF M$=" MOVEQ #5,D0" AND F5=0 THEN F5=1: M$=" MOVEQ #$05,D0": GOTO 1800')
    emit(1710,"GOSUB 6000")
emit(1800,"O$=M$: GOSUB 8000")
emit(1810,'IF M$="VEC_CC" THEN VC=1: GOTO 1600')
if STAGE>=3:
    emit(1820,'IF VC=1 AND M$=" JSR V_INPT(A3)" THEN VC=0: O$="VCC_RET": GOSUB 8000')
emit(1830,"GOTO 1600")
emit(2000,f"FOR I=1 TO {len(TAIL)}: READ O$: GOSUB 8000: NEXT")
emit(2010,"GOSUB 9100")
emit(2020,'PRINT "SEIKEI DONE: ";OL;" LINES TO SLOT6.TXT"')
emit(2030,"END")
emit(2900,'PRINT "LAB_COLD NOT FOUND": END')

# ---- 5000 mech transform L$ -> M$ ----
emit(5000,"REM ===== MECH: COMMENT/UPPER/WS")
emit(5010,'M$="": Q=0: PW=1: LL=LEN(L$): LW=0')
emit(5020,"IF LL=0 THEN RETURN")
emit(5030,"C=ASC(LEFT$(L$,1)): IF C=32 OR C=9 THEN LW=1")
emit(5040,"J=1")
emit(5050,"IF J>LL THEN 5400")
emit(5060,"C=ASC(MID$(L$,J,1))")
emit(5070,"IF Q<>0 THEN 5200")
emit(5080,"IF C=39 OR C=34 THEN Q=C: M$=M$+CHR$(C): PW=0: J=J+1: GOTO 5050")
emit(5090,"IF C=42 AND PW=1 THEN 5400")
emit(5100,"IF C=32 OR C=9 THEN 5150")
emit(5110,"IF C>=97 AND C<=122 THEN C=C-32")
emit(5120,"M$=M$+CHR$(C): PW=0: J=J+1: GOTO 5050")
emit(5150,'IF M$<>"" AND RIGHT$(M$,1)<>" " THEN M$=M$+" "')
emit(5160,"PW=1: J=J+1: GOTO 5050")
emit(5200,"M$=M$+CHR$(C)")
emit(5210,"IF C<>Q THEN PW=0: J=J+1: GOTO 5050")
emit(5220,"IF Q<>39 OR J>=LL THEN 5230")
emit(5225,"IF ASC(MID$(L$,J+1,1))=39 THEN M$=M$+CHR$(39): J=J+2: PW=0: GOTO 5050")
emit(5230,"Q=0: PW=0: J=J+1: GOTO 5050")
emit(5400,'IF M$="" THEN RETURN')
emit(5410,'IF RIGHT$(M$,1)=" " THEN M$=LEFT$(M$,LEN(M$)-1): GOTO 5400')
emit(5420,'IF LW=1 THEN M$=" "+M$')
emit(5430,"RETURN")

# ---- 6000 expr/dialect (stage>=2) ----
if STAGE>=2:
    emit(6000,"REM ===== EXPR/DIALECT (STAGE2)")
    n=6010
    for a,b in TOKEN+SPECIAL:
        if '"' in b:
            emit(n,f'IF M$="{a}" THEN M$="LAB_CN DC.B "+CHR$(34)+"Can\'t continue"+CHR$(34)+",$00": RETURN')
        else:
            emit(n,f'IF M$="{a}" THEN M$="{b}": RETURN')
        n+=10
    # MOVEQ #$8x.. -> MOVE.B
    emit(n,'IF LEFT$(M$,9)=" MOVEQ #$" THEN 6300'); n+=10
    emit(n,"GOTO 6400"); n+=10
    emit(6300,"C=ASC(MID$(M$,10,1))")
    emit(6305,'IF MID$(M$,12,1)<>"," THEN RETURN')
    emit(6310,'IF C>=56 AND C<=70 THEN M$=" MOVE.B #"+MID$(M$,9,LEN(M$)-8)')
    emit(6320,"RETURN")
    # << shift
    emit(6400,"REM -- N<<S DECIMAL")
    emit(6410,"P=0: FOR J=1 TO LEN(M$)-1: IF MID$(M$,J,2)=\"<<\" THEN P=J: J=LEN(M$): NEXT: GOTO 6430")
    emit(6420,"NEXT: GOTO 6600")
    emit(6430,"A=P-1: V=0: D=1")
    emit(6440,"IF A<1 THEN 6500")
    emit(6450,"C=ASC(MID$(M$,A,1)): IF C<48 OR C>57 THEN 6500")
    emit(6460,"V=V+(C-48)*D: D=D*10: A=A-1: GOTO 6440")
    emit(6500,"S=0: B=P+2")
    emit(6510,"IF B>LEN(M$) THEN 6550")
    emit(6520,"C=ASC(MID$(M$,B,1)): IF C<48 OR C>57 THEN 6550")
    emit(6530,"S=S*10+(C-48): B=B+1: GOTO 6510")
    emit(6550,"FOR J=1 TO S: V=V*2: NEXT")
    emit(6560,'V$=STR$(V): IF LEFT$(V$,1)=" " THEN V$=MID$(V$,2,LEN(V$)-1)')
    emit(6565,"M$=LEFT$(M$,A)+V$+MID$(M$,B,LEN(M$)-B+1)")
    emit(6570,"RETURN")
    # >>N hex shift (string nibble shift, exact)
    emit(6600,"REM -- $HEX>>N (N=2)")
    emit(6610,"P=0: FOR J=1 TO LEN(M$)-1: IF MID$(M$,J,2)=\">>\" THEN P=J: J=LEN(M$): NEXT: GOTO 6630")
    emit(6620,"NEXT: RETURN")
    emit(6630,"A=P-1")
    emit(6640,"IF A<1 THEN RETURN")
    emit(6650,"C=ASC(MID$(M$,A,1))")
    emit(6660,"IF (C>=48 AND C<=57) OR (C>=65 AND C<=70) THEN A=A-1: GOTO 6640")
    emit(6670,'IF MID$(M$,A,1)<>"$" THEN RETURN')
    emit(6680,'H$="": CY=0')
    emit(6690,"FOR J=A+1 TO P-1: C=ASC(MID$(M$,J,1)): V=C-48: IF C>=65 THEN V=C-55")
    emit(6700,"V=V+CY*16: CY=V-4*INT(V/4): V=INT(V/4)")
    emit(6710,"IF V<10 THEN H$=H$+CHR$(48+V): GOTO 6730")
    emit(6720,"H$=H$+CHR$(55+V)")
    emit(6730,"NEXT")
    emit(6740,"M$=LEFT$(M$,A)+H$+MID$(M$,P+3,LEN(M$)-P-2)")
    emit(6750,"RETURN")

# ---- IO LAYER (swap region): 7000 READLN / 8000 WRITE / 9000 OPEN / 9100 CLOSE ----
if IO=="human":
    emit(7000,"REM ===== READLN VIA KERNEL")
    emit(7010,'L$="": EF=0')
    emit(7020,"POKE MQ,6: X=USR(0)")
    emit(7030,"KC=LEEK(MQ+4): KS=DEEK(MQ+8)")
    emit(7040,"IF KC=0 THEN 7070")
    emit(7050,"FOR KJ=0 TO KC-1: L$=L$+CHR$(PEEK(BQ+KJ)): NEXT")
    emit(7060,"IF KS=2 THEN 7020")
    emit(7070,"IF KS=1 AND KC=0 THEN EF=1")
    emit(7080,"RETURN")
    emit(8000,"REM ===== WRITE O$ + LF (KERNEL)")
    emit(8010,"FOR KJ=1 TO LEN(O$): POKE MQ,4: POKE MQ+3,ASC(MID$(O$,KJ,1)): X=USR(0): NEXT")
    emit(8020,"POKE MQ,4: POKE MQ+3,10: X=USR(0): OL=OL+1: RETURN")
    emit(9000,"REM ===== OPEN NAMED N$ CM=7/8")
    emit(9010,"FOR KJ=1 TO LEN(N$): POKE BQ+KJ-1,ASC(MID$(N$,KJ,1)): NEXT")
    emit(9020,"POKE BQ+LEN(N$),0: POKE MQ,CM: X=USR(0)")
    emit(9030,"IF PEEK(MQ+2)=0 THEN RETURN")
    emit(9040,'PRINT "OPEN ERR ";PEEK(MQ+2);" ";N$: END')
    emit(9100,"REM ===== CLOSE (KERNEL FLUSH)")
    emit(9110,"POKE MQ,5: X=USR(0): RETURN")
else:
    # SIM: paper-tape ports $80E100系, slot map INC=6 ASM=7 OUT=5
    emit(7000,"REM ===== READLN VIA TAPE (SIM)")
    emit(7010,'L$="": EF=0: TS=INSL: GOSUB 60100')
    emit(7020,"IF (PEEK($80E101) AND 1)=0 THEN 7080")
    emit(7030,"GOSUB 60500")
    emit(7040,"IF TV=10 THEN RETURN")
    emit(7050,"IF TV<>13 THEN L$=L$+CHR$(TV)")
    emit(7060,"GOTO 7020")
    emit(7080,'IF L$="" THEN EF=1')
    emit(7090,"RETURN")
    emit(8000,"REM ===== WRITE O$ + LF (TAPE)")
    emit(8010,"TS=5: GOSUB 60100")
    emit(8020,"FOR KJ=1 TO LEN(O$): TV=ASC(MID$(O$,KJ,1)): GOSUB 60400: NEXT")
    emit(8030,"TV=10: GOSUB 60400: OL=OL+1: RETURN")
    emit(9000,"REM ===== OPEN: NAME->SLOT (SIM)")
    emit(9010,'TS=5: IF N$="BASIC68K.INC" THEN TS=6')
    emit(9020,'IF N$="BASIC68K.ASM" THEN TS=7')
    emit(9030,"GOSUB 60100: IF TE<>0 THEN PRINT \"SLOT ERR\";TS: END")
    emit(9040,"IF CM=8 THEN GOSUB 60200: RETURN")
    emit(9050,"INSL=TS: GOSUB 60300: RETURN")
    emit(9100,"REM ===== CLOSE (SIM: NO-OP)")
    emit(9110,"RETURN")
    # tape library 60000 (ASM.BAS/ASMX.BAS方式)
    emit(60000,"REM ===== TAPE LIBRARY (SIM IO)")
    emit(60100,"REM TSEL TS: POKE SLOT")
    emit(60110,"POKE $80E102,TS: TE=(PEEK($80E101) AND 8)/8: RETURN")
    emit(60200,"REM TNEW")
    emit(60210,"POKE $80E103,2: RETURN")
    emit(60300,"REM TREW")
    emit(60310,"POKE $80E103,1: RETURN")
    emit(60400,"REM TPUT TV")
    emit(60410,"POKE $80E100,TV: RETURN")
    emit(60500,"REM TGET -> TV")
    emit(60510,"TV=PEEK($80E100): RETURN")

# ---- DATA: kernel, header, wrapper, tail (READ order) ----
if IO=="human":
    n=9200
    for i in range(0,len(kernel),12):
        emit(n,"DATA "+",".join(str(b) for b in kernel[i:i+12])); n+=10
n=10000
for h in HEADER:
    emit(n,f'DATA "{h}"'); n+=10
if STAGE>=3:
    for w in wrapper:
        emit(n,f'DATA "{w}"'); n+=10
for t in TAIL:
    emit(n,f'DATA "{t}"'); n+=10

lines.sort()
out="\r\n".join(f"{no} {text}" for no,text in lines)+"\r\nRUN\r\n"
name=("SEIKEI" if STAGE==3 else f"SEIKEI-STAGE{STAGE}")+("-SIM" if IO=="sim" else "")+".BAS"
dst=ROOT/"basic"/name
dst.write_bytes(out.encode())
print(dst,len(lines),"lines",len(out),"bytes")
