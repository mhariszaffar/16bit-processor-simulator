/ Addressing Modes Demo
/ Shows Direct vs. Indirect addressing on the same data

        ORG  0

        / Direct Addressing: address field holds address of operand
        LDA  VAL        / AC = contents of memory[VAL]
        STA  DIR_RES

        / Indirect Addressing: address field holds address of a pointer
        LDA  I  PTR     / AC = contents of memory[memory[PTR]]
        STA  IND_RES

        HLT

VAL,    DEC  42         / The actual data value
PTR,    HEX  010        / Pointer — holds the address of VAL (0x010 = 16 decimal)
DIR_RES, DEC 0          / Result from direct access
IND_RES, DEC 0          / Result from indirect access

        END
