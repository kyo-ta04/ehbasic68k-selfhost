* RDLNUSR: USR line-reader kernel for ASM.BAS Ver 1.1 (Plan A).
* Reads ONE line from the currently selected tape (slot chosen by
* the BASIC side via TSEL/TREW) into a fixed buffer at $30100.
* CR bytes are skipped; LF terminates the line (not stored).
* Mailbox: $30080 LONG count (bytes stored), $30084 WORD status:
*   0 = LF-terminated, 1 = EOF (count may be >0 for a final
*   unterminated line; count=0 + status=1 is READLN's EF=1),
*   2 = buffer full (255 bytes, more of the line remains).
* Called with X=USR(0) after LOKE $8408,$30000. Returns via RTS.
        ORG     $30000
RDLN    LEA     $30100,A2
        MOVEQ   #0,D2
        MOVEQ   #1,D3
LOOP    BTST    #0,$80E101
        BEQ.S   DONE
        MOVE.B  $80E100,D0
        CMP.B   #13,D0
        BEQ.S   LOOP
        CMP.B   #10,D0
        BEQ.S   LF
        MOVE.B  D0,(A2)+
        ADDQ.W  #1,D2
        CMP.W   #255,D2
        BCS.S   LOOP
        MOVEQ   #2,D3
        BRA.S   DONE
LF      MOVEQ   #0,D3
DONE    MOVE.L  D2,$30080
        MOVE.W  D3,$30084
        RTS
        END
