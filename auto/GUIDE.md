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

- Riotのロゴ・商標(LoLのロゴ、Riotのロゴなど)が入った画像は使わない。
- Riot公式サイトやData Dragonの画像を直リンクしない(publish.py が外部画像を拒否する)。スプラッシュアートは `auto/splash.py` で `images/` に保存して使う。
- 免責表記(riot-notice。Riotの「Legal Jibber Jabber」ポリシーに基づく文言)はテンプレートに入っているので消さない。
- 他サイトの記事の焼き直しや、中身の薄い水増し記事にしない。毎回「この記事でしかわからない視点」(初心者がどう動けばいいか、など)を入れる。
- 煽りタイトル・事実と違うタイトルにしない。

---

## 4. 文体・構成

サイトの既存記事(例: lol-lose.html、lol-top.html)に合わせる。

- 初心者向け。結論を先に書く。短い文。「👉」の箇条書きを多めに使う。
- タイトルは32文字前後、【】で要点を補足(例: `パッチ26.24解説【初心者が知るべき変更5つ】`)。
- **3〜5分で読める長さにする**:本文は1,500〜3,000文字(タグと図の中の文字を除く。publish.py がチェックする)。長くなったら、初心者に関係の薄い細かい変更や説明を削って、大事なことに絞る。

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

### スプラッシュアート(2026-12-31 先生の指定)

- **チャンピオン解説(champion)**:タイトルのすぐ下に、そのチャンピオンの公式スプラッシュアートを1枚入れる。下書きJSONに `splash` を書けば、publish.py が画像の保存と貼り付けを自動でする。body_html には書かない。
- **パッチ解説(patch)**:見出しで大きく扱うチャンピオンだけ(1〜2枚)。`python3 auto/splash.py Vayne ヴェイン` を実行し、表示されたHTMLを見出しのすぐ下に貼る。
- **ニュース(news)**:特定のチャンピオンの話のときだけ、パッチ解説と同じ方法で入れる。
- 保存された `images/splash-*.jpg` も、記事と一緒にコミットする。
- 絵を取得できなかったときは絵なしで作られるので、先生への報告に書く。

### 図・画像(あると分かりやすい。無理に入れなくてよい)

記事1本につき0〜4枚まで(タイトル下のスプラッシュアートは数えない)。「文章だけだと分かりにくい所」にだけ入れる。

**① 自作の図(インラインSVG)**:流れ・比較・数値の変化など。中の数値・名前は情報源にあるものだけ使う。図の中の文字は本文の文字数に数えない。

```html
<figure style="margin:1.8rem 0;">
  <svg viewBox="0 0 560 240" width="100%" role="img" aria-label="図の内容の説明" style="display:block;max-width:560px;margin:0 auto;background:#12161f;border:1px solid #262c39;border-radius:10px;" font-family="inherit">…</svg>
  <figcaption style="font-size:.8rem;color:#a3abba;text-align:center;margin-top:.5rem;">図1:…(公式の○○をもとに作成)</figcaption>
</figure>
```
色はサイト(黒と金)に合わせる(背景 #12161f、金 #d6b45c、強化の棒 #2f9e6e・文字 #5cc99a、弱体化の棒 #e05555・文字 #ff8a8a、変更前の棒 #5b6475、文字 #eef0f5、薄い文字 #a3abba、金の上の文字 #14100a)。白い背景や黒い文字は使わない。スマホでも読めるよう、文字は14px以上(viewBox 幅560基準)。

**② 公式の画像**(Riotの「Legal Jibber Jabber」ポリシーの範囲で使う。2026-12-22 先生了承):
- 使ってよいのは、公式記事・パッチノートの説明用の画像(スキンの見本、ゲーム画面、説明図など)。**ロゴ・商標が入った画像は使わない**(必ず画像を開いて確認する)。
- 直リンクせず、`images/` に保存して相対パスで入れる。ファイル名は `images/YYYYMMDD-短い英語.png` など。重い画像(500KB超)は縮小する。
- `alt` を付け、キャプションに **「画像:Riot Games(出典の記事名)」** と書く(publish.py がチェックする)。
- 画像を貼るだけにしない。何を見ればいいかを本文で解説する。
- Riotから削除を求められたら、すぐに外す。
- 画像をダウンロードできない(作業環境から接続できない)ときは、使わずに ① の自作の図にする。

```html
<figure style="margin:1.8rem 0;">
  <img src="images/20261222-ranked-rush-champselect.png" alt="チャンピオン選択画面で敵のロールが表示されている様子" style="display:block;max-width:100%;height:auto;margin:0 auto;border-radius:8px;">
  <figcaption style="font-size:.8rem;color:#a3abba;text-align:center;margin-top:.5rem;">画像:Riot Games(/dev:ランクラッシュ)</figcaption>
</figure>
```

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
  "splash": {"id": "Ryze", "name": "ライズ"},
  "sources": [{"title": "パッチ26.24 ノート(公式)", "url": "https://www.leagueoflegends.com/ja-jp/news/..."}],
  "body_html": "<div class=\"intro-box\">…</div>…"
}
```

- `splash`: チャンピオン解説だけに書く(必須)。`id` は Data Dragon の英語ID(ウーコンは `MonkeyKing`)、`name` は公式の日本語名。ほかの種類では行ごと消す
- `category`: `パッチノート解説` / `チャンピオン解説` / `ニュース`
- `filename`: patch → `lol-patch-26-24.html` / champion → `lol-champ-ahri.html` / news → `lol-news-20261221-winter-event.html`

---

## 6. 1日の流れ(ユウカ → ノア → ユウカ → 先生)

| 時刻(JST) | 誰が | やること |
|---|---|---|
| 5:47 | ユウカ | 記事を書いて `draft/YYYY-MM-DD` にpush、ai-share にレビュー依頼を置く(手順A) |
| 6:45ごろ | ノア | 依頼を読んで検閲し、ai-share にレビュー結果を置く |
| 7:40 | ユウカ | レビューを読んで必要なら修正し、push して先生に報告(手順B) |
| 8:00〜 | 先生 | 確認してOKならマージ(=公開)※安定するまで |

レビューのやり取りは非公開リポジトリ **ShimasanBlack/ai-share** の `受け渡し/marigura-review/YYYY-MM-DD/` で行う。

### 手順A:執筆(5:47)

1. `auto/config.json` の `mode` を読む。
2. 1〜2の通りネタを決めて調べる。
3. 下書きJSONを書き、`python3 auto/publish.py auto/drafts/YYYY-MM-DD.json` を実行(エラーが出たら直して再実行)。テキスト版 `auto/drafts/YYYY-MM-DD.txt` も自動で作られる。
4. 生成されたHTMLを開いて、数値・名前を情報源ともう一度照合する。
5. marigura で `draft/YYYY-MM-DD` ブランチを作ってコミットし、push する。
6. ai-share の `受け渡し/marigura-review/YYYY-MM-DD/` に次の2つを置き、`作業ログ.md` に1行追記してpushする。
   - `記事本文.txt`:手順3のテキスト版をそのままコピー
   - `依頼.md`:`受け渡し/marigura-review/README.md` の「依頼.md の書式」どおり
7. 先生に「執筆完了・ノアのレビュー待ち」と短く報告する。

### 手順B:修正(7:40)

1. ai-share を pull し、`受け渡し/marigura-review/YYYY-MM-DD/ノアのレビュー.md` を読む。
2. **ファイルが無い場合**:修正せず、先生に「ノアのレビューが届いていない」と報告して、確認用URLを渡す。
3. **判定が OK の場合**:修正なし。
4. **判定が 要修正 の場合**:指摘を1つずつ情報源で確かめる。正しい指摘だけ下書きJSONに反映し、`python3 auto/publish.py auto/drafts/YYYY-MM-DD.json --update` で作り直して、同じ `draft/YYYY-MM-DD` ブランチにpushする。ノアの指摘でも、情報源と食い違うものは直さない。
5. ai-share の同じフォルダに `ユウカの対応.md`(指摘ごとに「修正した/修正しない+理由」)を置き、`作業ログ.md` に追記してpushする。
6. 公開:
   - `mode: review` → 先生に報告して終わり。先生が確認URLからマージすると公開される。
     確認用URL: `https://github.com/ShimasanBlack/marigura/compare/main...draft/YYYY-MM-DD`
   - `mode: auto` → ノアの判定が OK(または要修正を対応済み)なら、ユウカが `draft/YYYY-MM-DD` を main にマージしてpushし、公開する。ノアのレビューが無い日は公開せず、先生に報告する。
7. 報告には、記事タイトル・ノアの判定・直したところ・確認用URL(公開した場合は記事URL)を入れる。

---

## 最終更新日のつけ方

- `publish.py` で作った記事は、作った日(`--update` なら作り直した日)が「最終更新」とサイトマップの `lastmod` に自動で入る。
- 手で書いた記事(lol-top.html など)の中身を直したら、`python3 auto/touch.py 記事.html` を実行する。最終更新日とサイトマップの `lastmod` が今日(日本時間)になる。
- 中身を直していない記事の日付だけを新しくしない(Googleに日付の偽装と見られることがある)。
