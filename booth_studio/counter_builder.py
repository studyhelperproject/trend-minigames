#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BOOTH商品②: StreamCounter & Board (デスカウンター・勝敗スコア・参加型キュー・ポモドーロ時計 4-in-1統合OBSウィジェット)
- variant: "free" | "pro" | "demo"
"""

from .common import SHARED_SE_JS, cf_demo_tracking_js, get_themes_json


def build_stream_counter_html(variant: str = "pro", booth_shop_url: str = "#booth-shop") -> str:
    is_pro = variant in ("pro", "demo")
    is_demo = variant == "demo"
    themes_json = get_themes_json(is_pro=is_pro)
    edition_badge = "LIVE DEMO (全機能体験)" if is_demo else ("PRO版" if is_pro else "FREEお試し版")
    tracking_html = cf_demo_tracking_js("booth-counter") if is_demo else ""

    demo_bar_html = ""
    if is_demo:
        demo_bar_html = f"""
  <div class="demo-banner">
    <div><strong>📊 StreamCounter & Board PRO ライブ体験デモ</strong> — デス数・対戦勝敗・参加型順番待ち・ポモドーロ時計の4機能を切替えて試せます！</div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <a href="../index.html" class="demo-btn secondary">← 全ツールデモ一覧</a>
      <a href="{booth_shop_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','counter-pro')" class="demo-btn primary">🛒 BOOTHで無料版／PRO版を見る &raquo;</a>
    </div>
  </div>
"""

    pro_upsell_html = ""
    if not is_pro:
        pro_upsell_html = """
      <div class="upsell-box">
        <strong>✨ PRO版にアップグレードすると解放！</strong><br />
        ・対戦勝敗＆連勝スコアボード（勝率自動計算）<br />
        ・参加型配信の順番待ち自動交代キュー（参加回数管理）<br />
        ・ポモドーロ作業タイマー＆全8統一デザインテーマ
      </div>
"""

    extra_modes = (
        """<option value="versus">⚔️ 対戦スコア＆連勝ボード</option>
          <option value="queue">🎮 参加型順番待ちキュー</option>
          <option value="timer">⏱️ ポモドーロ＆カウントダウン時計</option>"""
        if is_pro
        else ""
    )

    html = """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StreamCounter &amp; Board __EDITION_BADGE__ | OBS透過・配信統合カウンター＆順番待ち</title>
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

    #confettiCanvas { position: fixed; inset: 0; pointer-events: none; z-index: 60; }

    .stage-wrap {
      width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
      padding: __STAGE_PAD__;
    }
    .board-card {
      width: min(520px, 94vw);
      background: var(--bg);
      border: 3px solid var(--border);
      border-radius: 24px;
      box-shadow: var(--glow);
      padding: 20px 24px 22px;
      backdrop-filter: blur(10px);
    }
    .board-top {
      display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 12px;
    }
    .board-title { font-size: 1.05rem; font-weight: 900; }
    .live-clock {
      font-family: 'Consolas', monospace; font-size: 0.88rem; font-weight: 900;
      color: var(--accent2); background: var(--card); border: 1px solid var(--border);
      padding: 3px 10px; border-radius: 999px;
    }

    .mode-panel { display: none; }
    .mode-panel.active { display: block; }

    /* Counter Mode */
    .big-num {
      font-size: clamp(3.4rem, 11vw, 5.2rem); font-weight: 900; text-align: center;
      line-height: 1.1; margin: 6px 0; color: var(--text);
      text-shadow: 0 4px 18px rgba(0,0,0,0.45);
    }
    .goal-row { display: flex; justify-content: space-between; font-size: 0.82rem; color: var(--muted); font-weight: 800; margin-bottom: 5px; }
    .progress-track { width: 100%; height: 14px; background: var(--card); border-radius: 999px; overflow: hidden; border: 1.5px solid var(--border); margin-bottom: 14px; }
    .progress-fill { height: 100%; width: 0%; background: linear-gradient(90deg, var(--accent), var(--accent2)); transition: width 0.25s ease; }

    .btn-row { display: flex; gap: 8px; justify-content: center; flex-wrap: wrap; }
    .act-btn {
      padding: 9px 16px; border-radius: 12px; border: 2px solid var(--border);
      background: var(--card); color: var(--text); font-weight: 900; font-size: 0.92rem; cursor: pointer;
    }
    .act-btn.primary { background: linear-gradient(90deg, var(--accent), var(--accent2)); color: #fff; border-color: #fff; }
    .act-btn:hover { filter: brightness(1.1); }

    /* Versus Mode */
    .vs-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 10px 0 14px; }
    .vs-box {
      background: var(--card); border: 2px solid var(--border); border-radius: 14px;
      padding: 12px 8px; text-align: center;
    }
    .vs-lbl { font-size: 0.74rem; font-weight: 900; color: var(--muted); }
    .vs-val { font-size: 2.2rem; font-weight: 900; margin-top: 2px; }
    .vs-meta { text-align: center; font-size: 0.88rem; font-weight: 900; color: var(--accent2); margin-bottom: 12px; }

    /* Queue Mode */
    .queue-section-title { font-size: 0.78rem; font-weight: 900; color: var(--accent2); margin: 8px 0 6px; }
    .queue-list { display: flex; flex-direction: column; gap: 6px; margin-bottom: 10px; max-height: 210px; overflow-y: auto; }
    .queue-item {
      display: flex; justify-content: space-between; align-items: center;
      background: var(--card); border: 1.5px solid var(--border); border-radius: 10px;
      padding: 8px 12px; font-size: 0.88rem; font-weight: 800;
    }
    .queue-item.playing { border-color: var(--accent); box-shadow: 0 0 12px rgba(255,42,133,0.3); }
    .queue-badge { font-size: 0.72rem; background: var(--accent); color: #fff; padding: 2px 8px; border-radius: 999px; }

    /* Timer Mode */
    .timer-phase { text-align: center; font-size: 0.92rem; font-weight: 900; color: var(--accent2); letter-spacing: 0.08em; }
    .timer-display { font-family: 'Consolas', monospace; font-size: clamp(3.2rem, 10vw, 4.8rem); font-weight: 900; text-align: center; margin: 6px 0 14px; }

    /* Controls & Drawer */
    .ui-toggle-bar { position: fixed; top: __CTRL_TOP__; right: 14px; z-index: 80; display: flex; gap: 6px; transition: opacity 0.25s; }
    body.stream-mode .ui-toggle-bar { opacity: 0.08; }
    body.stream-mode .ui-toggle-bar:hover { opacity: 1; }
    body.stream-mode .btn-row { opacity: 0.15; transition: opacity 0.2s; }
    body.stream-mode .btn-row:hover { opacity: 1; }

    .ctrl-pill {
      background: rgba(15, 23, 42, 0.92); color: #f8fafc;
      border: 1.5px solid #38bdf8; border-radius: 10px;
      padding: 7px 12px; font-size: 0.78rem; font-weight: 800; cursor: pointer;
    }
    .drawer {
      position: fixed; top: __DRAWER_TOP__; right: 14px; bottom: 14px; width: min(360px, 92vw);
      background: rgba(10, 15, 28, 0.97); color: #f8fafc; border: 2px solid #38bdf8;
      border-radius: 16px; padding: 16px; overflow-y: auto; z-index: 85;
      display: none; flex-direction: column; gap: 11px;
    }
    .drawer.open { display: flex; }
    .drawer h3 { font-size: 0.94rem; color: #fde047; display: flex; justify-content: space-between; align-items: center; }
    .field label { display: block; font-size: 0.75rem; color: #94a3b8; font-weight: 800; margin-bottom: 4px; }
    .field input, .field select {
      width: 100%; background: #090d16; color: #f8fafc;
      border: 1px solid rgba(56,189,248,0.45); border-radius: 8px; padding: 8px 10px; font-size: 0.82rem;
    }
    .row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .btn-sm { padding: 7px 10px; border-radius: 8px; border: 1px solid #475569; background: #1e293b; color: #f8fafc; font-size: 0.75rem; font-weight: 800; cursor: pointer; }
    .btn-sm.accent { background: #e11d48; border-color: #fde047; color: #fff; }
    .upsell-box { background: rgba(250, 204, 21, 0.12); border: 1px solid #fde047; border-radius: 10px; padding: 10px; font-size: 0.74rem; color: #fef08a; line-height: 1.5; }
  </style>
</head>
<body class="__INIT_BODY_CLASS__">
__DEMO_BAR_HTML__
  <canvas id="confettiCanvas"></canvas>

  <div class="ui-toggle-bar">
    <button class="ctrl-pill" id="btnToggleStreamMode">🎥 配信モード</button>
    <button class="ctrl-pill" id="btnToggleDrawer">⚙ 設定パネル</button>
  </div>

  <div class="stage-wrap">
    <div class="board-card">
      <div class="board-top">
        <div class="board-title" id="boardTitle">💀 デスカウンター</div>
        <div class="live-clock" id="liveClock">00:00:00</div>
      </div>

      <!-- Mode 1: Counter -->
      <div class="mode-panel active" id="panel-counter">
        <div class="big-num" id="cntVal">0</div>
        <div class="goal-row">
          <span id="cntUnit">目標まで</span>
          <span id="cntGoalText">0 / 100</span>
        </div>
        <div class="progress-track"><div class="progress-fill" id="cntProgress"></div></div>
        <div class="btn-row">
          <button class="act-btn" id="btnCntMinus">−1</button>
          <button class="act-btn primary" id="btnCntPlus">＋1 (↑)</button>
          <button class="act-btn" id="btnCntPlus10">＋10</button>
          <button class="act-btn" id="btnCntReset">リセット</button>
        </div>
      </div>

      <!-- Mode 2: Versus -->
      <div class="mode-panel" id="panel-versus">
        <div class="vs-grid">
          <div class="vs-box"><div class="vs-lbl">WIN</div><div class="vs-val" id="vsWin" style="color:#4ade80;">0</div></div>
          <div class="vs-box"><div class="vs-lbl">LOSE</div><div class="vs-val" id="vsLose" style="color:#f43f5e;">0</div></div>
          <div class="vs-box"><div class="vs-lbl">STREAK</div><div class="vs-val" id="vsStreak" style="color:#fde047;">0</div></div>
        </div>
        <div class="vs-meta" id="vsMeta">勝率 0.0% ／ 最高連勝 0</div>
        <div class="btn-row">
          <button class="act-btn primary" id="btnVsWin">🏆 WIN +1</button>
          <button class="act-btn" id="btnVsLose">💥 LOSE +1</button>
          <button class="act-btn" id="btnVsReset">リセット</button>
        </div>
      </div>

      <!-- Mode 3: Participation Queue -->
      <div class="mode-panel" id="panel-queue">
        <div class="queue-section-title">🎮 プレイ中（定員 <span id="qSlotsLabel">2</span> 名）</div>
        <div class="queue-list" id="qPlayingList"></div>
        <div class="queue-section-title">🕒 順番待ち（<span id="qWaitCount">0</span> 名）</div>
        <div class="queue-list" id="qWaitingList"></div>
        <div class="btn-row">
          <button class="act-btn primary" id="btnQRotate">🔄 次の人に交代</button>
          <button class="act-btn" id="btnQClear">全クリア</button>
        </div>
      </div>

      <!-- Mode 4: Pomodoro & Countdown Timer -->
      <div class="mode-panel" id="panel-timer">
        <div class="timer-phase" id="tmPhase">🔥 FOCUS / 作業タイム</div>
        <div class="timer-display" id="tmDisplay">25:00</div>
        <div class="btn-row">
          <button class="act-btn primary" id="btnTmStart">▶ スタート / 一時停止</button>
          <button class="act-btn" id="btnTmSwitch">☕ 休憩・作業切替</button>
          <button class="act-btn" id="btnTmReset">リセット</button>
        </div>
      </div>
    </div>
  </div>

  <aside class="drawer __INIT_DRAWER_CLASS__" id="settingsDrawer">
    <h3>⚙ StreamCounter 設定 (__EDITION_BADGE__) <button class="btn-sm" id="btnCloseDrawer">✕</button></h3>

    <div class="row-2">
      <div class="field">
        <label>表示モード</label>
        <select id="selMode">
          <option value="counter">💀 デス／目標カウンター</option>
          __EXTRA_MODES__
        </select>
      </div>
      <div class="field">
        <label>世界観テーマ</label>
        <select id="selTheme"></select>
      </div>
    </div>

    <div class="row-2">
      <div class="field">
        <label>見出しタイトル</label>
        <input type="text" id="inpTitle" value="💀 デスカウンター" />
      </div>
      <div class="field">
        <label>背景プレビュー</label>
        <select id="selBg">
          <option value="bg-obs">透過（OBS本番用）</option>
          <option value="bg-dark">ダーク配信画面風</option>
          <option value="bg-green">クロマキー緑</option>
        </select>
      </div>
    </div>

    <div class="row-2">
      <div class="field">
        <label>カウンター目標値</label>
        <input type="number" id="inpGoal" min="1" max="99999" value="100" />
      </div>
      <div class="field">
        <label>参加型プレイ定員</label>
        <input type="number" id="inpQSlots" min="1" max="8" value="2" />
      </div>
    </div>

    <div class="row-2">
      <div class="field">
        <label>作業タイマー(分)</label>
        <input type="number" id="inpWorkMin" min="1" max="180" value="25" />
      </div>
      <div class="field">
        <label>休憩タイマー(分)</label>
        <input type="number" id="inpBreakMin" min="1" max="60" value="5" />
      </div>
    </div>

    <div class="field">
      <label>参加型キューへリスナー追加（Enterで追加）</label>
      <div style="display:flex;gap:6px;">
        <input type="text" id="inpAddPlayer" placeholder="例: 視聴者Aさん" />
        <button class="btn-sm accent" id="btnAddPlayer" style="white-space:nowrap;">＋追加</button>
      </div>
    </div>

    __PRO_UPSELL_HTML__
  </aside>

  <script>
__SHARED_SE_JS__

(function() {
  const IS_PRO = __IS_PRO_BOOL__;
  const THEMES = __THEMES_JSON__;
  const STORAGE_KEY = 'streamcounter_state_v1_' + (IS_PRO ? 'pro' : 'free');
  const sfx = new StreamSoundFX();

  const state = {
    mode: 'counter',
    theme: 'neon_cyber',
    bg: '__INIT_BODY_CLASS__',
    title: '💀 デスカウンター',
    count: 0,
    goal: 100,
    wins: 0,
    losses: 0,
    streak: 0,
    bestStreak: 0,
    qSlots: 2,
    players: [
      { name: 'リスナーA', plays: 1, active: true },
      { name: 'リスナーB', plays: 1, active: true },
      { name: 'リスナーC', plays: 0, active: false },
      { name: 'リスナーD', plays: 0, active: false }
    ],
    workMin: 25,
    breakMin: 5,
    tmSec: 25 * 60,
    tmIsBreak: false,
    tmRunning: false
  };

  let tmInterval = null;

  function loadState() {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
      if (saved) Object.assign(state, saved, { tmRunning: false });
      if (!THEMES[state.theme]) state.theme = 'neon_cyber';
      if (!IS_PRO) state.mode = 'counter';
    } catch (e) {}
  }

  function saveState() {
    try {
      const copy = Object.assign({}, state, { tmRunning: false });
      localStorage.setItem(STORAGE_KEY, JSON.stringify(copy));
    } catch (e) {}
  }

  function applyThemeAndMode() {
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
    document.getElementById('boardTitle').textContent = state.title;

    ['counter', 'versus', 'queue', 'timer'].forEach(m => {
      document.getElementById('panel-' + m).classList.toggle('active', state.mode === m);
    });
    renderAll();
  }

  function renderAll() {
    // Counter
    document.getElementById('cntVal').textContent = state.count.toLocaleString();
    const pct = Math.min(100, Math.round((state.count / Math.max(1, state.goal)) * 100));
    document.getElementById('cntGoalText').textContent = `${state.count} / ${state.goal} (${pct}%)`;
    document.getElementById('cntProgress').style.width = pct + '%';

    // Versus
    document.getElementById('vsWin').textContent = state.wins;
    document.getElementById('vsLose').textContent = state.losses;
    document.getElementById('vsStreak').textContent = state.streak;
    const total = state.wins + state.losses;
    const wr = total ? ((state.wins / total) * 100).toFixed(1) : '0.0';
    document.getElementById('vsMeta').textContent = `勝率 ${wr}% ／ 最高連勝 ${state.bestStreak}`;

    // Queue
    document.getElementById('qSlotsLabel').textContent = state.qSlots;
    const playing = state.players.filter(p => p.active);
    const waiting = state.players.filter(p => !p.active);
    document.getElementById('qWaitCount').textContent = waiting.length;
    document.getElementById('qPlayingList').innerHTML = playing.length
      ? playing.map(p => `<div class="queue-item playing"><span>🎮 ${p.name.replace(/</g,'&lt;')}</span><span class="queue-badge">参加 ${p.plays}回</span></div>`).join('')
      : '<div style="font-size:0.8rem;color:var(--muted);">プレイ中の参加者はいません</div>';
    document.getElementById('qWaitingList').innerHTML = waiting.length
      ? waiting.map((p, i) => `<div class="queue-item"><span>#${i+1} ${p.name.replace(/</g,'&lt;')}</span><span style="font-size:0.74rem;color:var(--muted);">累計 ${p.plays}回</span></div>`).join('')
      : '<div style="font-size:0.8rem;color:var(--muted);">待機列は空です</div>';

    // Timer
    document.getElementById('tmPhase').textContent = state.tmIsBreak ? '☕ BREAK / 休憩タイム' : '🔥 FOCUS / 作業タイム';
    const mm = String(Math.floor(state.tmSec / 60)).padStart(2, '0');
    const ss = String(state.tmSec % 60).padStart(2, '0');
    document.getElementById('tmDisplay').textContent = `${mm}:${ss}`;
  }

  function updateClock() {
    document.getElementById('liveClock').textContent = new Date().toLocaleTimeString('ja-JP', { hour12: false });
  }

  function trackInteract() {
    if (window.boothTrack) window.boothTrack('play', 'booth-counter-' + state.mode);
  }

  function init() {
    loadState();
    const selTheme = document.getElementById('selTheme');
    selTheme.innerHTML = Object.entries(THEMES).map(([k, v]) => `<option value="${k}">${v.name}</option>`).join('');
    selTheme.value = state.theme;
    document.getElementById('selMode').value = state.mode;
    document.getElementById('selBg').value = state.bg;
    document.getElementById('inpTitle').value = state.title;
    document.getElementById('inpGoal').value = state.goal;
    document.getElementById('inpQSlots').value = state.qSlots;
    document.getElementById('inpWorkMin').value = state.workMin;
    document.getElementById('inpBreakMin').value = state.breakMin;

    const defaultTitles = {
      counter: '💀 デスカウンター',
      versus: '⚔️ 対戦スコア＆連勝ボード',
      queue: '🎮 参加型順番待ちボード',
      timer: '⏱️ 作業ポモドーロ＆時計'
    };

    document.getElementById('selMode').addEventListener('change', (e) => {
      state.mode = e.target.value;
      state.title = defaultTitles[state.mode] || state.title;
      document.getElementById('inpTitle').value = state.title;
      saveState(); applyThemeAndMode(); trackInteract();
    });
    selTheme.addEventListener('change', () => { state.theme = selTheme.value; saveState(); applyThemeAndMode(); });
    document.getElementById('selBg').addEventListener('change', () => { state.bg = document.getElementById('selBg').value; saveState(); applyThemeAndMode(); });
    document.getElementById('inpTitle').addEventListener('input', (e) => { state.title = e.target.value; saveState(); applyThemeAndMode(); });
    document.getElementById('inpGoal').addEventListener('change', (e) => { state.goal = Math.max(1, Number(e.target.value) || 100); saveState(); renderAll(); });
    document.getElementById('inpQSlots').addEventListener('change', (e) => { state.qSlots = Math.max(1, Math.min(8, Number(e.target.value) || 2)); saveState(); renderAll(); });
    document.getElementById('inpWorkMin').addEventListener('change', (e) => { state.workMin = Math.max(1, Number(e.target.value) || 25); if (!state.tmIsBreak && !state.tmRunning) state.tmSec = state.workMin * 60; saveState(); renderAll(); });
    document.getElementById('inpBreakMin').addEventListener('change', (e) => { state.breakMin = Math.max(1, Number(e.target.value) || 5); if (state.tmIsBreak && !state.tmRunning) state.tmSec = state.breakMin * 60; saveState(); renderAll(); });

    // Counter events
    const bumpCount = (d) => {
      const prev = state.count;
      state.count = Math.max(0, state.count + d);
      sfx.click();
      if (prev < state.goal && state.count >= state.goal) {
        sfx.fanfare();
        launchConfetti(document.getElementById('confettiCanvas'));
      }
      saveState(); renderAll(); trackInteract();
    };
    document.getElementById('btnCntPlus').addEventListener('click', () => bumpCount(1));
    document.getElementById('btnCntPlus10').addEventListener('click', () => bumpCount(10));
    document.getElementById('btnCntMinus').addEventListener('click', () => bumpCount(-1));
    document.getElementById('btnCntReset').addEventListener('click', () => { state.count = 0; sfx.click(); saveState(); renderAll(); });

    // Versus events
    document.getElementById('btnVsWin').addEventListener('click', () => {
      state.wins++; state.streak++;
      if (state.streak > state.bestStreak) state.bestStreak = state.streak;
      sfx.fanfare();
      if (state.streak % 3 === 0) launchConfetti(document.getElementById('confettiCanvas'));
      saveState(); renderAll(); trackInteract();
    });
    document.getElementById('btnVsLose').addEventListener('click', () => {
      state.losses++; state.streak = 0; sfx.click(); saveState(); renderAll(); trackInteract();
    });
    document.getElementById('btnVsReset').addEventListener('click', () => {
      state.wins = 0; state.losses = 0; state.streak = 0; state.bestStreak = 0;
      sfx.click(); saveState(); renderAll();
    });

    // Queue events
    const addPlayer = () => {
      const inp = document.getElementById('inpAddPlayer');
      const name = inp.value.trim();
      if (!name) return;
      const activeCnt = state.players.filter(p => p.active).length;
      state.players.push({ name, plays: activeCnt < state.qSlots ? 1 : 0, active: activeCnt < state.qSlots });
      inp.value = '';
      sfx.click(); saveState(); renderAll(); trackInteract();
    };
    document.getElementById('btnAddPlayer').addEventListener('click', addPlayer);
    document.getElementById('inpAddPlayer').addEventListener('keydown', (e) => { if (e.key === 'Enter') addPlayer(); });
    document.getElementById('btnQRotate').addEventListener('click', () => {
      const playing = state.players.filter(p => p.active);
      const waiting = state.players.filter(p => !p.active);
      if (!waiting.length) return;
      playing.forEach(p => { p.active = false; });
      const nextGroup = waiting.splice(0, state.qSlots);
      nextGroup.forEach(p => { p.active = true; p.plays++; });
      state.players = [...nextGroup, ...waiting, ...playing];
      sfx.chime(); saveState(); renderAll(); trackInteract();
    });
    document.getElementById('btnQClear').addEventListener('click', () => {
      state.players = []; sfx.click(); saveState(); renderAll();
    });

    // Timer events
    document.getElementById('btnTmStart').addEventListener('click', () => {
      state.tmRunning = !state.tmRunning;
      trackInteract();
      if (state.tmRunning) {
        sfx.click();
        tmInterval = setInterval(() => {
          if (state.tmSec > 0) {
            state.tmSec--;
            renderAll();
          } else {
            sfx.chime();
            launchConfetti(document.getElementById('confettiCanvas'));
            state.tmIsBreak = !state.tmIsBreak;
            state.tmSec = (state.tmIsBreak ? state.breakMin : state.workMin) * 60;
            renderAll();
          }
        }, 1000);
      } else {
        clearInterval(tmInterval);
      }
    });
    document.getElementById('btnTmSwitch').addEventListener('click', () => {
      state.tmIsBreak = !state.tmIsBreak;
      state.tmSec = (state.tmIsBreak ? state.breakMin : state.workMin) * 60;
      sfx.click(); saveState(); renderAll();
    });
    document.getElementById('btnTmReset').addEventListener('click', () => {
      clearInterval(tmInterval); state.tmRunning = false;
      state.tmSec = (state.tmIsBreak ? state.breakMin : state.workMin) * 60;
      sfx.click(); renderAll();
    });

    document.getElementById('btnToggleDrawer').addEventListener('click', () => document.getElementById('settingsDrawer').classList.toggle('open'));
    document.getElementById('btnCloseDrawer').addEventListener('click', () => document.getElementById('settingsDrawer').classList.remove('open'));
    document.getElementById('btnToggleStreamMode').addEventListener('click', () => {
      document.body.classList.toggle('stream-mode');
      document.getElementById('settingsDrawer').classList.remove('open');
    });

    window.addEventListener('keydown', (e) => {
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
      if (state.mode === 'counter' && e.key === 'ArrowUp') { e.preventDefault(); bumpCount(1); }
      if (state.mode === 'counter' && e.key === 'ArrowDown') { e.preventDefault(); bumpCount(-1); }
      if (e.key === 'h' || e.key === 'H') document.body.classList.toggle('stream-mode');
    });

    updateClock();
    setInterval(updateClock, 1000);
    applyThemeAndMode();
  }

  init();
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
        "__STAGE_PAD__": "60px 16px 20px" if is_demo else "16px",
        "__CTRL_TOP__": "54px" if is_demo else "14px",
        "__DRAWER_TOP__": "96px" if is_demo else "54px",
        "__DEMO_BAR_HTML__": demo_bar_html,
        "__EXTRA_MODES__": extra_modes,
        "__PRO_UPSELL_HTML__": pro_upsell_html,
        "__SHARED_SE_JS__": SHARED_SE_JS,
        "__IS_PRO_BOOL__": "true" if is_pro else "false",
        "__THEMES_JSON__": themes_json,
        "__TRACKING_HTML__": tracking_html,
    }
    for k, v in replacements.items():
        html = html.replace(k, v)
    return html
