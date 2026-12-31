from __future__ import annotations

from datetime import datetime
from html import escape
from typing import Dict, List

from .constants import DEV, SITE, TOOL_NAME, VERSION
from .htmlkit import html_bars, html_page, html_search, html_table, html_tiles


def history_page(records: List[Dict]) -> str:
    """The history as one self-contained page; every text is escaped."""
    count: Dict[str, int] = {}
    for r in records:
        count[r["op"]] = count.get(r["op"], 0) + 1
    ops = sorted(count.items(), key=lambda x: -x[1])
    rows = [[r["ts"], r["op"], (f"<pre>{escape(r['input'])}</pre>", ""), (f"<pre>{escape(r['output'])}</pre>", "")] for r in records]
    body = (html_tiles([("Operations", str(len(records)), ""), ("Different ones", str(len(ops)), "")])
            + html_bars("Operations used", ops[:12]) + "<h2>History</h2>" + html_search("Filter the history…")
            + html_table(["Time", "Operation", "Input", "Output"], rows, True))
    return html_page(TOOL_NAME, VERSION, f"{DEV} · {SITE}", "Operation history",
                     [("Exported", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))], body)
