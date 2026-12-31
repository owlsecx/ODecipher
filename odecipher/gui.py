from __future__ import annotations

from .report import history_page
import json
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, scrolledtext, ttk
from typing import Dict, List, Optional, Tuple

from .palette import (
    BG,
    BORDER,
    CY,
    DM,
    FONT_BOLD,
    FONT_LABEL,
    FONT_MONO,
    FONT_MONO_S,
    FONT_SMALL,
    GR,
    MG,
    OR,
    RD,
    SB,
    WH,
    YL,
)
from .constants import ASCII_OWL, DEV, SITE, TOOL_NAME, VERSION, YEAR
from .engine import SleuthEngine
from .operations import GROUPS, OP_LABELS, OP_MAP

# ═══════════════════════════════════════════════════════════════
#  GUI
# ═══════════════════════════════════════════════════════════════

class OSltGUI(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title(f"{TOOL_NAME}  —  Text Sleuth & Cryptanalysis Suite  ·  {SITE}")
        self.geometry("1200x840")
        self.minsize(1000, 680)
        self.configure(bg=BG)

        self._history: List[Dict] = []
        self._best_caesar: Optional[str] = None
        self._build_ui()
        self._bind_shortcuts()

    def _bind_shortcuts(self):
        self.bind("<Control-Return>", lambda e: self._on_run())
        self.bind("<Control-l>",      lambda e: self._on_clear())
        self.bind("<Control-L>",      lambda e: self._on_clear())

    # ─────────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        self._build_sidebar(body)
        tk.Frame(body, bg=BORDER, width=1).pack(side="left", fill="y")
        self._build_main(body)
        self._build_statusbar()

    # ── HEADER ───────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self, bg=SB, height=64)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        lf = tk.Frame(hdr, bg=SB)
        lf.pack(side="left", padx=20)
        tk.Label(lf, text=TOOL_NAME,
                 font=("Consolas", 20, "bold"),
                 fg=CY, bg=SB).pack(side="left")
        tk.Label(lf, text=f"  Text Sleuth & Cryptanalysis Suite  ·  {VERSION}",
                 font=("Consolas", 11), fg=MG, bg=SB).pack(side="left", pady=4)
        rf = tk.Frame(hdr, bg=SB)
        rf.pack(side="right", padx=20)
        tk.Label(rf, text=f"{DEV}  ·  {SITE}  ·  {YEAR}",
                 font=FONT_SMALL, fg=DM, bg=SB).pack(anchor="e")
        tk.Label(rf, text="Ctrl+Enter: Run  |  Ctrl+L: Clear",
                 font=FONT_SMALL, fg=BORDER, bg=SB).pack(anchor="e")
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

    # ── SIDEBAR ──────────────────────────────────────────────
    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=SB, width=280)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        # ── OPERATION ──
        self._sec(sb, "OPERATION")
        op = tk.Frame(sb, bg=SB)
        op.pack(fill="x", padx=12, pady=4)

        tk.Label(op, text="Select:", font=FONT_LABEL, fg=YL, bg=SB).pack(anchor="w")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("OWL.TCombobox",
                         fieldbackground=BG, background=SB,
                         foreground=WH, selectbackground=BORDER,
                         selectforeground=CY, arrowcolor=CY)

        self._v_op = tk.StringVar(value=OP_LABELS[0])
        cb = ttk.Combobox(op, textvariable=self._v_op,
                          values=OP_LABELS, style="OWL.TCombobox",
                          state="readonly", width=28)
        cb.pack(fill="x", pady=4)
        cb.bind("<<ComboboxSelected>>", self._on_op_select)

        # ── QUICK GROUPS ──
        self._sec(sb, "QUICK GROUPS")
        gf = tk.Frame(sb, bg=SB)
        gf.pack(fill="x", padx=12, pady=2)
        group_first = {grp: ops[0][0] for grp, ops in GROUPS}
        for grp, first_label in group_first.items():
            short = grp[:12]
            self._make_btn(gf, short, DM,
                           lambda lbl=first_label: self._quick(lbl)
                           ).pack(fill="x", pady=1)

        # ── ACTIONS ──
        self._sec(sb, "ACTIONS")
        ac = tk.Frame(sb, bg=SB)
        ac.pack(fill="x", padx=12, pady=4)
        self._make_btn(ac, "▶  RUN  (Ctrl+Enter)", GR,  self._on_run).pack(fill="x", pady=2)
        self._make_btn(ac, "⇄  SWAP INPUT/OUT",    CY,  self._on_swap).pack(fill="x", pady=2)
        self._make_btn(ac, "✖  CLEAR ALL  (Ctrl+L)", OR, self._on_clear).pack(fill="x", pady=2)

        # ── CLIPBOARD ──
        self._sec(sb, "CLIPBOARD")
        cl = tk.Frame(sb, bg=SB)
        cl.pack(fill="x", padx=12, pady=2)
        self._make_btn(cl, "📋  Paste to Input", DM, self._paste).pack(fill="x", pady=2)
        self._make_btn(cl, "📋  Copy Output",    DM, self._copy).pack(fill="x", pady=2)

        # ── LIVE STATS ──
        self._sec(sb, "INPUT STATS")
        st = tk.Frame(sb, bg=SB)
        st.pack(fill="x", padx=12, pady=2)
        self._stat_lbls: Dict[str, tk.Label] = {}
        for key, label, col in [
            ("chars",   "Chars",   WH),
            ("words",   "Words",   CY),
            ("lines",   "Lines",   DM),
            ("entropy", "Entropy", YL),
        ]:
            row = tk.Frame(st, bg=SB)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=f"{label}:", font=FONT_SMALL,
                     fg=DM, bg=SB, width=10, anchor="w").pack(side="left")
            lbl = tk.Label(row, text="—", font=FONT_BOLD, fg=col, bg=SB)
            lbl.pack(side="left")
            self._stat_lbls[key] = lbl

        # ── EXPORT ──
        self._sec(sb, "EXPORT HISTORY")
        exp = tk.Frame(sb, bg=SB)
        exp.pack(fill="x", padx=12, pady=2)
        self._make_btn(exp, "💾  Export JSON",    DM, self._exp_json).pack(fill="x", pady=2)
        self._make_btn(exp, "💾  Export TXT",     DM, self._exp_txt).pack(fill="x", pady=2)
        self._make_btn(exp, "💾  Export HTML",    DM, self._exp_html).pack(fill="x", pady=2)
        self._make_btn(exp, "🗑   Clear History",  OR, self._clear_hist).pack(fill="x", pady=2)

    # ── MAIN ─────────────────────────────────────────────────
    def _build_main(self, parent):
        main = tk.Frame(parent, bg=BG)
        main.pack(side="left", fill="both", expand=True)

        nb = ttk.Notebook(main)
        nb.pack(fill="both", expand=True)
        style = ttk.Style()
        style.configure("TNotebook",     background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=SB, foreground=DM,
                         font=FONT_BOLD, padding=[14, 6], borderwidth=0)
        style.map("TNotebook.Tab",
                  background=[("selected", BG)],
                  foreground=[("selected", CY)])

        t1 = tk.Frame(nb, bg=BG); nb.add(t1, text="  SLEUTH  ")
        self._build_sleuth_tab(t1)

        t2 = tk.Frame(nb, bg=BG); nb.add(t2, text="  CAESAR BRUTE-FORCE  ")
        self._build_caesar_tab(t2)

        t3 = tk.Frame(nb, bg=BG); nb.add(t3, text="  HISTORY  ")
        self._build_history_tab(t3)

        t4 = tk.Frame(nb, bg=BG); nb.add(t4, text="  REFERENCE  ")
        self._build_ref_tab(t4)

        t5 = tk.Frame(nb, bg=BG); nb.add(t5, text="  ABOUT  ")
        self._build_about_tab(t5)

    # ── SLEUTH TAB ───────────────────────────────────────────
    def _build_sleuth_tab(self, parent):
        top = tk.Frame(parent, bg=SB, height=30)
        top.pack(fill="x")
        top.pack_propagate(False)
        self._op_lbl = tk.Label(
            top, text=f"+-- {OP_LABELS[0]}",
            font=FONT_BOLD, fg=YL, bg=SB, padx=12)
        self._op_lbl.pack(side="left", pady=4)

        # input
        in_f = tk.Frame(parent, bg=BG)
        in_f.pack(fill="both", expand=True, padx=14, pady=(10, 4))
        ih = tk.Frame(in_f, bg=BG)
        ih.pack(fill="x")
        tk.Label(ih, text="INPUT", font=FONT_BOLD, fg=CY, bg=BG).pack(side="left")
        self._make_btn(ih, "Clear", DM,
                        lambda: (self._input.delete("1.0", "end"),
                                 self._update_stats())).pack(side="right")
        self._input = scrolledtext.ScrolledText(
            in_f, font=FONT_MONO, bg=SB, fg=WH,
            insertbackground=CY, relief="flat", padx=10, pady=6,
            height=10, highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=CY)
        self._input.pack(fill="both", expand=True, pady=(4, 0))
        self._input.bind("<KeyRelease>", lambda e: self._update_stats())

        # mid
        mid = tk.Frame(parent, bg=BG, height=40)
        mid.pack(fill="x", padx=14)
        mid.pack_propagate(False)
        tk.Frame(mid, bg=BORDER, height=1).pack(
            side="left", fill="x", expand=True, pady=20)
        self._make_btn(mid, "▼  RUN  ▼", GR, self._on_run).pack(
            side="left", padx=12)
        tk.Frame(mid, bg=BORDER, height=1).pack(
            side="left", fill="x", expand=True, pady=20)

        # output
        out_f = tk.Frame(parent, bg=BG)
        out_f.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        oh = tk.Frame(out_f, bg=BG)
        oh.pack(fill="x")
        tk.Label(oh, text="OUTPUT", font=FONT_BOLD, fg=MG, bg=BG).pack(side="left")
        self._make_btn(oh, "📋 Copy",        DM, self._copy).pack(side="right")
        self._make_btn(oh, "↑ Use as Input", DM, self._on_swap).pack(side="right", padx=4)
        self._output = scrolledtext.ScrolledText(
            out_f, font=FONT_MONO, bg=SB, fg=GR,
            insertbackground=CY, relief="flat", padx=10, pady=6,
            height=10, highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=MG,
            state="disabled")
        self._output.pack(fill="both", expand=True, pady=(4, 0))
        self._output.tag_config("err", foreground=RD)

    # ── CAESAR TAB ───────────────────────────────────────────
    def _build_caesar_tab(self, parent):
        tb = tk.Frame(parent, bg=SB, height=30)
        tb.pack(fill="x")
        tb.pack_propagate(False)
        tk.Label(tb, text="+-- CAESAR BRUTE-FORCE  (ranked by English likelihood)",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        btn_f = tk.Frame(parent, bg=BG)
        btn_f.pack(fill="x", padx=14, pady=6)
        self._make_btn(btn_f, "▶  RUN BRUTE-FORCE on Input", GR,
                        self._on_caesar_run).pack(side="left")
        self._make_btn(btn_f, "📋 Copy best result", DM,
                        self._copy_best_caesar).pack(side="left", padx=8)

        self._caesar_area = scrolledtext.ScrolledText(
            parent, font=FONT_MONO_S,
            bg=BG, fg=WH, relief="flat",
            padx=10, pady=6, state="disabled")
        self._caesar_area.pack(fill="both", expand=True)
        self._caesar_area.tag_config("best",  foreground=GR, font=FONT_BOLD)
        self._caesar_area.tag_config("shift", foreground=CY, font=FONT_BOLD)
        self._caesar_area.tag_config("text",  foreground=WH)
        self._caesar_area.tag_config("score", foreground=DM)

    # ── HISTORY TAB ──────────────────────────────────────────
    def _build_history_tab(self, parent):
        tb = tk.Frame(parent, bg=SB, height=30)
        tb.pack(fill="x")
        tb.pack_propagate(False)
        tk.Label(tb, text="+-- OPERATION HISTORY",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        style = ttk.Style()
        style.configure("Hist.Treeview",
                         background=BG, foreground=WH,
                         fieldbackground=BG, rowheight=22,
                         font=FONT_SMALL)
        style.configure("Hist.Treeview.Heading",
                         background=SB, foreground=YL,
                         font=FONT_BOLD, relief="flat")
        style.map("Hist.Treeview",
                  background=[("selected", BORDER)],
                  foreground=[("selected", CY)])

        cols = ("ts", "op", "in_prev", "out_prev")
        self._hist_tree = ttk.Treeview(
            parent, columns=cols, show="headings",
            style="Hist.Treeview")
        for col, hdr, w in [("ts", "Time", 110), ("op", "Operation", 180),
                              ("in_prev", "Input (preview)", 280),
                              ("out_prev", "Output (preview)", 280)]:
            self._hist_tree.heading(col, text=hdr)
            self._hist_tree.column(col, width=w, anchor="w")
        self._hist_tree.pack(fill="both", expand=True)
        self._hist_tree.bind("<<TreeviewSelect>>", self._on_hist_sel)

        det = tk.Frame(parent, bg=SB)
        det.pack(fill="x")
        tk.Label(det, text="+-- DETAIL",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(anchor="w", pady=4)
        self._hist_detail = scrolledtext.ScrolledText(
            det, font=FONT_MONO_S, bg=BG, fg=WH, relief="flat",
            padx=10, pady=4, height=5, state="disabled")
        self._hist_detail.pack(fill="x", padx=10, pady=(0, 6))

    # ── REFERENCE TAB ────────────────────────────────────────
    def _build_ref_tab(self, parent):
        tb = tk.Frame(parent, bg=SB, height=30)
        tb.pack(fill="x")
        tb.pack_propagate(False)
        tk.Label(tb, text="+-- OPERATION REFERENCE",
                 font=FONT_BOLD, fg=YL, bg=SB, padx=12).pack(side="left", pady=4)

        ref = scrolledtext.ScrolledText(
            parent, font=FONT_MONO_S, bg=BG, fg=WH,
            relief="flat", padx=14, pady=10, state="normal")
        ref.pack(fill="both", expand=True)
        ref.tag_config("grp",  foreground=YL, font=FONT_BOLD)
        ref.tag_config("op",   foreground=CY, font=FONT_BOLD)
        ref.tag_config("desc", foreground=DM)

        entries = {
            "TRANSFORM":     [
                ("Reverse Text",   "Flip the entire text backwards."),
                ("ROT13",          "Shift each letter 13 positions (symmetric)."),
                ("Atbash",         "Map each letter to its reverse-alphabet counterpart (A↔Z)."),
                ("Case variants",  "UPPER / lower / Title / Swap / camelCase / snake_case / kebab-case"),
            ],
            "ENCODE/DECODE": [
                ("Base64",   "Encode binary-safe text for transport. RFC 4648."),
                ("URL",      "Percent-encode special characters for URLs."),
                ("Hex",      "Represent each byte as two hex digits."),
                ("Binary",   "Encode/decode text as space-separated 8-bit binary."),
                ("Morse",    "Encode/decode text using Morse code (/ separates words)."),
            ],
            "CRYPTANALYSIS": [
                ("Caesar Brute-Force", "Test all 25 shifts, rank by English letter frequency score."),
            ],
            "HASH": [
                ("MD5 Hash",    "Generate MD5 hash of the input text."),
                ("SHA-1 Hash",  "Generate SHA-1 hash of the input text."),
                ("SHA-256 Hash","Generate SHA-256 hash of the input text."),
            ],
            "CLEAN":         [
                ("Strip whitespace",    "Remove leading/trailing spaces from every line."),
                ("Remove blank lines",  "Delete empty lines."),
                ("Remove duplicates",   "Keep only unique lines (first occurrence)."),
                ("Sort lines",          "Alphabetical sort of lines."),
                ("Remove non-printable","Strip control characters."),
            ],
            "ANALYSE":       [
                ("String Statistics", "Char/word/line count, Shannon entropy, top-10 char freq."),
                ("Pattern Detector",  "Regex search for emails, IPs, URLs, hashes, JWTs, keys."),
                ("Hash Identifier",   "Guess hash type from length and character set."),
            ],
        }

        for grp, ops in entries.items():
            ref.insert("end", f"\n  {grp}\n", "grp")
            ref.insert("end", "  " + "─" * 56 + "\n", "desc")
            for op, desc in ops:
                ref.insert("end", f"  {op:<28}", "op")
                ref.insert("end", f"{desc}\n", "desc")

        ref.config(state="disabled")

    # ── ABOUT TAB ────────────────────────────────────────────
    def _build_about_tab(self, parent):
        f = tk.Frame(parent, bg=BG)
        f.pack(expand=True)
        tk.Label(f, text=ASCII_OWL,
                 font=("Consolas", 14), fg=CY, bg=BG,
                 justify="center").pack(pady=20)
        tk.Label(f, text=TOOL_NAME,
                 font=("Consolas", 28, "bold"), fg=CY, bg=BG).pack()
        tk.Label(f, text="Text Sleuth & Cryptanalysis Suite",
                 font=("Consolas", 13), fg=MG, bg=BG).pack(pady=4)
        for label, val in [("Version", VERSION), ("Developer", DEV),
                             ("Website", SITE), ("Year", YEAR),
                             ("Operations", str(len(OP_LABELS)))]:
            row = tk.Frame(f, bg=BG)
            row.pack()
            tk.Label(row, text=f"{label}:", font=FONT_BOLD,
                     fg=DM, bg=BG, width=14, anchor="e").pack(side="left")
            tk.Label(row, text=val, font=FONT_LABEL,
                     fg=WH, bg=BG).pack(side="left")

    # ── STATUS BAR ───────────────────────────────────────────
    def _build_statusbar(self):
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")
        bar = tk.Frame(self, bg=SB, height=24)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        self._dot = tk.Label(bar, text="●", font=FONT_SMALL, fg=GR, bg=SB)
        self._dot.pack(side="left", padx=(10, 4))
        self._status_lbl = tk.Label(bar, text="Ready",
                                     font=FONT_SMALL, fg=DM, bg=SB)
        self._status_lbl.pack(side="left")
        tk.Label(bar, text=f"{TOOL_NAME}  ·  {DEV}  ·  {SITE}",
                 font=FONT_SMALL, fg=BORDER, bg=SB).pack(side="right", padx=10)

    # ── HELPERS ──────────────────────────────────────────────
    def _sec(self, parent, text):
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=10, pady=(8, 0))
        tk.Label(parent, text=f"+-- {text}",
                 font=FONT_BOLD, fg=YL, bg=SB,
                 padx=10).pack(anchor="w", pady=(2, 1))

    def _make_btn(self, parent, text, colour, cmd) -> tk.Button:
        btn = tk.Button(
            parent, text=text, font=FONT_BOLD,
            fg=colour, bg=BG,
            activeforeground=WH, activebackground=colour,
            relief="flat", cursor="hand2",
            bd=0, highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=colour,
            padx=8, pady=5, command=cmd)
        btn.bind("<Enter>", lambda e: btn.config(bg=colour, fg=BG))
        btn.bind("<Leave>", lambda e: btn.config(bg=BG,     fg=colour))
        return btn

    def _set_status(self, text, col=DM):
        self._dot.config(fg=col)
        self._status_lbl.config(text=text, fg=col)

    def _set_output(self, text: str, tag: str = ""):
        self._output.config(state="normal")
        self._output.delete("1.0", "end")
        if tag:
            self._output.insert("end", text, tag)
        else:
            self._output.insert("end", text)
        self._output.config(state="disabled")

    def _get_input(self) -> str:
        return self._input.get("1.0", "end").rstrip("\n")

    def _update_stats(self):
        txt = self._get_input()
        self._stat_lbls["chars"].config(text=str(len(txt)))
        self._stat_lbls["words"].config(text=str(len(txt.split()) if txt.strip() else 0))
        self._stat_lbls["lines"].config(
            text=str(txt.count('\n') + (1 if txt else 0)))
        ent = SleuthEngine.shannon_entropy(txt)
        self._stat_lbls["entropy"].config(text=f"{ent:.3f}")

    def _on_op_select(self, *_):
        op = self._v_op.get()
        self._op_lbl.config(text=f"+-- {op}")

    def _quick(self, label: str):
        self._v_op.set(label)
        self._op_lbl.config(text=f"+-- {label}")

    # ── RUN ──────────────────────────────────────────────────
    def _on_run(self):
        inp = self._get_input()
        op  = self._v_op.get()
        key = OP_MAP.get(op, "")

        if not inp.strip():
            self._set_status("Input is empty.", OR)
            return

        try:
            result = self._dispatch(key, inp)
        except Exception as e:
            self._set_output(f"Error: {e}", "err")
            self._set_status(f"Error: {e}", RD)
            return

        self._set_output(result)
        self._set_status(f"Done  —  {op}", GR)
        self._op_lbl.config(text=f"+-- {op}")

        ts  = datetime.now().strftime("%H:%M:%S")
        rec = {"ts": ts, "op": op, "input": inp, "output": result}
        self._history.append(rec)
        self._hist_tree.insert("", "end",
            values=(ts, op,
                    inp[:60] + ("…" if len(inp) > 60 else ""),
                    result[:60] + ("…" if len(result) > 60 else "")))

    def _dispatch(self, key: str, inp: str) -> str:
        E = SleuthEngine
        if key == "reverse":    return E.reverse(inp)
        if key == "rot13":      return E.rot13(inp)
        if key == "b64enc":     return E.b64_encode(inp)
        if key == "b64dec":     return E.b64_decode(inp)
        if key == "urlenc":     return E.url_encode(inp)
        if key == "urldec":     return E.url_decode(inp)
        if key == "hexenc":     return E.hex_encode(inp)
        if key == "hexdec":     return E.hex_decode(inp)
        if key == "binenc":     return E.binary_encode(inp)
        if key == "bindec":     return E.binary_decode(inp)
        if key == "morseenc":   return E.morse_encode(inp)
        if key == "morsedec":   return E.morse_decode(inp)
        if key == "hashmd5":    return E.hash_md5(inp)
        if key == "hashsha1":   return E.hash_sha1(inp)
        if key == "hashsha256": return E.hash_sha256(inp)
        if key == "hashsha512": return E.hash_sha512(inp)
        if key == "atbash":     return E.atbash(inp)
        if key == "b32enc":     return E.b32_encode(inp)
        if key == "b32dec":     return E.b32_decode(inp)
        if key == "b85enc":     return E.b85_encode(inp)
        if key == "b85dec":     return E.b85_decode(inp)
        if key == "ioc":        return E.index_of_coincidence(inp)
        if key == "stats":      return E.string_stats(inp)
        if key == "patterns":   return E.pattern_detect(inp)
        if key == "hashid":     return E.hash_identify(inp)
        if key == "caesar":
            results = E.caesar_brute(inp)
            self._populate_caesar(results)
            best = results[0]
            return f"Best guess (key {26 - best[0]}, shifted back; score {best[2]:.2f}):\n{best[1]}"
        if key.startswith("case_"):
            return E.case_transform(inp, key[5:])
        if key.startswith("clean_"):
            return E.clean_text(inp, key[6:])
        raise ValueError(f"Unknown operation: {key!r}")

    # ── CAESAR TAB HELPERS ───────────────────────────────────
    def _populate_caesar(self, results: List[Tuple[int, str, float]]):
        self._caesar_area.config(state="normal")
        self._caesar_area.delete("1.0", "end")
        self._caesar_area.insert(
            "end",
            "Caesar brute-force — ranked by English likelihood\n(key 3 means: the text was shifted 3 letters forward)\n\n",
            "shift")
        self._best_caesar = results[0][1] if results else None
        for i, (shift, text, score) in enumerate(results):
            tag    = "best" if i == 0 else "shift"
            prefix = "★ BEST  " if i == 0 else "        "
            self._caesar_area.insert("end", f"  {prefix}Key {26 - shift:>2}:  ", tag)
            self._caesar_area.insert("end", text, "text")
            self._caesar_area.insert("end", f"   (score {score:.2f})\n", "score")
        self._caesar_area.config(state="disabled")

    def _on_caesar_run(self):
        inp = self._get_input()
        if not inp.strip():
            self._set_status("Input is empty.", OR)
            return
        results = SleuthEngine.caesar_brute(inp)
        self._populate_caesar(results)
        self._set_status("Caesar brute-force complete.", CY)

    def _copy_best_caesar(self):
        if self._best_caesar:
            self.clipboard_clear()
            self.clipboard_append(self._best_caesar)
            self._set_status("Best Caesar result copied.", CY)
        else:
            self._set_status("Run brute-force first.", OR)

    # ── I/O HELPERS ──────────────────────────────────────────
    def _on_swap(self):
        out = self._output.get("1.0", "end").rstrip("\n")
        if not out.strip():
            self._set_status("Output is empty.", OR)
            return
        self._input.delete("1.0", "end")
        self._input.insert("end", out)
        self._set_output("")
        self._update_stats()
        self._set_status("Output moved to input.", CY)

    def _on_clear(self):
        self._input.delete("1.0", "end")
        self._set_output("")
        self._update_stats()
        self._set_status("Cleared.", DM)

    def _paste(self):
        try:
            clip = self.clipboard_get()
            self._input.delete("1.0", "end")
            self._input.insert("end", clip)
            self._update_stats()
            self._set_status("Pasted from clipboard.", CY)
        except Exception:
            self._set_status("Clipboard empty or unavailable.", OR)

    def _copy(self):
        out = self._output.get("1.0", "end").strip()
        if not out:
            self._set_status("Output is empty.", OR)
            return
        self.clipboard_clear()
        self.clipboard_append(out)
        self._set_status("Output copied to clipboard.", CY)

    # ── HISTORY DETAIL ───────────────────────────────────────
    def _on_hist_sel(self, _):
        sel = self._hist_tree.selection()
        if not sel:
            return
        idx = self._hist_tree.index(sel[0])
        if idx >= len(self._history):
            return
        r = self._history[idx]
        self._hist_detail.config(state="normal")
        self._hist_detail.delete("1.0", "end")
        self._hist_detail.insert(
            "end",
            f"[{r['ts']}]  {r['op']}\n"
            f"Input  : {r['input'][:300]}\n"
            f"Output : {r['output'][:300]}\n")
        self._hist_detail.config(state="disabled")

    # ── EXPORT ───────────────────────────────────────────────
    def _exp_json(self):
        if not self._history:
            messagebox.showinfo(TOOL_NAME, "No history to export.")
            return
        fn = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json")],
            initialfile=f"odecipher_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        if not fn:
            return
        self._write(fn, json.dumps({"tool": TOOL_NAME, "version": VERSION,
                                    "dev": DEV, "site": SITE,
                                    "exported": datetime.now().isoformat(),
                                    "records": self._history}, indent=2, ensure_ascii=False))

    def _write(self, fn: str, text: str):
        try:
            with open(fn, "w", encoding="utf-8", errors="backslashreplace") as f:
                f.write(text)
        except OSError as e:
            self._set_status(f"Not saved: {e.strerror or e}", RD)
            messagebox.showerror(TOOL_NAME, f"Not saved: {e}")
            return
        self._set_status(f"Exported → {fn}", GR)

    def _exp_html(self):
        if not self._history:
            messagebox.showinfo(TOOL_NAME, "No history to export.")
            return
        fn = filedialog.asksaveasfilename(
            defaultextension=".html",
            filetypes=[("HTML", "*.html")],
            initialfile=f"odecipher_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html")
        if fn:
            self._write(fn, history_page(self._history))

    def _exp_txt(self):
        if not self._history:
            messagebox.showinfo(TOOL_NAME, "No history to export.")
            return
        fn = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text", "*.txt")],
            initialfile=f"odecipher_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        if not fn:
            return
        self._write(fn, f"{TOOL_NAME} {VERSION}  —  {DEV}  ·  {SITE}\n{'=' * 70}\n\n" + "".join(
            f"[{r['ts']}]  {r['op']}\nInput  : {r['input']}\nOutput : {r['output']}\n\n" for r in self._history))

    def _clear_hist(self):
        self._history.clear()
        for item in self._hist_tree.get_children():
            self._hist_tree.delete(item)
        self._hist_detail.config(state="normal")
        self._hist_detail.delete("1.0", "end")
        self._hist_detail.config(state="disabled")
        self._set_status("History cleared.", DM)

