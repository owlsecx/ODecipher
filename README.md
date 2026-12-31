<h1 align="center">🦉 ODecipher</h1>

<p align="center"><b>Text Sleuth & Cryptanalysis Suite</b><br/>
38 operations · Base32/64/85 · Atbash · Morse · hashing · pattern & IOC analysis · Caesar brute-force</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-OForensics-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/ODecipher/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED TESTING ONLY** — Use ODecipher only against data you own or
> have explicit written permission to analyse. Unauthorised use is illegal.

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems and data you own or have
> explicit written permission to assess. Unauthorised use is illegal.

## 📌 Overview

> 🔓 **ODecipher is fully open source.** The complete source code is published in
> this repository under the GNU GPL-3.0. Nothing is hidden: read it, build it, audit it.

ODecipher is a desktop workbench for text forensics and classical cryptanalysis.
It takes a string — a suspicious blob, a CTF fragment, an encoded token — and
lets you run 38 operations against it: reverse, ROT13, Atbash and case transforms, Base32 /
Base64 / Base85, URL, hex, binary and Morse encode/decode, MD5 / SHA-1 /
SHA-256 / SHA-512, Caesar brute-force ranked by English letter frequency,
string statistics and Shannon entropy, a pattern detector (emails, IPs, URLs,
hashes, JWTs, private keys) and Index of Coincidence. Every run is logged, and
the history exports to TXT or JSON. The UI is a dark-themed tkinter desktop
app, with live input stats and a keyboard shortcut to run (Ctrl+Enter) or
clear (Ctrl+L).

---

## 💭 Why I built this

Encoded or obfuscated strings show up constantly in forensics and CTF work, and
the usual response is a pile of one-off commands — `base64 -d`, a hex conversion,
a Caesar loop, a regex for emails — each in a different tool. I wanted one
workbench that holds the operations I actually use, shows live entropy and
stats on the input, brute-forces a Caesar cipher with a real English-frequency
score, and keeps a history I can export. That is ODecipher.

— Khaled.s.Haddad

---

## ✨ Features

- **Desktop workbench** (tkinter) with an OwlSec dark theme
- **38 operations** across transform, encode/decode, cryptanalysis, hash, clean and analyse
- **Encode / decode** — Base64, Base32, Base85, URL, hex, binary, Morse
- **Transforms** — reverse, ROT13, Atbash, UPPER / lower / Title / Swap / camelCase / snake_case / kebab-case
- **Caesar brute-force** — all 25 shifts, ranked by English letter-frequency score
- **Hashing** — MD5, SHA-1, SHA-256, SHA-512, plus a hash identifier
- **Pattern detector** — emails, IPv4/IPv6, URLs, MD5/SHA-1/SHA-256, Base64, credit cards, phones, JWTs, private keys
- **String statistics** — char/word/line counts, Shannon entropy, top-10 character frequency
- **Index of Coincidence** — English vs random / polyalphabetic assessment
- **Cleaners** — strip whitespace, drop blank or duplicate lines, sort, strip non-printable
- **Live input stats** — characters, words, lines, entropy
- **History log** with export to TXT, JSON or a self-contained HTML page, plus clipboard paste and copy
- **Keyboard shortcuts** — Ctrl+Enter to run, Ctrl+L to clear
- **Built-in reference tab** describing the operations
- Pure Python standard library (tkinter) — no third-party dependencies

---

## ⚙️ Requirements

- **Linux**
- From source: Python 3.8+ with tkinter (standard library; on some distributions
  install the `python3-tk` package)
- No third-party Python packages

---

## 📥 Install / Download

**Prebuilt Linux x86-64 binary** — download `ODecipher` from the
[v2.0.0 release](https://github.com/owlsecx/ODecipher/releases/tag/v2.0.0):

```bash
chmod +x ODecipher
./ODecipher
```

**From source:**

```bash
git clone https://github.com/owlsecx/ODecipher.git
cd ODecipher
pip install .          # installs the `ODecipher` command
# or run it without installing:
python3 -m odecipher
```

---

## 🚀 Usage

```bash
ODecipher              # opens the window (needs a desktop session)
ODecipher --version
```

Launch `ODecipher` to open the desktop workbench. Paste or type text in the
input pane, pick an operation from the list (or a Quick Group), and press
**Run** (or Ctrl+Enter). Output appears in the pane below; Swap exchanges
input and output so you can chain operations. The Caesar tab ranks every
shift; History keeps the session and can be exported as JSON, TXT or HTML.

---

## 🗂️ Project layout

```
odecipher/
  cli.py          entry point
  gui.py          desktop workbench (tkinter)
  engine.py       analysis engine (encode, hash, Caesar, patterns, …)
  operations.py   operation groups and dispatch map
  patterns.py     regex patterns (email, IP, URL, hash, JWT, …)
  morse.py        Morse encode / decode tables
  freq.py         English letter frequencies (Caesar scoring)
  hashsigs.py     hash length signatures
  htmlkit.py      # the look of HTML reports
  report.py       # the history as a page
  palette.py      colours and fonts
  constants.py    tool name, version, about text
```

---

## 🔍 Transparency

ODecipher is fully open source: the complete code is in this repository, so you
can read exactly what it does. **No telemetry, no analytics, no licence
check-in.** It only processes the text you give it, on your machine — it never
contacts the network. Verify it yourself — read `engine.py` and `gui.py`.

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/ODecipher/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
