from __future__ import annotations

from typing import List, Tuple

# ═══════════════════════════════════════════════════════════════
#  OPERATIONS MAP
# ═══════════════════════════════════════════════════════════════

GROUPS: List[Tuple[str, List[Tuple[str, str]]]] = [
    ("TRANSFORM", [
        ("Reverse Text",          "reverse"),
        ("ROT13",                 "rot13"),
        ("Atbash",                "atbash"),
        ("UPPER case",            "case_UPPER"),
        ("lower case",            "case_lower"),
        ("Title Case",            "case_Title"),
        ("Swap Case",             "case_sWAP"),
        ("camelCase",             "case_camelCase"),
        ("snake_case",            "case_snake_case"),
        ("kebab-case",            "case_kebab-case"),
    ]),
    ("ENCODE / DECODE", [
        ("Base64 Encode",         "b64enc"),
        ("Base64 Decode",         "b64dec"),
        ("URL Encode",            "urlenc"),
        ("URL Decode",            "urldec"),
        ("Hex Encode",            "hexenc"),
        ("Hex Decode",            "hexdec"),
        ("Binary Encode",         "binenc"),
        ("Binary Decode",         "bindec"),
        ("Morse Encode",          "morseenc"),
        ("Morse Decode",          "morsedec"),
        ("Base32 Encode",         "b32enc"),
        ("Base32 Decode",         "b32dec"),
        ("Base85 Encode",         "b85enc"),
        ("Base85 Decode",         "b85dec"),
    ]),
    ("CRYPTANALYSIS", [
        ("Caesar Brute-Force",    "caesar"),
    ]),
    ("HASH", [
        ("MD5 Hash",              "hashmd5"),
        ("SHA-1 Hash",            "hashsha1"),
        ("SHA-256 Hash",          "hashsha256"),
        ("SHA-512 Hash",          "hashsha512"),
    ]),
    ("CLEAN", [
        ("Strip whitespace",      "clean_Strip whitespace"),
        ("Remove blank lines",    "clean_Remove blank lines"),
        ("Remove duplicates",     "clean_Remove duplicates"),
        ("Sort lines",            "clean_Sort lines"),
        ("Remove non-printable",  "clean_Remove non-printable"),
    ]),
    ("ANALYSE", [
        ("String Statistics",     "stats"),
        ("Pattern Detector",      "patterns"),
        ("Hash Identifier",       "hashid"),
        ("Index of Coincidence",  "ioc"),
    ]),
]

OP_LABELS = [label for _, ops in GROUPS for label, _ in ops]
OP_MAP    = {label: key for _, ops in GROUPS for label, key in ops}

