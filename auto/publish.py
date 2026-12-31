#!/usr/bin/env python3
"""
LoL自動記事の公開スクリプト(MariGura Hub)

使い方:
    python3 auto/publish.py auto/drafts/2026-12-21.json            # 新規作成
    python3 auto/publish.py auto/drafts/2026-12-21.json --update   # 同じ記事を作り直す(ノアの指摘で修正したとき)

やること:
  1. 下書きJSONの中身をチェック(必須項目・文字数・出典・危険なタグ・重複)
  2. auto/template.html から記事HTMLを生成(チャンピオン解説はタイトルの下に公式スプラッシュアートを入れる)
  3. articles.html / index.html の記事一覧の先頭に追加
  4. sitemap.xml に追加
  5. auto/history.json に記録(ネタかぶり防止用)
  6. auto/drafts/YYYY-MM-DD.txt に本文のテキスト版を書き出す(ノアのレビュー用)

--update のときは、同じファイル名の記事の一覧・サイトマップ・履歴をいったん外してから作り直す。
最終更新日(ページ表示とサイトマップの lastmod)は実行した日になる。
手で書いた記事を直したときは auto/touch.py を使う。
"""
import json
import re
import sys
from datetime import datetime, timezone, timedelta
from html import escape, unescape
from pathlib import Path

import splash
import theme

ROOT = Path(__file__).resolve().parent.parent
AUTO = ROOT / "auto"
JST = timezone(timedelta(hours=9))

REQUIRED = ["type", "topic_key", "filename", "title", "category", "description",
            "excerpt", "tags", "sources", "body_html"]
TYPES = {"patch", "champion", "news"}
# tags のレーン名 → レーンアイコン(images/lane-*.png)
LANE_BY_TAG = {"トップ": "top", "TOPレーン": "top", "ジャングル": "jg", "ミッド": "mid", "MIDレーン": "mid",
               "ADC": "bot", "ボット": "bot", "BOTレーン": "bot", "サポート": "sup"}
MIN_BODY_CHARS = 1500  # タグを除いた本文の最低文字数(約3分で読める量)
MAX_BODY_CHARS = 3000  # タグを除いた本文の最大文字数(約5分で読める量。2026-12-23 先生の指定)
FORBIDDEN = [r"<script", r"<iframe", r"onerror\s*=", r"onclick\s*=", r"javascript:",
             r"<img[^>]+src=[\"']https?://"]  # 外部画像の直リンクは禁止(画像は images/ に保存して使う)


def fail(msg):
    print(f"❌ {msg}")
    sys.exit(1)


def js_str(s):
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")


def text_len(html):
    # 図(<svg>)の中の文字は本文の文字数に数えない
    html = re.sub(r"<svg.*?</svg>", "", html, flags=re.S | re.I)
    return len(re.sub(r"\s+", "", re.sub(r"<[^>]+>", "", html)))


def html_to_text(html):
    # 「強化」などのタグは [強化] にして、後ろの項目名とくっつかないようにする
    t = re.sub(r"<span\s+class=[\"']tag\b[^\"']*[\"'][^>]*>(.*?)</span>\s*", r"[\1] ", html, flags=re.S)
    t = re.sub(r"</(p|li|h2|h3|tr|div|section)>", "\n", t)
    t = re.sub(r"<(h2)[^>]*>", "\n■ ", t)
    t = re.sub(r"<(h3)[^>]*>", "\n▼ ", t)
    t = re.sub(r"<li[^>]*>", "・", t)
    t = re.sub(r"</t[dh]>", " | ", t)
    t = re.sub(r"<br\s*/?>", "\n", t)
    t = unescape(re.sub(r"<[^>]+>", "", t))
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def load_history():
    p = AUTO / "history.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def validate(d, history, update):
    for k in REQUIRED:
        if not d.get(k):
            fail(f"必須項目がありません: {k}")
    if d["type"] not in TYPES:
        fail(f"type は {TYPES} のどれかにしてください: {d['type']}")
    if not re.fullmatch(r"lol-[a-z0-9-]+\.html", d["filename"]):
        fail(f"ファイル名は lol-英小文字数字ハイフン.html の形式にしてください: {d['filename']}")
    if not update:
        if (ROOT / d["filename"]).exists():
            fail(f"同じファイル名の記事がすでにあります: {d['filename']}(修正なら --update を付ける)")
        if any(h["topic_key"] == d["topic_key"] for h in history):
            fail(f"このネタはすでに記事にしています: {d['topic_key']}")
    else:
        if not (ROOT / d["filename"]).exists():
            fail(f"--update の対象記事がありません: {d['filename']}")
    if d["type"] == "champion":
        sp = d.get("splash")
        if not isinstance(sp, dict) or not sp.get("id") or not sp.get("name"):
            fail('チャンピオン解説には splash が必要です(例: "splash": {"id": "Ryze", "name": "ライズ"})')
        if sp["name"] not in d["title"]:
            fail(f"splash の name がタイトルにありません: {sp['name']}")
    if not (50 <= len(d["description"]) <= 160):
        fail(f"description は50〜160文字にしてください(現在 {len(d['description'])} 文字)")
    n = text_len(d["body_html"])
    if n < MIN_BODY_CHARS:
        fail(f"本文が短すぎます({n}文字)。{MIN_BODY_CHARS}文字以上にしてください")
    if n > MAX_BODY_CHARS:
        fail(f"本文が長すぎます({n}文字)。3〜5分で読めるよう、{MAX_BODY_CHARS}文字以内に絞ってください")
    for pat in FORBIDDEN:
        if re.search(pat, d["body_html"], re.I):
            fail(f"本文に使えないタグ・属性が含まれています: {pat}")
    for m in re.finditer(r"<img\b[^>]*>", d["body_html"], re.I):
        tag = m.group(0)
        src = re.search(r"src=[\"']([^\"']+)", tag)
        if not src or not src.group(1).startswith("images/"):
            fail(f"画像は images/ フォルダに保存して、相対パス(images/...)で入れてください: {tag[:80]}")
        if not (ROOT / src.group(1)).exists():
            fail(f"画像ファイルがありません: {src.group(1)}")
        if not re.search(r"alt=[\"'][^\"']+", tag):
            fail(f"画像には alt(何の画像かの説明)を付けてください: {src.group(1)}")
    if re.search(r"<img\b", d["body_html"], re.I) and not re.search(r"画像[:：]", d["body_html"]):
        fail("画像を使うときは、キャプション(figcaption)に「画像:Riot Games」のように出典を書いてください")
    if not isinstance(d["sources"], list) or not all(s.get("url", "").startswith("https://") for s in d["sources"]):
        fail("sources は [{\"title\":..., \"url\":\"https://...\"}] のリストにしてください")
    if not isinstance(d["tags"], list) or not (1 <= len(d["tags"]) <= 3):
        fail("tags は1〜3個のリストにしてください")


def lane_of(d):
    return next((LANE_BY_TAG[t] for t in d["tags"] if t in LANE_BY_TAG), None)


def splash_html(d):
    """チャンピオン解説のタイトル下に入れる絵。通信できないときは絵なしで続ける"""
    if d["type"] != "champion":
        return ""
    sp = d["splash"]
    try:
        return "\n" + splash.figure(splash.ensure(sp["id"], sp["name"]), sp["name"], lazy=False) + "\n"
    except splash.SplashError as e:
        fail(str(e))
    except OSError as e:
        print(f"⚠️ スプラッシュアートを取得できなかったので、絵なしで作りました。先生に報告してください: {e}")
        return ""


def build_page(d, date_dot, updated_dot):
    tpl = (AUTO / "template.html").read_text(encoding="utf-8")
    sources = "\n".join(
        f'    ・<a href="{escape(s["url"])}" target="_blank" rel="noopener">{escape(s.get("title") or s["url"])}</a><br>'
        for s in d["sources"])
    lane = lane_of(d)
    repl = {
        "{{LANE_ICON}}": f'<img class="lane-mark" src="images/lane-{lane}.png" alt="">' if lane else "",
        "{{SPLASH}}": splash_html(d),
        "{{TITLE}}": escape(d["title"]),
        "{{DESCRIPTION}}": escape(d["description"]),
        "{{FILENAME}}": d["filename"],
        "{{CATEGORY}}": escape(d["category"]),
        "{{DATE}}": date_dot,
        "{{UPDATED_JA}}": "{}年{}月{}日".format(*(int(x) for x in updated_dot.split("."))),
        "{{TITLE_HTML}}": d.get("title_html") or escape(d["title"]),
        "{{BODY}}": theme.recolor_body(d["body_html"]),
        "{{SOURCES}}": sources,
    }
    for k, v in repl.items():
        tpl = tpl.replace(k, v)
    if "{{" in tpl:
        fail("テンプレートの置き換え漏れがあります")
    (ROOT / d["filename"]).write_text(tpl, encoding="utf-8")


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def write(path, s):
    (ROOT / path).write_text(s, encoding="utf-8")


def insert_after(path, marker, block):
    s = read(path)
    if marker not in s:
        fail(f"{path} に目印 '{marker}' が見つかりません")
    write(path, s.replace(marker, marker + "\n" + block, 1))


def remove_existing(fn, history):
    """--update 用: 同じファイル名の登録をいったん外す"""
    s = read("articles.html")
    s = re.sub(r"\n[^\n]*href: '" + re.escape(fn) + r"'[^\n]*", "", s)
    write("articles.html", s)

    s = read("index.html")
    s = re.sub(r"\n    \{\n      url:     '" + re.escape(fn) + r"',\n(?:[^\n]*\n)*?    \},", "", s)
    write("index.html", s)

    s = read("sitemap.xml")
    s = re.sub(r"  <url>\n    <loc>https://marigura\.com/" + re.escape(fn) + r"</loc>\n(?:[^\n]*\n)*?  </url>\n\n?", "", s)
    write("sitemap.xml", s)

    return [h for h in history if h["filename"] != fn]


def main():
    args = sys.argv[1:]
    update = "--update" in args
    args = [a for a in args if a != "--update"]
    if len(args) != 1:
        fail("使い方: python3 auto/publish.py auto/drafts/YYYY-MM-DD.json [--update]")
    draft_path = Path(args[0])
    d = json.loads(draft_path.read_text(encoding="utf-8"))
    history = load_history()
    validate(d, history, update)
    if update:
        history = remove_existing(d["filename"], history)
        if any(h["topic_key"] == d["topic_key"] for h in history):
            fail(f"このネタは別の記事ですでに書いています: {d['topic_key']}")

    now = datetime.now(JST)
    date_dot = d.get("date") or now.strftime("%Y.%m.%d")
    date_iso = date_dot.replace(".", "-")
    updated_dot = now.strftime("%Y.%m.%d")  # 最終更新日は作った日(--update なら作り直した日)
    updated_iso = updated_dot.replace(".", "-")

    build_page(d, date_dot, updated_dot)

    tags = ", ".join(f"'{js_str(t)}'" for t in d["tags"])
    insert_after("articles.html", "const articles = [",
                 f"    {{ cat: 'lol', href: '{d['filename']}', title: '{js_str(d['title'])}', "
                 f"date: '{date_dot}', tags: [{tags}] }},")

    lane = lane_of(d)
    insert_after("index.html", "const ARTICLES = [",
                 "    {\n"
                 f"      url:     '{d['filename']}',\n"
                 + (f"      lane:    '{lane}',\n" if lane else "") +
                 "      cat:     'League of Legends',\n"
                 f"      title:   '{js_str(d['title'])}',\n"
                 f"      excerpt: '{js_str(d['excerpt'])}',\n"
                 f"      date:    '{date_dot}',\n"
                 "    },")

    sm = read("sitemap.xml")
    if "</urlset>" not in sm:
        fail("sitemap.xml に </urlset> が見つかりません")
    entry = (f"  <url>\n    <loc>https://marigura.com/{d['filename']}</loc>\n"
             f"    <lastmod>{updated_iso}</lastmod>\n    <changefreq>monthly</changefreq>\n"
             f"    <priority>0.7</priority>\n  </url>\n")
    write("sitemap.xml", sm.replace("</urlset>", entry + "\n</urlset>", 1))

    history.append({"date": date_iso, "type": d["type"], "topic_key": d["topic_key"],
                    "filename": d["filename"], "title": d["title"]})
    (AUTO / "history.json").write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8")

    # ノアのレビュー用テキスト版
    src_lines = "\n".join(f"・{s.get('title') or ''} {s['url']}" for s in d["sources"])
    txt = (f"タイトル: {d['title']}\nカテゴリ: {d['category']}\nファイル名: {d['filename']}\n"
           f"説明文: {d['description']}\n\n{html_to_text(d['body_html'])}\n\n【出典】\n{src_lines}\n")
    draft_path.with_suffix(".txt").write_text(txt, encoding="utf-8")

    print(f"✅ {'作り直し' if update else '公開準備'}完了: {d['filename']}({text_len(d['body_html'])}文字)")


if __name__ == "__main__":
    main()
