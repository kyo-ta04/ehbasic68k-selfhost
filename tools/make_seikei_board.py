#!/usr/bin/env python3
"""Generate SEIKEI-BOARD.BAS (SIM tape IO) from SEIKEI-SIM.BAS by wrapper swap."""
from pathlib import Path
HERE=Path(__file__).parent; ROOT=HERE.parent
src=(ROOT/'basic/SEIKEI-SIM.BAS').read_bytes().decode().splitlines()
# Wrapper fixed DATA: recovered from the shipped basic/SEIKEI-BOARD.BAS
# (string DATA = HEADER 9 + wrapper + TAIL 1; the MOVEQ #$08 form is
# already applied there), so regeneration needs no shaped input file.
import re as _re
_data=[m.group(1) for ln in (ROOT/'basic/SEIKEI-BOARD.BAS').read_text().splitlines()
       if (m:=_re.match(r'\d+ DATA "(.*)"$', ln))]
wrapper=[l.replace('MOVEQ #$2E,D7','MOVEQ #$08,D7') for l in _data[9:-1]]
assert wrapper and wrapper[0].startswith('ACIAC'), "wrapper DATA not found"
HEADER=["NOVAR EQU 0","FLASH_SUPPORT EQU 0","NOBRK EQU 0"," CPU 68000"," SUPMODE ON"," ORG $00000000","INIVEC"," DC.L RAM_ADDR+RAM_BASE"," DC.L CODE_START"]
TAIL=[" END CODE_START"]
out=[]
for line in src:
    if not line[:1].isdigit(): continue
    no=int(line.split(' ',1)[0])
    if 10000<=no<60000: continue
    if no==1002: line='1002 REM -> BOARD INPUT (ASM.BAS).'
    if no==1008: line='1008 REM OUT: SLOT5. IO=SIM BOARD.'
    if no==1070: line='1070 N$="BOARD352.TXT": CM=8: GOSUB 9000'
    if no==1080: line=f'1080 FOR I=1 TO {len(HEADER)}: READ O$: GOSUB 8000: NEXT'
    if no==1280: line='1280 IF IS<2 THEN O$="RAM_ADDR EQU $08000": GOSUB 8000: O$="RAM_SIZE EQU $40000": GOSUB 8000: IS=2'
    if no==1400: line='1400 O$=" ORG $0000C0": GOSUB 8000'
    if no==1420: line=f'1420 FOR I=1 TO {len(wrapper)}: READ O$: GOSUB 8000: NEXT'
    if no==1820: continue
    if no==2000: line=f'2000 FOR I=1 TO {len(TAIL)}: READ O$: GOSUB 8000: NEXT'
    if no==2020: line='2020 PRINT "SEIKEI-BOARD DONE: ";OL;" LINES TO SLOT5"'
    out.append(line)
n=10000
for h in HEADER+wrapper+TAIL:
    out.append(f'{n} DATA "{h}"'); n+=10
out.sort(key=lambda l:int(l.split(' ',1)[0]))
out.append('RUN')
dst=ROOT/'basic/SEIKEI-BOARD.BAS'
dst.write_bytes(('\r\n'.join(out)+'\r\n').encode())
print(dst,len(out),'lines',dst.stat().st_size,'wrapper',len(wrapper))
