from __future__ import annotations

import ipaddress
import re

# ─── REGEX PATTERNS ──────────────────────────────────────────
PATTERNS = {
    "Email":       re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+'),
    "IPv4":        re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b'),
    "IPv6":        re.compile(r'(?<![0-9a-fA-F:.])(?:[0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}(?![0-9a-fA-F:])'),
    "URL":         re.compile(r'https?://[^\s<>"\']+'),
    "MD5":         re.compile(r'\b[a-fA-F0-9]{32}\b'),
    "SHA1":        re.compile(r'\b[a-fA-F0-9]{40}\b'),
    "SHA256":      re.compile(r'\b[a-fA-F0-9]{64}\b'),
    "Base64":      re.compile(r'(?<![A-Za-z0-9+/=])(?:[A-Za-z0-9+/]{4}){2,}(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?(?![A-Za-z0-9+/=])'),
    "Credit Card": re.compile(r'\b(?:\d{4}[- ]?){3}\d{4}\b'),
    "Phone":       re.compile(r'(?<![\w.])\+?\(?\d[\d \-().]{5,17}\d(?![\w.])'),
    "JWT":         re.compile(r'eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+'),
    "Private Key": re.compile(r'-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----'),
}


def _is_ip(text: str) -> bool:
    try:
        ipaddress.ip_address(text)
        return True
    except ValueError:
        return False


def _is_base64(text: str) -> bool:
    """A long word is no Base64: ask for padding, digits or signs next to both cases."""
    if text.endswith("="):
        return True
    return len(text) >= 16 and len(set(text)) > 6 and not re.fullmatch(r"[0-9a-fA-F]+", text) and all(
        re.search(p, text) for p in ("[a-z]", "[A-Z]", "[0-9+/]"))


def _is_card(text: str) -> bool:
    """The check digit of a card number (Luhn) must be right."""
    digits = [int(c) for c in text if c.isdigit()][::-1]
    return sum(digits[0::2]) % 10 == -sum(sum(divmod(2 * d, 10)) for d in digits[1::2]) % 10


def _is_phone(text: str) -> bool:
    return 7 <= sum(c.isdigit() for c in text) <= 15 and not re.fullmatch(r"\d+(?:\.\d+){3}", text) and not re.match(r"\d{4}-\d\d-\d\d", text) and (
        text.startswith("+") or bool(re.search(r"[ \-().]", text)))


# a hit of these patterns counts only if this says yes
CHECKS = {"IPv4": _is_ip, "IPv6": _is_ip, "Base64": _is_base64, "Credit Card": _is_card, "Phone": _is_phone}
