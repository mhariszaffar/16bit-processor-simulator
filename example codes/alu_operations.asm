/ All ALU Operations Demo
/ Demonstrates: AND, OR, XOR, ADD, SUB, MUL, DIV, MOD, CMP, PWR

        ORG  0

        LDA  A          / Load A into AC

        AND  B          / Bitwise AND
        STA  R1

        LDA  A
        OR   B          / Bitwise OR
        STA  R2

        LDA  A
        XOR  B          / Bitwise XOR
        STA  R3

        LDA  A
        ADD  B          / Addition
        STA  R4

        LDA  A
        SUB  B          / Subtraction
        STA  R5

        LDA  A
        MUL  B          / Multiplication (extended)
        STA  R6

        LDA  A
        DIV  B          / Division (extended)
        STA  R7

        LDA  A
        MOD  B          / Modulus (extended)
        STA  R8

        LDA  A
        CMP  B          / Compare (sets flags)

        LDA  BASE
        PWR  EXP        / Power: BASE ^ EXP (extended)
        STA  R9

        HLT

A,      DEC  12
B,      DEC  4
BASE,   DEC  2
EXP,    DEC  3
R1,     DEC  0
R2,     DEC  0
R3,     DEC  0
R4,     DEC  0
R5,     DEC  0
R6,     DEC  0
R7,     DEC  0
R8,     DEC  0
R9,     DEC  0

        END
