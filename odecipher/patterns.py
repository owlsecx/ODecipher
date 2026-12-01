from __future__ import annotations

import re

# ─── REGEX PATTERNS ──────────────────────────────────────────
PATTERNS = {
    "Email":       re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'),
    "IPv4":        re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b'),
    "IPv6":        re.compile(r'(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}'),
    "URL":         re.compile(r'https?://[^\s<>"\']+'),
    "MD5":         re.compile(r'\b[a-fA-F0-9]{32}\b'),
    "SHA1":        re.compile(r'\b[a-fA-F0-9]{40}\b'),
    "SHA256":      re.compile(r'\b[a-fA-F0-9]{64}\b'),
    "Base64":      re.compile(r'(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=|[A-Za-z0-9+/]{4})'),
    "Credit Card": re.compile(r'\b(?:\d{4}[- ]?){3}\d{4}\b'),
    "Phone":       re.compile(r'\+?[\d\s\-().]{7,15}'),
    "JWT":         re.compile(r'eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+'),
    "Private Key": re.compile(r'-----BEGIN [A-Z ]+PRIVATE KEY-----'),
}

