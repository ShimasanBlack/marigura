#!/usr/bin/env python3
"""
LoL自動記事の公開スクリプト(MariGura Hub)

使い方:
    python3 auto/publish.py auto/drafts/2026-12-21.json

やること:
  1. 下書きJSONの中身をチェック(必須項目・文字数・出典・危険なタグ・重複)
  2. auto/template.html から記事HTMLを生成
  3. articles.html / index.html の記事一覧の先頭に追加
  4. sitemap.xml に追加
  5. auto/history.json に記録(ネタかぶり防止用)

AIは「記事の中身(JSON)」だけを書き、HTMLの組み立てと一覧への登録は
このスクリプトが毎回同じやり方で行います。
"""
import json
import re
import sys
from datetime import datetime, timezone, timedelta
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUTO = ROOT / "auto"
JST = timezone(timedelta(hours=9))

REQUIRED = ["type", "topic_key", "filename", "title", "category", "description",
            "excerpt", "tags", "sources", "body_html"]
TYPES = {"patch", "champion", "news"}
MIN_BODY_CHARS = 1500  # タグを除いた本文の最低文字数
FORBIDDEN = [r"<script", r"<iframe", r"onerror\s*=", r"onclick\s*=", r"javascript:",
             r"<img[^>]+src=[\"']https?://"]  # 外部画像の直リンク(Riot素材など)は禁止


def fail(msg):
    print(f"❌ {msg}")
    sys.exit(1)


def js_str(s):
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")


def text_len(html):
    return len(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", html)))


def load_history():
    p = AUTO / "history.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def validate(d, history):
    for k in REQUIRED:
        if not d.get(k):
            fail(f"必須項目がありません: {k}")
    if d["type"] not in TYPES:
        fail(f"type は {TYPES} のどれかにしてください: {d['type']}")
    if not re.fullmatch(r"lol-[a-z0-9-]+\.html", d["filename"]):
        fail(f"ファイル名は lol-英小文字数字ハイフン.html の形式にしてください: {d['filename']}")
    if (ROOT / d["filename"]).exists():
        fail(f"同じファイル名の記事がすでにあります: {d['filename']}")
    if any(h["topic_key"] == d["topic_key"] for h in history):
        fail(f"このネタはすでに記事にしています: {d['topic_key']}")
    if not (50 <= len(d["description"]) <= 160):
        fail(f"description は50〜160文字にしてください(現在 {len(d['description'])} 文字)")
    n = text_len(d["body_html"])
    if n < MIN_BODY_CHARS:
        fail(f"本文が短すぎます({n}文字)。{MIN_BODY_CHARS}文字以上にしてください")
    for pat in FORBIDDEN:
        if re.search(pat, d["body_html"], re.I):
            fail(f"本文に使えないタグ・属性が含まれています: {pat}")
    if not isinstance(d["sources"], list) or not all(s.get("url", "").startswith("https://") for s in d["sources"]):
        fail("sources は [{\"title\":..., \"url\":\"https://...\"}] のリストにしてください")
    if not isinstance(d["tags"], list) or not (1 <= len(d["tags"]) <= 3):
        fail("tags は1〜3個のリストにしてください")


def build_page(d, date_dot):
    tpl = (AUTO / "template.html").read_text(encoding="utf-8")
    sources = "\n".join(
        f'    ・<a href="{escape(s["url"])}" target="_blank" rel="noopener">{escape(s.get("title") or s["url"])}</a><br>'
        for s in d["sources"])
    repl = {
        "{{TITLE}}": escape(d["title"]),
        "{{DESCRIPTION}}": escape(d["description"]),
        "{{FILENAME}}": d["filename"],
        "{{CATEGORY}}": escape(d["category"]),
        "{{DATE}}": date_dot,
        "{{TITLE_HTML}}": d.get("title_html") or escape(d["title"]),
        "{{BODY}}": d["body_html"],
        "{{SOURCES}}": sources,
    }
    for k, v in repl.items():
        tpl = tpl.replace(k, v)
    if "{{" in tpl:
        fail("テンプレートの置き換え漏れがあります")
    (ROOT / d["filename"]).write_text(tpl, encoding="utf-8")


def insert_after(path, marker, block):
    p = ROOT / path
    s = p.read_text(encoding="utf-8")
    if marker not in s:
        fail(f"{path} に目印 '{marker}' が見つかりません")
    s = s.replace(marker, marker + "\n" + block, 1)
    p.write_text(s, encoding="utf-8")


def main():
    if len(sys.argv) != 2:
        fail("使い方: python3 auto/publish.py auto/drafts/YYYY-MM-DD.json")
    d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    history = load_history()
    validate(d, history)

    now = datetime.now(JST)
    date_dot = d.get("date") or now.strftime("%Y.%m.%d")
    date_iso = date_dot.replace(".", "-")

    build_page(d, date_dot)

    tags = ", ".join(f"'{js_str(t)}'" for t in d["tags"])
    insert_after("articles.html", "const articles = [",
                 f"    {{ cat: 'lol', href: '{d['filename']}', title: '{js_str(d['title'])}', "
                 f"date: '{date_dot}', tags: [{tags}] }},")

    insert_after("index.html", "const ARTICLES = [",
                 "    {\n"
                 f"      url:     '{d['filename']}',\n"
                 "      cat:     'League of Legends',\n"
                 f"      title:   '{js_str(d['title'])}',\n"
                 f"      excerpt: '{js_str(d['excerpt'])}',\n"
                 f"      date:    '{date_dot}',\n"
                 "    },")

    sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    if "</urlset>" not in sm:
        fail("sitemap.xml に </urlset> が見つかりません")
    entry = (f"  <url>\n    <loc>https://marigura.com/{d['filename']}</loc>\n"
             f"    <lastmod>{date_iso}</lastmod>\n    <changefreq>monthly</changefreq>\n"
             f"    <priority>0.7</priority>\n  </url>\n")
    sm = sm.replace("</urlset>", entry + "\n</urlset>", 1)
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")

    history.append({"date": date_iso, "type": d["type"], "topic_key": d["topic_key"],
                    "filename": d["filename"], "title": d["title"]})
    (AUTO / "history.json").write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8")
    print(f"✅ 公開準備完了: {d['filename']}({text_len(d['body_html'])}文字)")


if __name__ == "__main__":
    main()
