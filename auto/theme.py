#!/usr/bin/env python3
"""
記事の本文を、サイトの配色(黒と金)に合わせるスクリプト(MariGura Hub)

- publish.py が自動で使うので、ふだんは実行しなくてよい。
- 以前の白い配色で書かれた図(SVG)や style="..." の色を、黒と金の色に置き換える。
  すでに黒と金の色で書かれている部分は、そのまま変わらない。
"""
import re

BG, SURFACE, BORDER = "#0a0c10", "#12161f", "#262c39"
TEXT, MUTED, GOLD, ON_GOLD = "#eef0f5", "#a3abba", "#d6b45c", "#14100a"
GREEN_TEXT, RED_TEXT = "#5cc99a", "#ff8a8a"

# 文字の色
TEXT_COLORS = {
    "#1a1a2e": TEXT, "#6c757d": MUTED, "#4a6cf7": GOLD, "#8a5a00": "#f0c878",
    "#2f9e6e": GREEN_TEXT, "#e05555": RED_TEXT,
}
# 面・線の色
SHAPE_COLORS = {
    "#ffffff": SURFACE, "#fff": SURFACE, "#f8f9fa": "#1a1f2b", "#f8f9ff": "#171b26",
    "#e2e6ea": BORDER, "#e9ecef": "#1e2431", "#c5cbd3": "#5b6475", "#adb5bd": "#5b6475",
    "#6c757d": MUTED, "#1a1a2e": TEXT, "#4a6cf7": GOLD,
    "#f0f4ff": "#1f1c14", "#eef1fe": "#1f1c14", "#c8d4ff": "#4a4028", "#dde3ff": "#343b4b",
    "#fff5f5": "#25161a", "#fdeeee": "#25161a", "#ffd0d0": "#5c2f35",
    "#fff8eb": "#241d10", "#f5d9a0": "#5c4720", "#e0a63a": "#a87a24",
}
HEX = re.compile(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b")


def _swap(value, table):
    return HEX.sub(lambda m: table.get(m.group(0).lower(), m.group(0)), value)


def recolor_css(css):
    """「名前: 値;」が並んだCSSの色を置き換える"""
    def one(m):
        table = TEXT_COLORS if m.group(1) == "color" else SHAPE_COLORS
        return m.group(1) + m.group(2) + _swap(m.group(3), table)
    return re.sub(r"(?<![\w-])([a-z-]+)(\s*:\s*)([^;{}]+)", one, css)


def _text_on_gold(svg):
    """金の四角の上にある白い文字は読みにくいので、黒っぽい文字にする"""
    def num(tag, name):
        m = re.search(rf'\s{name}="(-?[\d.]+)"', tag)
        return float(m.group(1)) if m else 0.0
    gold = [(num(r, "x"), num(r, "y"), num(r, "width"), num(r, "height"))
            for r in re.findall(r"<rect\b[^>]*>", svg) if f'fill="{GOLD}"' in r]

    def fix(m):
        tag = m.group(0)
        x, y = num(tag, "x"), num(tag, "y")
        if any(gx <= x <= gx + w and gy <= y <= gy + h for gx, gy, w, h in gold):
            tag = re.sub(r'fill="#(?:fff|ffffff)"', f'fill="{ON_GOLD}"', tag, flags=re.I)
        return tag
    return re.sub(r"<text\b[^>]*>", fix, svg)


def recolor_body(html):
    """本文の style="..." と、図(SVG)の fill / stroke の色を置き換える"""
    html = re.sub(r'(\sstyle=")([^"]*)(")', lambda m: m.group(1) + recolor_css(m.group(2)) + m.group(3), html)

    def shape(m):
        table = TEXT_COLORS if m.group(1) in ("text", "tspan") else SHAPE_COLORS
        return re.sub(r'(\s(?:fill|stroke)=")([^"]*)(")',
                      lambda a: a.group(1) + _swap(a.group(2), table) + a.group(3), m.group(0))

    def svg(m):
        return _text_on_gold(re.sub(r"<(\w+)\b[^>]*>", shape, m.group(0)))
    return re.sub(r"<svg\b.*?</svg>", svg, html, flags=re.S)
