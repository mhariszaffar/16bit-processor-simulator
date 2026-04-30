/ Subroutine Demo using BSA (Branch and Save Address)
/ Shows full call/return cycle

        ORG  0

        LDA  X          / Load value into AC
        BSA  DOUBLE     / Call DOUBLE subroutine — saves return address at DOUBLE, jumps to DOUBLE+1
        STA  RESULT     / Store doubled result
        HLT

/ --- Subroutine: DOUBLE ---
/ Doubles the value in AC
/ Return address is stored at DOUBLE, routine starts at DOUBLE+1

DOUBLE, HEX  0          / Reserved for return address (BSA stores PC here)
        CLA             / Clear AC (example: subroutine does its own work)
        ADD  X          / Load X
        ADD  X          / AC = X + X = 2X
        BUN  I DOUBLE   / Indirect branch back to saved return address

X,      DEC  7
RESULT, DEC  0

        END
