// ============================================================
// サイト内検索（全ページ共通）
//   ・class="search-btn" のボタンを押すと、検索の窓が開く
//   ・記事のデータは index.html の ARTICLES をそのまま使う。
//     記事を追加したときに、このファイルを直す必要はない
// ============================================================
(() => {
  const LANE_WORDS = { top: 'top トップ', jg: 'jg ジャングル', mid: 'mid ミッド', bot: 'bot adc ボット', sup: 'sup サポート' };
  const normalize = s => s.normalize('NFKC').toLowerCase();

  const style = document.createElement('style');
  style.textContent = `
    .ss { display: none; position: fixed; inset: 0; z-index: 200; padding: 96px 18px 18px; background: rgba(0,0,0,.75); color: #eef0f5; font-family: 'Noto Sans JP', sans-serif; line-height: 1.6; }
    .ss.open { display: block; }
    .ss-box { max-width: 600px; margin: 0 auto; background: #12161f; border: 1px solid #4a4028; }
    .ss-row { display: flex; align-items: center; padding-left: 16px; }
    .ss-input { flex: 1; min-width: 0; height: 56px; background: none; border: 0; outline: 0; color: inherit; font: inherit; font-size: 16px; }
    .ss-input::placeholder { color: #a3abba; opacity: 1; }
    .ss-input::-webkit-search-cancel-button { display: none; }
    .ss-close { width: 56px; height: 56px; background: none; border: 0; color: #a3abba; font-size: 18px; cursor: pointer; }
    .ss-close:focus-visible, .ss-results a:focus-visible { outline: 2px solid #d6b45c; outline-offset: -2px; }
    .ss-results { max-height: 55vh; overflow-y: auto; }
    .ss-results a, .ss-results p { display: block; margin: 0; padding: 13px 16px; border-top: 1px solid #262c39; font-size: 15px; color: #eef0f5; text-decoration: none; }
    .ss-results a:hover { color: #d6b45c; }
    .ss-results p { color: #a3abba; }`;
  document.head.append(style);

  const box = document.createElement('div');
  box.className = 'ss';
  box.innerHTML = `
    <div class="ss-box" role="dialog" aria-modal="true" aria-label="記事を検索">
      <div class="ss-row">
        <input class="ss-input" type="search" placeholder="記事を検索する..." aria-label="検索する言葉">
        <button class="ss-close" type="button" aria-label="閉じる">✕</button>
      </div>
      <div class="ss-results" aria-live="polite"></div>
    </div>`;
  document.body.append(box);
  const input = box.querySelector('.ss-input');
  const results = box.querySelector('.ss-results');

  // index.html の「const ARTICLES = [ ... ];」から、記事の情報を取り出す
  function readArticles(html) {
    const list = html.match(/const ARTICLES = \[([\s\S]*?)\n\s*\];/);
    if (!list) throw new Error('ARTICLES が見つかりません');
    return list[1].split(/\n\s*\},?/).map(block => {
      const get = name => {
        const m = block.match(new RegExp(`\\b${name}:\\s*'((?:\\\\.|[^'\\\\])*)'`));
        return m ? m[1].replace(/\\(.)/g, '$1') : '';
      };
      return { url: get('url'), lane: get('lane'), title: get('title'), excerpt: get('excerpt') };
    }).filter(a => a.url && a.title);
  }

  let loading;
  function loadArticles() {
    loading ??= fetch('index.html')
      .then(res => { if (!res.ok) throw new Error(res.status); return res.text(); })
      .then(readArticles)
      .catch(e => { loading = undefined; throw e; });
    return loading;
  }

  function message(text) {
    const p = document.createElement('p');
    p.textContent = text;
    results.replaceChildren(p);
  }

  async function show() {
    const query = input.value;
    const words = normalize(query).split(/\s+/).filter(Boolean);
    if (!words.length) { results.replaceChildren(); return; }
    let articles;
    try {
      articles = await loadArticles();
    } catch {
      message('記事を読み込めませんでした。少し待ってから、もう一度試してください。');
      return;
    }
    if (query !== input.value) return; // 読み込み中に入力が変わったとき
    const hits = articles.filter(a => {
      const text = normalize(`${a.title} ${a.excerpt} ${LANE_WORDS[a.lane] || ''}`);
      return words.every(w => text.includes(w));
    });
    if (!hits.length) { message('見つかりませんでした。別の言葉で試してください。'); return; }
    results.replaceChildren(...hits.map(a => {
      const link = document.createElement('a');
      link.href = a.url;
      link.textContent = a.title;
      return link;
    }));
  }

  let opener;
  function open(e) {
    opener = e.currentTarget;
    box.classList.add('open');
    input.focus();
    loadArticles().catch(() => {});
  }
  function close() {
    box.classList.remove('open');
    opener?.focus();
  }

  document.querySelectorAll('.search-btn').forEach(b => b.addEventListener('click', open));
  box.querySelector('.ss-close').addEventListener('click', close);
  box.addEventListener('click', e => { if (e.target === box) close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && box.classList.contains('open')) close(); });
  input.addEventListener('input', show);
})();
