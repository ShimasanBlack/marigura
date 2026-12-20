#!/usr/bin/env python3
"""
記事の「最終更新日」を付け直すスクリプト(MariGura Hub)

使い方:
    python3 auto/touch.py lol-top.html                 # 記事を直したあと。最終更新日を今日(日本時間)にする
    python3 auto/touch.py lol-top.html lol-jg.html     # 複数まとめて
    python3 auto/touch.py lol-top.html --date 2026.12.20   # 日付を指定する
    python3 auto/touch.py --init                       # 最初の1回だけ: 全記事に最終更新の行を付ける(日付は変えない)

やること:
  1. 記事ページの「最終更新：YYYY年M月D日」を書き換える(行がなければ投稿日の横に足す)
  2. sitemap.xml のその記事の <lastmod> を書き換える(なければ足す)

注意: 中身を直していない記事には使わない。日付だけ新しくすると、
      Google に「日付の偽装」と見られて逆効果になることがある。
"""
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))


def fail(msg):
    print(f"❌ {msg}")
    sys.exit(1)


def ja(date_dot):
    y, m, d = (int(x) for x in date_dot.split("."))
    return f"{y}年{m}月{d}日"


def set_page_updated(fn, date_dot):
    p = ROOT / fn
    s = p.read_text(encoding="utf-8")
    span = f'<span class="article-updated">最終更新：{ja(date_dot)}</span>'
    if 'class="article-updated"' in s:
        s = re.sub(r'<span class="article-updated">[^<]*</span>', span, s, count=1)
    else:
        m = re.search(r'(\n([ \t]*)<span class="article-date">[^<]*</span>)', s)
        if not m:
            fail(f"{fn}: 投稿日(article-date)が見つかりません")
        s = s.replace(m.group(1), m.group(1) + "\n" + m.group(2) + span, 1)
    # 見た目(CSS)がなければ投稿日と同じにする
    if ".article-updated" not in s:
        s, n = re.subn(r"\.article-date \{", ".article-date, .article-updated {", s, count=1)
        if not n:
            fail(f"{fn}: .article-date のCSSが見つかりません")
    p.write_text(s, encoding="utf-8")


def set_sitemap_lastmod(fn, date_dot):
    p = ROOT / "sitemap.xml"
    s = p.read_text(encoding="utf-8")
    iso = date_dot.replace(".", "-")
    loc = f"<loc>https://marigura.com/{fn}</loc>"
    m = re.search(r"([ \t]*)" + re.escape(loc) + r"\n(?:([ \t]*)<lastmod>[^<]*</lastmod>\n)?", s)
    if not m:
        print(f"⚠️ {fn} は sitemap.xml にないので、サイトマップはそのままです")
        return
    indent = m.group(1)
    s = s[:m.start()] + f"{indent}{loc}\n{indent}<lastmod>{iso}</lastmod>\n" + s[m.end():]
    p.write_text(s, encoding="utf-8")


def article_date(fn):
    s = (ROOT / fn).read_text(encoding="utf-8")
    m = re.search(r'<span class="article-date">(\d{4}\.\d{2}\.\d{2})</span>', s)
    if not m:
        fail(f"{fn}: 投稿日(article-date)が読めません")
    return m.group(1)


def main():
    args = sys.argv[1:]
    if args == ["--init"]:
        sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        files = re.findall(r"<loc>https://marigura\.com/(lol-[^<]+\.html)</loc>", sm)
        for fn in files:
            s = (ROOT / fn).read_text(encoding="utf-8")
            m = re.search(r'<span class="article-updated">最終更新：(\d+)年(\d+)月(\d+)日</span>', s)
            d = f"{m.group(1)}.{int(m.group(2)):02d}.{int(m.group(3)):02d}" if m else article_date(fn)
            set_page_updated(fn, d)
            set_sitemap_lastmod(fn, d)
            print(f"✅ {fn}: 最終更新 {d}")
        return

    date_dot = datetime.now(JST).strftime("%Y.%m.%d")
    if "--date" in args:
        i = args.index("--date")
        if i + 1 >= len(args) or not re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", args[i + 1]):
            fail("--date は 2026.12.20 の形で書いてください")
        date_dot = args[i + 1]
        del args[i:i + 2]
    if not args:
        fail("使い方: python3 auto/touch.py 記事.html [記事.html ...] [--date YYYY.MM.DD]")
    for fn in args:
        if not re.fullmatch(r"lol-[A-Za-z0-9_-]+\.html", fn) or not (ROOT / fn).exists():
            fail(f"記事が見つかりません: {fn}")
        set_page_updated(fn, date_dot)
        set_sitemap_lastmod(fn, date_dot)
        print(f"✅ {fn}: 最終更新を {date_dot} にしました")


if __name__ == "__main__":
    main()
