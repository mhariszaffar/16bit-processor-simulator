/ Classic Mano Machine Subtraction
/ Computes DIF = MIN - SUB using two's complement

        ORG  0

        LDA  SUB        / Load subtrahend into AC
        CMA             / Bitwise complement of AC
        INC             / AC = -SUB (two's complement negation)
        ADD  MIN        / AC = MIN - SUB
        STA  DIF        / Store result
        HLT

MIN,    DEC  5          / Minuend
SUB,    DEC  2          / Subtrahend
DIF,    DEC  0          / Result (should be 3)

        END
