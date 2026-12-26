"""Shared formatting helpers for academic publications."""

from __future__ import annotations

import html
from typing import Iterable


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def pct(value: float, digits: int = 2, signed: bool = True) -> str:
    if signed:
        return f"{value:+.{digits}f}%"
    return f"{value:.{digits}f}%"


def pp(value: float, digits: int = 2) -> str:
    return f"{value:+.{digits}f} pp"


def num(value: float | int, digits: int = 0) -> str:
    if digits == 0:
        return f"{int(round(value)):,}"
    return f"{value:,.{digits}f}"


def usd(value: float, digits: int = 0) -> str:
    if digits == 0:
        return f"${value:,.0f}"
    return f"${value:,.{digits}f}"


def ci_pct(lo: float, hi: float, digits: int = 2) -> str:
    return f"[{lo:+.{digits}f}%, {hi:+.{digits}f}%]"


def html_table(
    headers: list[str],
    rows: Iterable[list[str]],
    numeric_cols: set[int] | None = None,
    caption: str | None = None,
    note: str | None = None,
    allow_break: bool = False,
    compact: bool = False,
) -> str:
    numeric_cols = numeric_cols or set()
    classes = []
    if allow_break:
        classes.append("allow-break")
    if compact:
        classes.append("compact")
    cls = " ".join(classes)
    parts = [f'<table class="{cls}">']
    if caption:
        parts.append(f"<caption>{caption}</caption>")
    parts.append("<thead><tr>")
    for i, header in enumerate(headers):
        klass = ' class="num"' if i in numeric_cols else ""
        parts.append(f"<th{klass}>{header}</th>")
    parts.append("</tr></thead><tbody>")
    for row in rows:
        parts.append("<tr>")
        for i, cell in enumerate(row):
            klass = ' class="num"' if i in numeric_cols else ""
            parts.append(f"<td{klass}>{cell}</td>")
        parts.append("</tr>")
    parts.append("</tbody></table>")
    if note:
        parts.append(f'<p class="note">{note}</p>')
    return "".join(parts)


def wrap_html(title: str, body: str, css_href: str, body_class: str = "") -> str:
    cls = f' class="{body_class}"' if body_class else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>{esc(title)}</title>
  <meta name="author" content="Wilfred Assolloh, Bunker Hill Community College"/>
  <link rel="stylesheet" href="{esc(css_href)}"/>
</head>
<body{cls}>
{body}
</body>
</html>
"""
