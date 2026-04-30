/ Fibonacci Sequence Example
/ Computes F(0) through F(4): 0, 1, 1, 2, 3
/ Uses only the accumulator with LDA / ADD / STA

        ORG  0

        LDA  F0         / AC = F(0) = 0
        STA  PREV       / PREV = 0
        LDA  F1         / AC = F(1) = 1
        STA  CURR       / CURR = 1

        / F(2) = F(0) + F(1)
        LDA  PREV
        ADD  CURR
        STA  NEXT
        STA  F2

        / F(3) = F(1) + F(2)
        LDA  CURR
        ADD  F2
        STA  F3

        / F(4) = F(2) + F(3)
        LDA  F2
        ADD  F3
        STA  F4

        HLT

F0,     DEC  0
F1,     DEC  1
F2,     DEC  0
F3,     DEC  0
F4,     DEC  0
PREV,   DEC  0
CURR,   DEC  0
NEXT,   DEC  0

        END
