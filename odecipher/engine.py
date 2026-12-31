from __future__ import annotations

from .hashsigs import HASH_SIGS
import base64
import codecs
import hashlib
import math
import re
import urllib.parse
from typing import List, Tuple

from .freq import EN_FREQ, EN_PAIRS
from .morse import MORSE_DEC, MORSE_ENC
from .patterns import CHECKS, PATTERNS

# ═══════════════════════════════════════════════════════════════
#  ANALYSIS ENGINE
# ═══════════════════════════════════════════════════════════════

class SleuthEngine:

    @staticmethod
    def shannon_entropy(text: str) -> float:
        if not text:
            return 0.0
        freq = {c: text.count(c) / len(text) for c in set(text)}
        return -sum(p * math.log2(p) for p in freq.values() if p > 0)

    @staticmethod
    def caesar_score(text: str) -> float:
        """Score how English-like a text is (higher = more English)."""
        letters = [c for c in text.upper() if "A" <= c <= "Z"]
        if not letters:
            return 0.0
        single = sum(math.log(EN_FREQ[c]) for c in letters) / len(letters)
        pairs = [a + b for word in text.lower().split() for a, b in zip(word, word[1:])]
        return single + sum(EN_PAIRS.get(p, 0.0) for p in pairs) / max(1, len(pairs))

    @staticmethod
    def caesar_shift(text: str, shift: int) -> str:
        result = []
        for ch in text:
            if ch.isascii() and ch.isalpha():       # other alphabets stay as they are
                base = ord('a') if ch.islower() else ord('A')
                result.append(chr((ord(ch) - base + shift) % 26 + base))
            else:
                result.append(ch)
        return ''.join(result)

    @staticmethod
    def reverse(text: str) -> str:
        return text[::-1]

    @staticmethod
    def b64_encode(text: str) -> str:
        return base64.b64encode(text.encode('utf-8')).decode('ascii')

    @staticmethod
    def b64_decode(text: str) -> str:
        text = ''.join(text.split()).translate(str.maketrans('-_', '+/')).rstrip('=')   # also the URL-safe form
        # Fix padding
        missing = len(text) % 4
        if missing:
            text += '=' * (4 - missing)
        try:
            return base64.b64decode(text, validate=True).decode('utf-8', errors='replace')
        except Exception as e:
            raise ValueError(f"Invalid Base64 input: {e}")

    @staticmethod
    def rot13(text: str) -> str:
        return codecs.encode(text, 'rot_13')

    @staticmethod
    def url_encode(text: str) -> str:
        return urllib.parse.quote(text, safe='')

    @staticmethod
    def url_decode(text: str) -> str:
        return urllib.parse.unquote(text)

    @staticmethod
    def hex_encode(text: str) -> str:
        return text.encode('utf-8').hex()

    @staticmethod
    def hex_decode(text: str) -> str:
        cleaned = re.sub(r'(?i)\b0x|\\x|[\s,:;]+', '', text)
        try:
            return bytes.fromhex(cleaned).decode('utf-8', errors='replace')
        except ValueError as e:
            raise ValueError(f"Invalid hex input: {e}")

    @staticmethod
    def binary_encode(text: str) -> str:
        return ' '.join(format(byte, '08b') for byte in text.encode('utf-8'))

    @staticmethod
    def binary_decode(text: str) -> str:
        parts = text.strip().split()
        if not all(re.match(r'^[01]{8}$', p) for p in parts):
            raise ValueError("Input must be space-separated 8-bit binary strings (e.g. 01001000 01101001).")
        try:
            return bytes(int(p, 2) for p in parts).decode('utf-8', errors='replace')
        except Exception as e:
            raise ValueError(f"Invalid binary input: {e}")

    @staticmethod
    def morse_encode(text: str) -> str:
        result = []
        for ch in text.upper():
            if ch in MORSE_ENC:
                result.append(MORSE_ENC[ch])
            else:
                result.append('?')
        return ' '.join(result)

    @staticmethod
    def morse_decode(text: str) -> str:
        words = text.strip().split(' / ')
        decoded = []
        for word in words:
            chars = word.strip().split()
            for c in chars:
                decoded.append(MORSE_DEC.get(c, '?'))
            decoded.append(' ')
        return ''.join(decoded).strip()

    @staticmethod
    def hash_md5(text: str) -> str:
        h = hashlib.md5(text.encode('utf-8')).hexdigest()
        return f"MD5:\n{h}"

    @staticmethod
    def hash_sha1(text: str) -> str:
        h = hashlib.sha1(text.encode('utf-8')).hexdigest()
        return f"SHA-1:\n{h}"

    @staticmethod
    def hash_sha256(text: str) -> str:
        h = hashlib.sha256(text.encode('utf-8')).hexdigest()
        return f"SHA-256:\n{h}"

    @staticmethod
    def caesar_brute(text: str) -> List[Tuple[int, str, float]]:
        results = []
        for shift in range(1, 26):
            dec   = SleuthEngine.caesar_shift(text, shift)
            score = SleuthEngine.caesar_score(dec)
            results.append((shift, dec, score))
        return sorted(results, key=lambda x: -x[2])

    @staticmethod
    def string_stats(text: str) -> str:
        chars   = len(text)
        words   = len(text.split()) if text.strip() else 0
        lines   = text.count('\n') + (1 if text else 0)
        letters = sum(c.isalpha() for c in text)
        digits  = sum(c.isdigit() for c in text)
        spaces  = sum(c.isspace() for c in text)
        unique  = len(set(text))
        entropy = SleuthEngine.shannon_entropy(text)
        utf8    = len(text.encode('utf-8'))

        freq = sorted(
            [(c, text.count(c)) for c in set(text) if not c.isspace()],
            key=lambda x: -x[1])[:10]

        lines_out = [
            f"Characters    : {chars}",
            f"Words         : {words}",
            f"Lines         : {lines}",
            f"Letters       : {letters}",
            f"Digits        : {digits}",
            f"Spaces        : {spaces}",
            f"Unique chars  : {unique}",
            f"UTF-8 bytes   : {utf8}",
            f"Shannon entropy: {entropy:.4f} bits/char",
            "",
            "Top 10 characters:",
        ]
        for ch, cnt in freq:
            bar = '█' * min(cnt, 40)
            lines_out.append(f"  {repr(ch):<6} {cnt:>5}  {bar}")
        return '\n'.join(lines_out)

    @staticmethod
    def pattern_detect(text: str) -> str:
        lines = ["Pattern detection results:\n"]
        any_found = False
        for name, pattern in PATTERNS.items():
            matches = [m for m in pattern.findall(text) if name not in CHECKS or CHECKS[name](m)]
            if matches:
                any_found = True
                unique_m = list(dict.fromkeys(matches))
                lines.append(f"[{name}]  — {len(matches)} match(es)")
                for m in unique_m[:10]:
                    lines.append(f"    {m}")
                if len(unique_m) > 10:
                    lines.append(f"    ... and {len(unique_m) - 10} more")
                lines.append("")
        if not any_found:
            lines.append("No patterns detected.")
        return '\n'.join(lines)

    @staticmethod
    def hash_identify(text: str) -> str:
        text = text.strip()
        lines = [
            f"Input   : {text[:60]}{'...' if len(text) > 60 else ''}",
            f"Length  : {len(text)} chars",
            "",
        ]
        is_hex = bool(text) and all(c in '0123456789abcdefABCDEF' for c in text)
        lines.append(f"Hex-only chars : {'Yes' if is_hex else 'No'}")
        matched = False
        if is_hex:
            for ln, name in HASH_SIGS:
                if len(text) == ln:
                    lines.append(f"Possible type  : {name}")
                    matched = True
        if text.startswith('$2') and len(text) == 60:
            lines.append("Possible type  : bcrypt")
            matched = True
        if text.startswith('$6$'):
            lines.append("Possible type  : SHA-512 crypt (Linux shadow)")
            matched = True
        for start, name in [("$y$", "yescrypt (Linux shadow)"), ("$5$", "SHA-256 crypt (Linux shadow)"),
                            ("$1$", "MD5 crypt (Linux shadow)"), ("$argon2", "Argon2")]:
            if text.startswith(start):
                lines.append("Possible type  : " + name)
                matched = True
        if not matched:
            if not is_hex and len(text) < 20:
                lines.append("Likely         : Plaintext or short hash")
            else:
                lines.append("Likely         : Unknown / custom hash format")
        return '\n'.join(lines)

    @staticmethod
    def atbash(text: str) -> str:
        out = []
        for ch in text:
            if "a" <= ch <= "z":
                out.append(chr(ord("z") - (ord(ch) - ord("a"))))
            elif "A" <= ch <= "Z":
                out.append(chr(ord("Z") - (ord(ch) - ord("A"))))
            else:
                out.append(ch)
        return "".join(out)

    @staticmethod
    def b32_encode(text: str) -> str:
        return base64.b32encode(text.encode("utf-8")).decode()

    @staticmethod
    def b32_decode(text: str) -> str:
        text = "".join(text.split()).upper().rstrip("=")
        try:
            return base64.b32decode(text + "=" * (-len(text) % 8)).decode("utf-8", "replace")
        except ValueError as e:
            raise ValueError(f"Invalid Base32 input: {e}")

    @staticmethod
    def b85_encode(text: str) -> str:
        return base64.b85encode(text.encode("utf-8")).decode()

    @staticmethod
    def b85_decode(text: str) -> str:
        return base64.b85decode(text.strip().encode()).decode("utf-8", "replace")

    @staticmethod
    def hash_sha512(text: str) -> str:
        return "SHA-512:\n" + hashlib.sha512(text.encode("utf-8")).hexdigest()

    @staticmethod
    def index_of_coincidence(text: str) -> str:
        from collections import Counter
        letters = [c.lower() for c in text if c.isalpha()]
        n = len(letters)
        if n < 2:
            return "Index of Coincidence: need at least 2 letters of input."
        counts = Counter(letters)
        ic = sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))
        lines = [
            f"Letters analysed      : {n}",
            f"Index of Coincidence  : {ic:.4f}",
            "",
            "Reference: English plaintext ~0.0667, random text ~0.0385.",
            "",
        ]
        if ic > 0.060:
            guess = "Monoalphabetic cipher or plaintext (English-like distribution)."
        elif ic > 0.045:
            guess = "Likely monoalphabetic substitution / transposition."
        else:
            guess = "Polyalphabetic (Vigenere-like) or random data."
        lines.append("Assessment : " + guess)
        return "\n".join(lines)

    @staticmethod
    def case_transform(text: str, mode: str) -> str:
        if mode == "UPPER":      return text.upper()
        if mode == "lower":      return text.lower()
        if mode == "Title":      return text.title()
        if mode == "sWAP":       return text.swapcase()
        if mode == "camelCase":
            words = text.split()
            if not words:
                return text
            return words[0].lower() + ''.join(w.title() for w in words[1:])
        if mode == "snake_case":
            return re.sub(r'\s+', '_', text.lower().strip())
        if mode == "kebab-case":
            return re.sub(r'\s+', '-', text.lower().strip())
        return text

    @staticmethod
    def clean_text(text: str, mode: str) -> str:
        if mode == "Strip whitespace":
            return '\n'.join(l.strip() for l in text.splitlines())
        if mode == "Remove blank lines":
            return '\n'.join(l for l in text.splitlines() if l.strip())
        if mode == "Remove duplicates":
            seen, out = set(), []
            for l in text.splitlines():
                if l not in seen:
                    seen.add(l)
                    out.append(l)
            return '\n'.join(out)
        if mode == "Sort lines":
            return '\n'.join(sorted(text.splitlines()))
        if mode == "Remove non-printable":
            return ''.join(c for c in text if c.isprintable() or c == '\n')
        return text
