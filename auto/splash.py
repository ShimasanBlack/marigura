#!/usr/bin/env python3
"""
公式スプラッシュアート(チャンピオンの絵)を用意するスクリプト(MariGura Hub)

使い方:
    python3 auto/splash.py Ryze ライズ      # 画像を images/ に保存して、記事に貼るHTMLを表示する

- 1つ目は Data Dragon の英語ID(例: Ryze / MasterYi / ウーコンは MonkeyKing)、2つ目は公式の日本語名。
- 英語IDと日本語名が公式データと合わないときは止まる。
- チャンピオン解説(type: champion)では publish.py が自動で使うので、このコマンドは不要。
"""
import io
import json
import re
import sys
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://ddragon.leagueoflegends.com"
SIZE = (1000, 590)


class SplashError(Exception):
    """指定が間違っているとき(直してから再実行する)"""


def _get(url):
    with urllib.request.urlopen(url, timeout=20) as r:
        return r.read()


def path_of(champ_id):
    if not re.fullmatch(r"[A-Za-z]+", champ_id):
        raise SplashError(f"チャンピオンの英語IDは英字だけで書いてください: {champ_id}")
    name = "wukong" if champ_id == "MonkeyKing" else champ_id.lower()
    return f"images/splash-{name}.jpg"


def ensure(champ_id, ja_name):
    """画像がなければ公式データから保存する。通信できないときは OSError になる"""
    rel = path_of(champ_id)
    if (ROOT / rel).exists():
        return rel
    version = json.loads(_get(f"{BASE}/api/versions.json"))[0]
    champs = json.loads(_get(f"{BASE}/cdn/{version}/data/ja_JP/champion.json"))["data"]
    if champ_id not in champs:
        raise SplashError(f"公式データにない英語IDです: {champ_id}")
    if champs[champ_id]["name"] != ja_name:
        raise SplashError(f"名前が合いません: {champ_id} の公式名は「{champs[champ_id]['name']}」です(指定: {ja_name})")
    data = _get(f"{BASE}/cdn/img/champion/splash/{champ_id}_0.jpg")
    try:
        from PIL import Image
        buf = io.BytesIO()
        Image.open(io.BytesIO(data)).convert("RGB").resize(SIZE, Image.LANCZOS).save(
            buf, "JPEG", quality=80, optimize=True, progressive=True)
        data = buf.getvalue()
    except ImportError:
        pass  # Pillow がない環境では元のサイズのまま保存する
    (ROOT / rel).write_bytes(data)
    return rel


def figure(rel, ja_name, lazy=True):
    n = escape(ja_name)
    return (f'<figure style="margin:1rem 0 1.4rem;">\n'
            f'  <img src="{rel}" alt="{n}の公式スプラッシュアート" width="{SIZE[0]}" height="{SIZE[1]}"'
            f'{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""}'
            f' style="display:block;width:100%;height:auto;border-radius:8px;">\n'
            f'  <figcaption style="font-size:.75rem;color:#6c757d;text-align:center;margin-top:.4rem;">'
            f'画像：Riot Games（{n}）</figcaption>\n</figure>')


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("使い方: python3 auto/splash.py 英語ID 日本語名")
    try:
        print(figure(ensure(sys.argv[1], sys.argv[2]), sys.argv[2]))
    except (SplashError, OSError) as e:
        sys.exit(f"❌ {e}")
