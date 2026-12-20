# LoL自動記事 作成ガイド(MariGura Hub)

毎日の自動実行で、このガイドに従って1日1本の記事を作る。
**事実の正確さが最優先。確認できないことは書かない。**

---

## 1. 今日のネタの決め方(上から順に判定)

1. **パッチノート解説(type: patch)**
   - 公式の日本語パッチノート一覧 https://www.leagueoflegends.com/ja-jp/news/tags/patch-notes/ を確認する。
   - 最新パッチ(例: 26.24)の `topic_key`(`patch-26.24`)が `auto/history.json` に無ければ、今日はこれを書く。
2. **ニュースまとめ(type: news)**
   - 前回の自動記事が `champion` で、かつ直近7日以内に公式ニュース(https://www.leagueoflegends.com/ja-jp/news/ )に記事にできる話題(新チャンピオン、イベント、新スキン、システム変更、大会など)がある場合。
   - `topic_key` は `news-YYYYMMDD-英語スラッグ`(例: `news-20261221-winter-event`)。
3. **チャンピオン・ビルド解説(type: champion)**
   - 上のどれにも当たらない日はこれ。
   - 選び方の優先順: ①最新パッチで強化されたチャンピオン ②初心者向けで扱いやすいチャンピオン ③まだ記事にしていないチャンピオン。
   - `topic_key` は `champ-英語名`(例: `champ-ahri`)。同じチャンピオンは90日以内に再度書かない(大きな変更があった場合を除く)。

`auto/history.json` を必ず読み、同じ `topic_key` は書かない(publish.py も重複を拒否する)。

---

## 2. 調べ方と情報源のルール

- 数値・変更内容は**公式の日本語パッチノート**から取る。チャンピオン名・スキル名・アイテム名は**公式の日本語表記**に合わせる。
- ビルド・ルーン・勝率は統計サイト(例: u.gg / op.gg / lolalytics など)を確認し、「パッチ○○時点」と明記する。**勝率などの数字は、実際にページで確認できたものだけ**書く。
- 使った情報源はすべて `sources` に入れる(最低1件、パッチ記事は公式パッチノート必須)。
- 確認できなかった点は書かない。推測で数字や名前を埋めない。
- 公式の文章をそのまま長く写さない。自分の言葉で、初心者向けに「何が変わって、どう影響するか」を解説する。数値の変更表(前→後)は載せてよい。
- 前のパッチの情報と混ざらないよう、パッチ番号を必ず確認する。

## 3. 禁止事項(Riotの規約・Googleの方針)

- Riotのロゴ・商標画像を使わない。Riot公式サイトやData Dragonの画像を直リンクしない(publish.py が外部画像を拒否する)。
- 免責表記(riot-notice)はテンプレートに入っているので消さない。
- 他サイトの記事の焼き直しや、中身の薄い水増し記事にしない。毎回「この記事でしかわからない視点」(初心者がどう動けばいいか、など)を入れる。
- 煽りタイトル・事実と違うタイトルにしない。

---

## 4. 文体・構成

サイトの既存記事(例: lol-lose.html、lol-top.html)に合わせる。

- 初心者向け。結論を先に書く。短い文。「👉」の箇条書きを多めに使う。
- タイトルは32文字前後、【】で要点を補足(例: `パッチ26.24解説【初心者が知るべき変更5つ】`)。
- 本文は1,500文字以上(タグを除く)。

### 構成テンプレート

**patch**: 導入(intro-box: このパッチの要点3つ) → 注目の変更(チャンピオン別に h2、変更表) → アイテム・システム変更 → 初心者はどうすればいい? → まとめ(summary-section)

**champion**: 導入(どんな人におすすめか) → 強み・弱み → スキル解説 → おすすめルーン・サモナースペル・ビルド(build-grid) → 立ち回り(序盤/中盤/集団戦) → まとめ

**news**: 導入(何が起きたか3行) → 詳細 → プレイヤーへの影響・やっておくこと → まとめ

### 使えるHTMLパーツ(body_html の中で使う)

```html
<div class="intro-box">
  <p class="intro-lead">このパッチのポイント👇</p>
  <ul class="intro-list"><li>…</li></ul>
  <p class="intro-conclusion"><strong>…</strong></p>
</div>

<p class="lead">導入文</p>

<section class="sec">
  <h2>見出し</h2>
  <h3>小見出し</h3>
  <p>本文</p>
  <ul class="dots"><li>…</li></ul>
</section>

<div class="tbl-wrap"><table class="change-table">
  <tr><th>項目</th><th>変更前</th><th>変更後</th></tr>
  <tr><td><span class="tag buff">強化</span>Q 基本ダメージ</td><td>60</td><td>70</td></tr>
</table></div>
<!-- タグ: buff(強化) / nerf(弱体化) / adjust(調整) / new(新規) -->

<div class="build-grid">
  <div class="build-card"><p class="bc-label">キーストーン</p><p class="bc-value">…</p></div>
</div>

<div class="info-box">補足</div>
<div class="warn-box">注意</div>

<div class="summary-section">
  <p class="summary-title">🎯 まとめ(ここだけ覚えればOK)</p>
  <ul class="summary-list"><li>…</li></ul>
  <p class="summary-note">…</p>
</div>
```

`<script>`・`<iframe>`・外部画像・onclick などは使わない。

---

## 5. 下書きJSONの形式

`auto/drafts/YYYY-MM-DD.json` に保存する。

```json
{
  "type": "patch",
  "topic_key": "patch-26.24",
  "filename": "lol-patch-26-24.html",
  "title": "パッチ26.24解説【初心者が知るべき変更5つ】",
  "title_html": "パッチ26.24解説<br><span class=\"hl\">初心者が知るべき変更5つ</span>",
  "category": "パッチノート解説",
  "description": "検索結果に出る説明文(50〜160文字)",
  "excerpt": "トップページの記事カードに出る短い紹介文",
  "tags": ["パッチ", "26.24"],
  "sources": [{"title": "パッチ26.24 ノート(公式)", "url": "https://www.leagueoflegends.com/ja-jp/news/..."}],
  "body_html": "<div class=\"intro-box\">…</div>…"
}
```

- `category`: `パッチノート解説` / `チャンピオン解説` / `ニュース`
- `filename`: patch → `lol-patch-26-24.html` / champion → `lol-champ-ahri.html` / news → `lol-news-20261221-winter-event.html`

---

## 6. 毎日の手順

1. `auto/config.json` の `mode` を読む。
2. 1〜2の通りネタを決めて調べる。
3. 下書きJSONを書き、`python3 auto/publish.py auto/drafts/YYYY-MM-DD.json` を実行(エラーが出たら直して再実行)。
4. 生成されたHTMLを開いて、数値・名前を情報源ともう一度照合する。
5. コミットしてpushする。
   - `mode: review` → `draft/YYYY-MM-DD` ブランチにpush。確認用URL: `https://github.com/ShimasanBlack/marigura/compare/main...draft/YYYY-MM-DD`
   - `mode: auto` → `main` に直接push(GitHub Pagesで公開される)。
6. 書いた記事のタイトル・ネタ・情報源・確認用URLを報告する。
