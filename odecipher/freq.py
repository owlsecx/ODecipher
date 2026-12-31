from __future__ import annotations


# ─── ENGLISH LETTER FREQ (for IC / caesar scoring) ───────────
EN_FREQ = {
    'E':12.70,'T':9.06,'A':8.17,'O':7.51,'I':6.97,'N':6.75,
    'S':6.33,'H':6.09,'R':5.99,'D':4.25,'L':4.03,'C':2.78,
    'U':2.76,'M':2.41,'W':2.36,'F':2.23,'G':2.02,'Y':1.97,
    'P':1.93,'B':1.49,'V':0.98,'K':0.77,'J':0.15,'X':0.15,
    'Q':0.10,'Z':0.07,
}

# the most common pairs of letters, most common first
EN_PAIRS = {pair: 1.6 * (1 - i / 60) for i, pair in enumerate(
    "th he in er an re on at en nd ti es or te of ed is it al ar st to nt ng se ha as ou io le "
    "ve co me de hi ri ro ic ne ea ra ce li ch ll be ma si om ur".split())}
