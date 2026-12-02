#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
コンプリートパック特典ウィジェット: StreamTicker & RuleBoard PRO
- 初見さん向けルール・お知らせ自動スライドボード＋画面下部ニュース速報風テロップ（全8テーマ統一）
"""

from .common import cf_demo_tracking_js, get_themes_json


def build_stream_ticker_html(variant: str = "pro", booth_shop_url: str = "#booth-shop") -> str:
    is_demo = variant == "demo"
    themes_json = get_themes_json(is_pro=True)
    edition_badge = "LIVE DEMO (コンプリートパック特典)" if is_demo else "PRO限定特典"
    tracking_html = cf_demo_tracking_js("booth-ticker") if is_demo else ""

    demo_bar_html = ""
    if is_demo:
        demo_bar_html = f"""
  <div class="demo-banner">
    <div><strong>📢 StreamTicker &amp; RuleBoard PRO（パック特典デモ）</strong> — 自動ページ送り配信ルールボード＆速報テロップをブラウザで体験！</div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <a href="../index.html" class="demo-btn secondary">← 全ツールデモ一覧</a>
      <a href="{booth_shop_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','complete-pack')" class="demo-btn primary">🛒 コンプリートパックをBOOTHで見る &raquo;</a>
    </div>
  </div>
"""

    html = """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StreamTicker &amp; RuleBoard __EDITION_BADGE__ | OBS透過・配信ルール＆テロップ</title>
  <style>
    :root {
      --bg: rgba(10, 14, 28, 0.90);
      --card: rgba(16, 24, 46, 0.94);
      --border: #00f0ff;
      --accent: #ff2a85;
      --accent2: #00f0ff;
      --text: #f8fafc;
      --muted: #94a3b8;
      --glow: 0 0 24px rgba(0, 240, 255, 0.35);
      --font: 'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 100%; height: 100%;
      background: __BODY_BG__;
      color: var(--text);
      font-family: var(--font);
      overflow: hidden;
    }
    body.bg-obs { background: transparent !important; }
    body.bg-dark { background: radial-gradient(circle at 25% 20%, #1e293b 0%, #090d16 70%) !important; }
    body.bg-green { background: #00b140 !important; }

    .demo-banner {
      position: fixed; top: 0; left: 0; right: 0; z-index: 90;
      background: rgba(9, 13, 22, 0.94); border-bottom: 2px solid #fde047;
      padding: 8px 16px; display: flex; align-items: center; justify-content: space-between;
      flex-wrap: wrap; gap: 8px; font-size: 0.82rem; color: #f8fafc;
    }
    .demo-btn { text-decoration: none; font-weight: 900; padding: 6px 12px; border-radius: 8px; font-size: 0.78rem; display: inline-block; }
    .demo-btn.primary { background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; }
    .demo-btn.secondary { background: #1e293b; color: #38bdf8; border: 1px solid #38bdf8; }

    .rule-board-wrap {
      position: fixed; top: __BOARD_TOP__; left: 24px;
      width: min(440px, 88vw);
      background: var(--bg);
      border: 3px solid var(--border);
      border-radius: 20px;
      box-shadow: var(--glow);
      padding: 16px 20px;
      backdrop-filter: blur(10px);
    }
    .rb-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
    .rb-badge {
      background: var(--accent); color: #fff; font-size: 0.72rem; font-weight: 900;
      padding: 3px 10px; border-radius: 999px;
    }
    .rb-dots { display: flex; gap: 6px; }
    .rb-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--muted); opacity: 0.4; }
    .rb-dot.active { background: var(--accent2); opacity: 1; transform: scale(1.2); }
    .rb-title { font-size: 1.05rem; font-weight: 900; color: var(--accent2); margin-bottom: 6px; }
    .rb-body { font-size: 0.88rem; color: var(--text); line-height: 1.6; min-height: 62px; white-space: pre-line; }

    .ticker-bar {
      position: fixed; left: 0; right: 0; bottom: 0;
      height: 50px;
      background: var(--bg);
      border-top: 3px solid var(--border);
      display: flex; align-items: center; overflow: hidden;
      box-shadow: var(--glow);
    }
    .ticker-tag {
      background: var(--accent); color: #fff; font-weight: 900; font-size: 0.84rem;
      padding: 0 18px; height: 100%; display: flex; align-items: center; white-space: nowrap; z-index: 2;
    }
    .ticker-viewport { flex: 1; overflow: hidden; white-space: nowrap; }
    .ticker-track {
      display: inline-block; padding-left: 100%;
      font-size: 0.96rem; font-weight: 800; color: var(--text);
      animation: scrollMarquee 22s linear infinite;
    }
    @keyframes scrollMarquee {
      0% { transform: translateX(0); }
      100% { transform: translateX(-100%); }
    }

    .ui-toggle-bar { position: fixed; top: __CTRL_TOP__; right: 14px; z-index: 80; display: flex; gap: 6px; transition: opacity 0.25s; }
    body.stream-mode .ui-toggle-bar { opacity: 0.08; }
    body.stream-mode .ui-toggle-bar:hover { opacity: 1; }
    .ctrl-pill {
      background: rgba(15, 23, 42, 0.92); color: #f8fafc;
      border: 1.5px solid #38bdf8; border-radius: 10px; padding: 7px 12px; font-size: 0.78rem; font-weight: 800; cursor: pointer;
    }
    .drawer {
      position: fixed; top: __DRAWER_TOP__; right: 14px; bottom: 64px; width: min(370px, 92vw);
      background: rgba(10, 15, 28, 0.97); color: #f8fafc; border: 2px solid #38bdf8;
      border-radius: 16px; padding: 16px; overflow-y: auto; z-index: 85;
      display: none; flex-direction: column; gap: 11px;
    }
    .drawer.open { display: flex; }
    .drawer h3 { font-size: 0.94rem; color: #fde047; display: flex; justify-content: space-between; align-items: center; }
    .field label { display: block; font-size: 0.75rem; color: #94a3b8; font-weight: 800; margin-bottom: 4px; }
    .field input, .field select, .field textarea {
      width: 100%; background: #090d16; color: #f8fafc;
      border: 1px solid rgba(56,189,248,0.45); border-radius: 8px; padding: 8px 10px; font-size: 0.82rem; font-family: inherit;
    }
    .field textarea { min-height: 92px; }
    .row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .btn-sm { padding: 7px 10px; border-radius: 8px; border: 1px solid #475569; background: #1e293b; color: #f8fafc; font-size: 0.75rem; font-weight: 800; cursor: pointer; }
    .btn-sm.accent { background: #e11d48; border-color: #fde047; color: #fff; }
  </style>
</head>
<body class="__INIT_BODY_CLASS__">
__DEMO_BAR_HTML__
  <div class="ui-toggle-bar">
    <button class="ctrl-pill" id="btnToggleStreamMode">🎥 配信モード</button>
    <button class="ctrl-pill" id="btnToggleDrawer">⚙ 設定パネル</button>
  </div>

  <div class="rule-board-wrap" id="ruleBoardWrap">
    <div class="rb-head">
      <span class="rb-badge" id="rbBadge">📌 INFO 1/3</span>
      <div class="rb-dots" id="rbDots"></div>
    </div>
    <div class="rb-title" id="rbTitle">初見さん大歓迎！</div>
    <div class="rb-body" id="rbBody"></div>
  </div>

  <div class="ticker-bar" id="tickerBar">
    <div class="ticker-tag" id="tickerTag">📢 LIVE INFO</div>
    <div class="ticker-viewport"><div class="ticker-track" id="tickerTrack"></div></div>
  </div>

  <aside class="drawer __INIT_DRAWER_CLASS__" id="settingsDrawer">
    <h3>⚙ RuleBoard &amp; Ticker 設定 <button class="btn-sm" id="btnCloseDrawer">✕</button></h3>
    <div class="row-2">
      <div class="field">
        <label>世界観テーマ</label>
        <select id="selTheme"></select>
      </div>
      <div class="field">
        <label>表示レイアウト</label>
        <select id="selLayout">
          <option value="both">ボード＋テロップ両方</option>
          <option value="board">ルールボードのみ</option>
          <option value="ticker">下部テロップのみ</option>
        </select>
      </div>
    </div>
    <div class="row-2">
      <div class="field">
        <label>スライド切替間隔(秒)</label>
        <input type="number" id="inpSlideSec" min="3" max="60" value="7" />
      </div>
      <div class="field">
        <label>テロップ速度(秒/周)</label>
        <input type="number" id="inpSpeedSec" min="8" max="60" value="22" />
      </div>
    </div>
    <div class="field">
      <label>背景プレビュー</label>
      <select id="selBg">
        <option value="bg-obs">透過（OBS本番用）</option>
        <option value="bg-dark">ダーク配信画面風</option>
        <option value="bg-green">クロマキー緑</option>
      </select>
    </div>
    <div class="field">
      <label>スライドボード項目（形式: 見出し｜本文 を1行ずつ）</label>
      <textarea id="txtSlides"></textarea>
    </div>
    <div class="field">
      <label>下部スクロールテロップ文言</label>
      <textarea id="txtTicker" style="min-height:66px;"></textarea>
    </div>
    <button class="btn-sm accent" id="btnApply">✅ 設定を反映して保存</button>
  </aside>

  <script>
(function() {
  const THEMES = __THEMES_JSON__;
  const STORAGE_KEY = 'streamticker_state_v1';
  const state = {
    theme: 'neon_cyber',
    layout: 'both',
    bg: '__INIT_BODY_CLASS__',
    slideSec: 7,
    speedSec: 22,
    slidesRaw: '🎉 初見さん大歓迎！｜お気軽に「初見です」とコメントしてね！高評価＆チャンネル登録もよろしくお願いします！\\n📌 配信のお約束｜ネタバレ・指示コメ・リスナー同士の過度な会話はお控えください。みんなで楽しく遊びましょう！\\n📣 告知＆ハッシュタグ｜感想ポストは #配信タグ まで！次回の特別企画配信もお楽しみに！',
    tickerText: '🔥 本日の配信へようこそ！初見さん大歓迎です ｜ チャンネル登録＆高評価よろしくお願いします ｜ 感想やスクショはハッシュタグ付きでポストしてね！'
  };

  let curSlide = 0;
  let slideTimer = null;

  function loadState() {
    try {
      const s = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
      if (s) Object.assign(state, s);
      if (!THEMES[state.theme]) state.theme = 'neon_cyber';
    } catch (e) {}
  }
  function saveState() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (e) {}
  }

  function getSlides() {
    const rows = (state.slidesRaw || '').split(/\\r?\\n/).map(l => l.trim()).filter(Boolean);
    return rows.map(r => {
      const p = r.split('｜');
      return { title: (p[0] || 'INFO').trim(), body: (p.slice(1).join('｜') || p[0]).trim() };
    });
  }

  function renderSlide() {
    const slides = getSlides();
    if (!slides.length) return;
    curSlide = curSlide % slides.length;
    const item = slides[curSlide];
    document.getElementById('rbBadge').textContent = `📌 INFO ${curSlide + 1}/${slides.length}`;
    document.getElementById('rbTitle').textContent = item.title;
    document.getElementById('rbBody').textContent = item.body;
    document.getElementById('rbDots').innerHTML = slides
      .map((_, i) => `<span class="rb-dot ${i === curSlide ? 'active' : ''}"></span>`)
      .join('');
  }

  function applyAll() {
    const t = THEMES[state.theme] || THEMES.neon_cyber;
    const root = document.documentElement;
    root.style.setProperty('--bg', t.bg);
    root.style.setProperty('--card', t.card);
    root.style.setProperty('--border', t.border);
    root.style.setProperty('--accent', t.accent);
    root.style.setProperty('--accent2', t.accent2);
    root.style.setProperty('--text', t.text);
    root.style.setProperty('--muted', t.muted);
    root.style.setProperty('--glow', t.glow);
    root.style.setProperty('--font', t.font);

    document.body.classList.remove('bg-obs', 'bg-dark', 'bg-green');
    document.body.classList.add(state.bg);

    document.getElementById('ruleBoardWrap').style.display = state.layout === 'ticker' ? 'none' : 'block';
    document.getElementById('tickerBar').style.display = state.layout === 'board' ? 'none' : 'flex';

    const track = document.getElementById('tickerTrack');
    track.textContent = state.tickerText;
    track.style.animationDuration = Math.max(8, state.speedSec) + 's';

    clearInterval(slideTimer);
    renderSlide();
    slideTimer = setInterval(() => { curSlide++; renderSlide(); }, Math.max(3, state.slideSec) * 1000);
  }

  loadState();
  const selTheme = document.getElementById('selTheme');
  selTheme.innerHTML = Object.entries(THEMES).map(([k, v]) => `<option value="${k}">${v.name}</option>`).join('');
  selTheme.value = state.theme;
  document.getElementById('selLayout').value = state.layout;
  document.getElementById('selBg').value = state.bg;
  document.getElementById('inpSlideSec').value = state.slideSec;
  document.getElementById('inpSpeedSec').value = state.speedSec;
  document.getElementById('txtSlides').value = state.slidesRaw;
  document.getElementById('txtTicker').value = state.tickerText;

  document.getElementById('btnApply').addEventListener('click', () => {
    state.theme = selTheme.value;
    state.layout = document.getElementById('selLayout').value;
    state.bg = document.getElementById('selBg').value;
    state.slideSec = Number(document.getElementById('inpSlideSec').value) || 7;
    state.speedSec = Number(document.getElementById('inpSpeedSec').value) || 22;
    state.slidesRaw = document.getElementById('txtSlides').value;
    state.tickerText = document.getElementById('txtTicker').value;
    curSlide = 0;
    saveState(); applyAll();
    if (window.boothTrack) window.boothTrack('play', 'booth-ticker-apply');
  });
  selTheme.addEventListener('change', () => { state.theme = selTheme.value; saveState(); applyAll(); });
  document.getElementById('selLayout').addEventListener('change', () => { state.layout = document.getElementById('selLayout').value; saveState(); applyAll(); });
  document.getElementById('selBg').addEventListener('change', () => { state.bg = document.getElementById('selBg').value; saveState(); applyAll(); });
  document.getElementById('btnToggleDrawer').addEventListener('click', () => document.getElementById('settingsDrawer').classList.toggle('open'));
  document.getElementById('btnCloseDrawer').addEventListener('click', () => document.getElementById('settingsDrawer').classList.remove('open'));
  document.getElementById('btnToggleStreamMode').addEventListener('click', () => {
    document.body.classList.toggle('stream-mode');
    document.getElementById('settingsDrawer').classList.remove('open');
  });

  applyAll();
})();
  </script>
__TRACKING_HTML__
</body>
</html>
"""

    replacements = {
        "__EDITION_BADGE__": edition_badge,
        "__BODY_BG__": "#090d16" if is_demo else "transparent",
        "__INIT_BODY_CLASS__": "bg-dark" if is_demo else "bg-obs",
        "__INIT_DRAWER_CLASS__": "open" if is_demo else "",
        "__BOARD_TOP__": "72px" if is_demo else "24px",
        "__CTRL_TOP__": "54px" if is_demo else "14px",
        "__DRAWER_TOP__": "96px" if is_demo else "54px",
        "__DEMO_BAR_HTML__": demo_bar_html,
        "__THEMES_JSON__": themes_json,
        "__TRACKING_HTML__": tracking_html,
    }
    for k, v in replacements.items():
        html = html.replace(k, v)
    return html
