from __future__ import annotations


# ─── HASH SIGNATURES ─────────────────────────────────────────
HASH_SIGS = [
    (32,  "MD5"),
    (40,  "SHA-1"),
    (56,  "SHA-224"),
    (64,  "SHA-256"),
    (96,  "SHA-384"),
    (128, "SHA-512"),
    (32,  "NTLM (MD4)"),
    (60,  "bcrypt (starts $2)"),
]
