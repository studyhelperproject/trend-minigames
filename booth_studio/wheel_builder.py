#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BOOTH商品①: StreamWheel (配信用カスタム抽選ルーレット＆スロット・ガチャ演出ウィジェット)
- variant: "free" | "pro" | "demo"
"""

import json
from .common import SHARED_SE_JS, cf_demo_tracking_js, get_rich_skins_json, get_themes_json


def build_stream_wheel_html(variant: str = "pro", booth_shop_url: str = "#booth-shop") -> str:
    is_pro = variant in ("pro", "demo")
    is_demo = variant == "demo"
    themes_json = get_themes_json(is_pro=is_pro)
    rich_skins_json = get_rich_skins_json(is_pro=is_pro)
    edition_badge = "LIVE DEMO (全機能体験)" if is_demo else ("PRO版" if is_pro else "FREEお試し版")
    max_items = 999 if is_pro else 6
    tracking_html = cf_demo_tracking_js("booth-wheel") if is_demo else ""

    demo_bar_html = ""
    if is_demo:
        demo_bar_html = f"""
  <div class="demo-banner">
    <div><strong>🎡 StreamWheel PRO ライブ体験デモ</strong> — 実際のOBS透過ウィジェットの全8テーマ＆3演出（ルーレット・スロット・ガチャ）を今すぐ試せます！</div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <a href="../index.html" class="demo-btn secondary">← 全ツールデモ一覧</a>
      <a href="{booth_shop_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','wheel-pro')" class="demo-btn primary">🛒 BOOTHで無料版／PRO版を見る &raquo;</a>
    </div>
  </div>
"""

    pro_upsell_html = ""
    if not is_pro:
        pro_upsell_html = """
      <div class="upsell-box">
        <strong>✨ PRO版にアップグレードすると解放！</strong><br />
        ・全8テーマ（レトロ/和風/カフェ/ラグジュアリー等）<br />
        ・スロット＆ガチャ演出モード / 項目数無制限<br />
        ・確率重み付け / 重複なし自動除外 / 企画プリセット保存
      </div>
"""

    presets = {
        "罰ゲーム企画": "スクワット10回,1\n語尾に「にゃん」3分,2\nモノマネ披露,2\n即興ソング1フレーズ,2\n激甘セリフ読み,2\n奇跡のセーフ！,1",
        "雑談トークお題": "最近買ってよかった物,1\n一番恥ずかしかった失敗,1\n推しへの愛を語る,1\nもし1億円当たったら,1\n好きな食べ物ベスト3,1\n初見さん歓迎トーク,1",
        "ゲーム縛り企画": "回復アイテム禁止,1\n初期装備チャレンジ,1\nノーダメージ挑戦,1\nカメラ反転縛り,1\n英語禁止プレイ,1\n視聴者リクエスト武器,1",
        "歌枠ジャンル抽選": "アニソン定番,2\nボカロ神曲,2\nJ-POPバラード,1\n懐メロ平成ヒット,1\nアップテンポ盛り上げ,2\nリクエスト即興枠,1",
    }

    html = """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StreamWheel __EDITION_BADGE__ | OBS透過・配信用カスタム抽選ルーレット</title>
  __OG_META__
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
      width: 100%;
      height: 100%;
      background: __BODY_BG__;
      color: var(--text);
      font-family: var(--font);
      overflow: hidden;
    }
    body.bg-obs { background: transparent !important; }
    body.bg-dark { background: radial-gradient(circle at 25% 20%, #1e293b 0%, #090d16 70%) !important; }
    body.bg-green { background: #00b140 !important; }
    body.bg-grid {
      background-color: #0f172a !important;
      background-image: linear-gradient(rgba(255,255,255,0.06) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.06) 1px, transparent 1px) !important;
      background-size: 28px 28px !important;
    }

    .demo-banner {
      position: fixed; top: 0; left: 0; right: 0; z-index: 90;
      background: rgba(9, 13, 22, 0.94);
      border-bottom: 2px solid #fde047;
      padding: 8px 16px;
      display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;
      font-size: 0.82rem; color: #f8fafc;
    }
    .demo-btn {
      text-decoration: none; font-weight: 900; padding: 6px 12px; border-radius: 8px; font-size: 0.78rem; display: inline-block;
    }
    .demo-btn.primary { background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; }
    .demo-btn.secondary { background: #1e293b; color: #38bdf8; border: 1px solid #38bdf8; }

    #confettiCanvas {
      position: fixed; inset: 0; pointer-events: none; z-index: 60;
    }

    .stage-wrap {
      width: 100%; height: 100%;
      display: flex; align-items: center; justify-content: center;
      padding: __STAGE_PAD__;
      transition: padding-right 0.2s ease;
    }
    @media (min-width: 980px) {
      body.drawer-open .stage-wrap { padding-right: 395px; }
    }

    .widget-box {
      position: relative;
      background: var(--bg);
      border: 3px solid var(--border);
      border-radius: 26px;
      box-shadow: var(--glow);
      padding: 20px 24px 22px;
      display: flex; flex-direction: column; align-items: center;
      width: min(560px, 94vw);
      backdrop-filter: blur(10px);
      transition: all 0.25s ease;
    }

    .widget-header {
      width: 100%; display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; gap: 8px;
    }
    .title-pill {
      font-size: 1.08rem; font-weight: 900; letter-spacing: 0.03em;
      color: var(--text);
      display: flex; align-items: center; gap: 8px;
    }
    .mode-badge {
      font-size: 0.68rem; font-weight: 900; padding: 3px 9px; border-radius: 999px;
      background: var(--accent); color: #fff;
    }

    .wheel-stage {
      position: relative;
      width: min(390px, 76vw);
      height: min(390px, 76vw);
      display: flex; align-items: center; justify-content: center;
      margin: 4px 0 12px;
    }
    #wheelCanvas { width: 100%; height: 100%; display: block; }
    .pointer-arrow {
      position: absolute; top: -10px; left: 50%; transform: translateX(-50%);
      width: 0; height: 0;
      border-left: 16px solid transparent;
      border-right: 16px solid transparent;
      border-top: 30px solid var(--accent);
      filter: drop-shadow(0 3px 6px rgba(0,0,0,0.65));
      z-index: 5;
      transition: transform 0.06s ease;
    }
    .pointer-arrow.kick { transform: translateX(-50%) rotate(-14deg); }
    .rich-outer-rim {
      position: absolute; inset: 0; width: 100%; height: 100%;
      object-fit: contain; pointer-events: none; z-index: 3; display: none;
    }
    .rich-center-cap {
      position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);
      width: 22%; height: auto; pointer-events: none; z-index: 4; display: none;
      filter: drop-shadow(0 4px 10px rgba(0,0,0,0.65));
    }
    .rich-pointer {
      position: absolute; top: -4%; left: 50%; transform: translateX(-50%);
      height: 22%; width: auto; pointer-events: none; z-index: 6; display: none;
      filter: drop-shadow(0 4px 8px rgba(0,0,0,0.75));
      transition: transform 0.06s ease;
    }
    .rich-pointer.kick { transform: translateX(-50%) rotate(-12deg); }
    .rich-spin-btn {
      background: transparent; border: none; padding: 0; cursor: pointer;
      display: none; align-items: center; justify-content: center;
      transition: transform 0.14s ease, filter 0.14s ease;
    }
    .rich-spin-btn img { height: 92px; width: auto; display: block; filter: drop-shadow(0 8px 18px rgba(0,0,0,0.55)); }
    .rich-spin-btn:hover { transform: scale(1.06); }
    .rich-spin-btn:active { transform: scale(0.96); }
    .rich-spin-btn:disabled { opacity: 0.55; cursor: not-allowed; transform: none; }
    .rich-corner {
      position: absolute; width: 52px; height: 52px; pointer-events: none; z-index: 2; display: none; opacity: 0.92;
    }
    .rich-corner.c-tl { top: 8px; left: 8px; }
    .rich-corner.c-tr { top: 8px; right: 8px; transform: scaleX(-1); }
    .rich-corner.c-bl { bottom: 8px; left: 8px; transform: scaleY(-1); }
    .rich-corner.c-br { bottom: 8px; right: 8px; transform: scale(-1, -1); }
    .rich-banner-img { width: min(260px, 72%); height: auto; margin-bottom: 10px; display: none; filter: drop-shadow(0 6px 16px rgba(0,0,0,0.7)); }
    .skin-pills { display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin-top: 10px; }
    .skin-pill {
      background: var(--card); color: var(--text); border: 1.5px solid var(--border);
      border-radius: 999px; padding: 4px 11px; font-size: 0.72rem; font-weight: 900; cursor: pointer;
      transition: transform 0.12s, background 0.15s;
    }
    .skin-pill.active { background: var(--accent); color: #fff; border-color: #fde047; }

    /* Slot Mode */
    .slot-stage {
      width: 100%; min-height: 220px; display: none;
      flex-direction: column; align-items: center; justify-content: center; gap: 14px;
      margin: 10px 0 14px;
    }
    .slot-window {
      width: 100%; height: 112px;
      background: var(--card);
      border: 3px solid var(--border);
      border-radius: 18px;
      display: flex; align-items: center; justify-content: center;
      overflow: hidden; position: relative;
      box-shadow: inset 0 0 24px rgba(0,0,0,0.45);
    }
    .slot-text {
      font-size: clamp(1.35rem, 3.6vw, 2rem);
      font-weight: 900; text-align: center; padding: 0 18px; color: var(--text);
    }
    .slot-sub { font-size: 0.82rem; color: var(--muted); font-weight: 800; }

    /* Gacha Mode */
    .gacha-stage {
      width: 100%; min-height: 250px; display: none;
      flex-direction: column; align-items: center; justify-content: center; gap: 14px;
      margin: 8px 0 12px;
    }
    .gacha-orb {
      width: 150px; height: 150px; border-radius: 50%;
      border: 5px solid var(--border);
      background: linear-gradient(180deg, var(--accent) 0% 48%, #111827 48% 54%, #ffffff 54% 100%);
      display: flex; align-items: center; justify-content: center;
      box-shadow: var(--glow);
      position: relative;
    }
    .gacha-orb::after {
      content: ''; width: 34px; height: 34px; border-radius: 50%;
      background: #fde047; border: 4px solid #111827;
    }
    .gacha-orb.shaking { animation: orbShake 0.18s infinite; }
    @keyframes orbShake {
      0% { transform: translate(0,0) rotate(0deg); }
      25% { transform: translate(-8px,-4px) rotate(-10deg); }
      50% { transform: translate(8px,2px) rotate(10deg); }
      75% { transform: translate(-6px,4px) rotate(-6deg); }
      100% { transform: translate(0,0) rotate(0deg); }
    }
    .gacha-caption { font-size: 1rem; font-weight: 900; color: var(--accent2); }

    .spin-btn {
      width: min(320px, 86%);
      padding: 13px 22px;
      border-radius: 999px;
      border: 2px solid #fff;
      background: linear-gradient(90deg, var(--accent), var(--accent2));
      color: #fff;
      font-size: 1.08rem; font-weight: 900; letter-spacing: 0.05em;
      cursor: pointer;
      box-shadow: 0 6px 20px rgba(0,0,0,0.35);
      transition: transform 0.12s, opacity 0.2s;
    }
    .spin-btn:hover { transform: scale(1.03); }
    .spin-btn:disabled { opacity: 0.55; cursor: not-allowed; transform: none; }

    /* Winner Banner */
    .winner-overlay {
      position: absolute; inset: 0; border-radius: 22px;
      background: rgba(6, 10, 22, 0.88);
      display: none; flex-direction: column; align-items: center; justify-content: center;
      padding: 24px; text-align: center; z-index: 20;
      animation: popIn 0.28s cubic-bezier(0.2, 1.3, 0.4, 1);
    }
    .winner-overlay.show { display: flex; }
    @keyframes popIn {
      from { opacity: 0; transform: scale(0.84); }
      to { opacity: 1; transform: scale(1); }
    }
    .winner-label {
      font-size: 0.9rem; font-weight: 900; color: #fde047;
      letter-spacing: 0.12em; margin-bottom: 8px;
    }
    .winner-value {
      font-size: clamp(1.7rem, 5vw, 2.5rem); font-weight: 900; color: #fff;
      text-shadow: 0 4px 20px rgba(255, 42, 133, 0.7);
      margin-bottom: 18px; line-height: 1.3; word-break: break-word;
    }
    .winner-close {
      padding: 9px 24px; border-radius: 999px; border: 2px solid #fde047;
      background: rgba(255,255,255,0.12); color: #fff; font-weight: 900; cursor: pointer;
    }

    /* Floating Controls (Auto-hideable in Stream Mode) */
    .ui-toggle-bar {
      position: fixed; top: __CTRL_TOP__; right: 14px; z-index: 80;
      display: flex; gap: 6px;
      transition: opacity 0.25s;
    }
    body.stream-mode .ui-toggle-bar { opacity: 0.08; }
    body.stream-mode .ui-toggle-bar:hover { opacity: 1; }
    body.stream-mode .spin-btn { opacity: 0.85; }

    .ctrl-pill {
      background: rgba(15, 23, 42, 0.92); color: #f8fafc;
      border: 1.5px solid #38bdf8; border-radius: 10px;
      padding: 7px 12px; font-size: 0.78rem; font-weight: 800; cursor: pointer;
    }

    .drawer {
      position: fixed; top: __DRAWER_TOP__; right: 14px; bottom: 14px; width: min(370px, 92vw);
      background: rgba(10, 15, 28, 0.97); color: #f8fafc;
      border: 2px solid #38bdf8; border-radius: 16px;
      padding: 16px; overflow-y: auto; z-index: 85;
      display: none; flex-direction: column; gap: 12px;
      box-shadow: 0 16px 40px rgba(0,0,0,0.7);
    }
    .drawer.open { display: flex; }
    .drawer h3 { font-size: 0.95rem; color: #fde047; display: flex; justify-content: space-between; align-items: center; }
    .field label { display: block; font-size: 0.75rem; color: #94a3b8; font-weight: 800; margin-bottom: 4px; }
    .field input[type="text"], .field select, .field textarea {
      width: 100%; background: #090d16; color: #f8fafc;
      border: 1px solid rgba(56,189,248,0.45); border-radius: 8px;
      padding: 8px 10px; font-size: 0.82rem; font-family: inherit;
    }
    .field textarea { min-height: 120px; resize: vertical; line-height: 1.5; }
    .row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    .btn-sm {
      padding: 7px 10px; border-radius: 8px; border: 1px solid #475569;
      background: #1e293b; color: #f8fafc; font-size: 0.75rem; font-weight: 800; cursor: pointer;
    }
    .btn-sm.accent { background: #e11d48; border-color: #fde047; color: #fff; }
    .check-row { display: flex; align-items: center; gap: 8px; font-size: 0.8rem; font-weight: 700; cursor: pointer; }
    .upsell-box {
      background: rgba(250, 204, 21, 0.12); border: 1px solid #fde047;
      border-radius: 10px; padding: 10px; font-size: 0.74rem; color: #fef08a; line-height: 1.5;
    }
    .history-list { font-size: 0.75rem; color: #cbd5e1; max-height: 84px; overflow-y: auto; background: #090d16; padding: 6px 8px; border-radius: 8px; }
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
    <div class="widget-box" id="widgetBox">
      <img class="rich-corner c-tl" id="rcTL" alt="" />
      <img class="rich-corner c-tr" id="rcTR" alt="" />
      <img class="rich-corner c-bl" id="rcBL" alt="" />
      <img class="rich-corner c-br" id="rcBR" alt="" />
      <div class="widget-header">
        <div class="title-pill"><span id="displayTitle">🎯 企画ルーレット</span></div>
        <span class="mode-badge" id="modeBadge">WHEEL</span>
      </div>

      <div class="wheel-stage" id="wheelStage">
        <div class="pointer-arrow" id="pointerArrow"></div>
        <img class="rich-pointer" id="richPointer" alt="" />
        <canvas id="wheelCanvas" width="520" height="520"></canvas>
        <img class="rich-outer-rim" id="richOuterRim" alt="" />
        <img class="rich-center-cap" id="richCenterCap" alt="" />
      </div>

      <div class="slot-stage" id="slotStage">
        <div class="slot-window"><div class="slot-text" id="slotText">READY</div></div>
        <div class="slot-sub" id="slotSub">ボタンを押して抽選スタート！</div>
      </div>

      <div class="gacha-stage" id="gachaStage">
        <div class="gacha-orb" id="gachaOrb"></div>
        <div class="gacha-caption" id="gachaCaption">カプセルをタップ / START で開封！</div>
      </div>

      <button class="spin-btn" id="btnSpin">▶ 抽選スタート！(Space)</button>
      <button class="rich-spin-btn" id="btnRichSpin" title="抽選スタート (Space)"><img id="richSpinImg" alt="SPIN" /></button>
      __DEMO_SKIN_PILLS__

      <div class="winner-overlay" id="winnerOverlay">
        <img class="rich-banner-img" id="richBannerImg" alt="WINNER" />
        <div class="winner-label" id="winnerLabel">🎉 RESULT / 当選結果 🎉</div>
        <div class="winner-value" id="winnerValue">---</div>
        <button class="winner-close" id="btnCloseWinner">OK（閉じる）</button>
      </div>
    </div>
  </div>

  <aside class="drawer __INIT_DRAWER_CLASS__" id="settingsDrawer">
    <h3>⚙ StreamWheel 設定 (__EDITION_BADGE__) <button class="btn-sm" id="btnCloseDrawer">✕</button></h3>

    <div class="field">
      <label>ウィジェット見出しタイトル</label>
      <input type="text" id="inpTitle" value="🎯 企画ルーレット" />
    </div>

    <div class="row-2">
      <div class="field">
        <label>世界観テーマ</label>
        <select id="selTheme"></select>
      </div>
      <div class="field">
        <label>演出モード</label>
        <select id="selMode">
          <option value="wheel">🎡 ホイールルーレット</option>
          __EXTRA_MODES__
        </select>
      </div>
    </div>

    <div class="row-2">
      <div class="field">
        <label>背景プレビュー（OBS時は透過）</label>
        <select id="selBg">
          <option value="bg-obs">透過（OBS本番用）</option>
          <option value="bg-dark">ダーク配信画面風</option>
          <option value="bg-grid">グリッド確認用</option>
          <option value="bg-green">クロマキー緑</option>
        </select>
      </div>
      <div class="field">
        <label>効果音量 (<span id="volLabel">45%</span>)</label>
        <input type="range" id="inpVol" min="0" max="100" value="45" style="width:100%;margin-top:8px;" />
      </div>
    </div>

    __PRESET_ROW__

    <div class="field">
      <label>抽選項目（1行1項目__WEIGHT_HINT__ / 最大__MAX_ITEMS__件）</label>
      <textarea id="txtItems"></textarea>
    </div>

    __PRO_OPTIONS__

    <div class="row-2">
      <button class="btn-sm accent" id="btnApply">✅ 反映して保存</button>
      <button class="btn-sm" id="btnRestoreRemoved">🔄 除外項目を復帰</button>
    </div>

    <div class="field">
      <label>抽選履歴</label>
      <div class="history-list" id="historyList">まだ抽選履歴はありません</div>
    </div>

    __PRO_UPSELL_HTML__
  </aside>

  <script>
__SHARED_SE_JS__

(function() {
  const IS_PRO = __IS_PRO_BOOL__;
  const IS_DEMO = __IS_DEMO_BOOL__;
  const MAX_ITEMS = __MAX_ITEMS__;
  const THEMES = __THEMES_JSON__;
  const RICH_SKINS = __RICH_SKINS_JSON__;
  const PRESETS = __PRESETS_JSON__;
  const STORAGE_KEY = IS_DEMO ? 'streamwheel_demo_v2_rich' : ('streamwheel_state_v1_' + (IS_PRO ? 'pro' : 'free'));
  const sfx = new StreamSoundFX();

  const state = {
    title: '🎯 企画ルーレット',
    theme: IS_DEMO && RICH_SKINS.gothic_roulette ? 'gothic_roulette' : 'neon_cyber',
    mode: 'wheel',
    bg: '__INIT_BODY_CLASS__',
    volume: 45,
    noRepeat: false,
    rawText: PRESETS['罰ゲーム企画'],
    removedNames: [],
    history: [],
    rotation: 0,
    spinning: false
  };

  function loadState() {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
      if (saved) Object.assign(state, saved, { spinning: false });
      if (!THEMES[state.theme]) state.theme = 'neon_cyber';
      if (!IS_PRO) { state.mode = 'wheel'; state.noRepeat = false; }
    } catch (e) {}
  }

  function saveState() {
    try {
      const copy = Object.assign({}, state, { spinning: false });
      localStorage.setItem(STORAGE_KEY, JSON.stringify(copy));
    } catch (e) {}
  }

  function parseItems() {
    const lines = (state.rawText || '').split(/\\r?\\n/).map(l => l.trim()).filter(Boolean);
    const items = [];
    for (const line of lines) {
      if (items.length >= MAX_ITEMS) break;
      let name = line;
      let weight = 1;
      if (IS_PRO && line.includes(',')) {
        const parts = line.split(',');
        const w = parseFloat(parts[parts.length - 1]);
        if (!isNaN(w) && w > 0) {
          weight = w;
          name = parts.slice(0, -1).join(',').trim();
        }
      }
      if (name && (!state.noRepeat || !state.removedNames.includes(name))) {
        items.push({ name, weight });
      }
    }
    return items.length ? items : [{ name: '項目を入力してください', weight: 1 }];
  }

  function applyTheme() {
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

    document.body.classList.remove('bg-obs', 'bg-dark', 'bg-green', 'bg-grid');
    document.body.classList.add(state.bg);
    document.getElementById('displayTitle').textContent = state.title || '🎯 企画ルーレット';

    document.getElementById('wheelStage').style.display = state.mode === 'wheel' ? 'flex' : 'none';
    document.getElementById('slotStage').style.display = state.mode === 'slot' ? 'flex' : 'none';
    document.getElementById('gachaStage').style.display = state.mode === 'gacha' ? 'flex' : 'none';
    const modeNames = { wheel: 'WHEEL', slot: 'SLOT', gacha: 'GACHA' };
    document.getElementById('modeBadge').textContent = modeNames[state.mode] || 'WHEEL';

    const skin = (IS_PRO && t.richSkin && RICH_SKINS[t.richSkin]) ? RICH_SKINS[t.richSkin] : null;
    const rimEl = document.getElementById('richOuterRim');
    const capEl = document.getElementById('richCenterCap');
    const rPtrEl = document.getElementById('richPointer');
    const cPtrEl = document.getElementById('pointerArrow');
    const btnFlat = document.getElementById('btnSpin');
    const btnRich = document.getElementById('btnRichSpin');
    const rSpinImg = document.getElementById('richSpinImg');
    const rBanner = document.getElementById('richBannerImg');
    const wLabel = document.getElementById('winnerLabel');

    if (skin && skin.outer_rim) {
      rimEl.src = skin.outer_rim;
      rimEl.style.display = 'block';
    } else {
      rimEl.style.display = 'none';
    }
    if (skin && skin.center_cap) {
      capEl.src = skin.center_cap;
      capEl.style.display = 'block';
    } else {
      capEl.style.display = 'none';
    }
    if (skin && skin.pointer) {
      rPtrEl.src = skin.pointer;
      rPtrEl.style.display = 'block';
      cPtrEl.style.display = 'none';
    } else {
      rPtrEl.style.display = 'none';
      cPtrEl.style.display = 'block';
    }
    if (skin && skin.spin_btn) {
      rSpinImg.src = skin.spin_btn;
      btnRich.style.display = 'inline-flex';
      btnFlat.style.display = 'none';
    } else {
      btnRich.style.display = 'none';
      btnFlat.style.display = 'block';
    }
    if (skin && skin.banner_jackpot) {
      rBanner.src = skin.banner_jackpot;
      rBanner.style.display = 'block';
      wLabel.style.display = 'none';
    } else {
      rBanner.style.display = 'none';
      wLabel.style.display = 'block';
    }
    ['rcTL', 'rcTR', 'rcBL', 'rcBR'].forEach(cid => {
      const el = document.getElementById(cid);
      if (skin && skin.corner_tl) {
        el.src = skin.corner_tl;
        el.style.display = 'block';
      } else {
        el.style.display = 'none';
      }
    });
    document.querySelectorAll('.skin-pill').forEach(p => {
      p.classList.toggle('active', p.dataset.skin === state.theme);
    });
    drawWheel();
  }

  const canvas = document.getElementById('wheelCanvas');
  const ctx = canvas.getContext('2d');

  function drawWheel() {
    const items = parseItems();
    const t = THEMES[state.theme] || THEMES.neon_cyber;
    const skin = (IS_PRO && t.richSkin && RICH_SKINS[t.richSkin]) ? RICH_SKINS[t.richSkin] : null;
    const totalW = items.reduce((a, b) => a + b.weight, 0);
    const cx = canvas.width / 2;
    const cy = canvas.height / 2;
    const r = skin ? Math.round(cx * ((skin.innerRatio || 0.74) + 0.02)) : (cx - 22);

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    if (!skin) {
      // Outer decorative ring (vector CSS themes)
      ctx.beginPath();
      ctx.arc(cx, cy, r + 12, 0, Math.PI * 2);
      ctx.fillStyle = t.card;
      ctx.fill();
      ctx.lineWidth = 6;
      ctx.strokeStyle = t.border;
      ctx.stroke();

      // Rim lights
      for (let i = 0; i < 16; i++) {
        const a = (i / 16) * Math.PI * 2;
        const lx = cx + Math.cos(a) * (r + 6);
        const ly = cy + Math.sin(a) * (r + 6);
        ctx.beginPath();
        ctx.arc(lx, ly, 4, 0, Math.PI * 2);
        ctx.fillStyle = (i + Math.floor(state.rotation * 4)) % 2 === 0 ? '#fde047' : '#ffffff';
        ctx.fill();
      }
    }

    let startAngle = state.rotation - Math.PI / 2;
    items.forEach((item, idx) => {
      const slice = (item.weight / totalW) * Math.PI * 2;
      const endAngle = startAngle + slice;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.arc(cx, cy, r, startAngle, endAngle);
      ctx.closePath();
      ctx.fillStyle = t.wheel[idx % t.wheel.length];
      ctx.fill();
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = 'rgba(255,255,255,0.65)';
      ctx.stroke();

      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(startAngle + slice / 2);
      ctx.textAlign = 'right';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#ffffff';
      ctx.shadowColor = 'rgba(0,0,0,0.75)';
      ctx.shadowBlur = 4;
      const fontSize = items.length > 10 ? 15 : (items.length > 6 ? 18 : 21);
      ctx.font = `900 ${fontSize}px sans-serif`;
      const label = item.name.length > 11 ? item.name.slice(0, 10) + '…' : item.name;
      ctx.fillText(label, r - 14, 0, Math.max(50, r * 0.54));
      ctx.restore();

      startAngle = endAngle;
    });

    if (!skin || !skin.center_cap) {
      // Center hub
      ctx.beginPath();
      ctx.arc(cx, cy, 34, 0, Math.PI * 2);
      ctx.fillStyle = t.card;
      ctx.fill();
      ctx.lineWidth = 4;
      ctx.strokeStyle = t.border;
      ctx.stroke();
      ctx.fillStyle = '#fde047';
      ctx.font = '900 18px sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('GO', cx, cy + 1);
    }
  }

  function pickWeighted(items) {
    const total = items.reduce((s, it) => s + it.weight, 0);
    let r = Math.random() * total;
    for (let i = 0; i < items.length; i++) {
      r -= items[i].weight;
      if (r <= 0) return { item: items[i], index: i };
    }
    return { item: items[items.length - 1], index: items.length - 1 };
  }

  function finishSpin(winnerName) {
    state.spinning = false;
    document.getElementById('btnSpin').disabled = false;
    document.getElementById('btnRichSpin').disabled = false;
    document.getElementById('winnerValue').textContent = winnerName;
    document.getElementById('winnerOverlay').classList.add('show');
    sfx.fanfare();
    launchConfetti(document.getElementById('confettiCanvas'));

    const ts = new Date().toLocaleTimeString('ja-JP', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    state.history.unshift(`[${ts}] ${winnerName}`);
    if (state.history.length > 20) state.history = state.history.slice(0, 20);
    if (IS_PRO && state.noRepeat && !state.removedNames.includes(winnerName)) {
      state.removedNames.push(winnerName);
    }
    renderHistory();
    saveState();
  }

  function renderHistory() {
    const el = document.getElementById('historyList');
    if (!state.history.length) {
      el.textContent = 'まだ抽選履歴はありません';
      return;
    }
    el.innerHTML = state.history.map(h => `<div>• ${h.replace(/</g, '&lt;')}</div>`).join('');
  }

  function runSpin() {
    if (state.spinning) return;
    const items = parseItems();
    if (!items.length) return;
    if (window.boothTrack) window.boothTrack('play', 'booth-wheel-' + state.mode);

    state.spinning = true;
    document.getElementById('btnSpin').disabled = true;
    document.getElementById('btnRichSpin').disabled = true;
    document.getElementById('winnerOverlay').classList.remove('show');
    sfx.volume = state.volume / 100;

    if (state.mode === 'wheel') {
      const totalW = items.reduce((a, b) => a + b.weight, 0);
      const picked = pickWeighted(items);
      let acc = 0;
      for (let i = 0; i < picked.index; i++) acc += items[i].weight;
      const midFrac = (acc + picked.item.weight * (0.25 + Math.random() * 0.5)) / totalW;
      const targetAngle = (1 - midFrac) * Math.PI * 2;
      const startRot = state.rotation;
      const spins = 6 + Math.floor(Math.random() * 3);
      const finalRot = startRot + spins * Math.PI * 2 + ((targetAngle - (startRot % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2));
      const dur = 4200;
      const t0 = performance.now();
      let lastSector = -1;
      const ptr = document.getElementById('pointerArrow');
      const rPtr = document.getElementById('richPointer');

      function anim(now) {
        const p = Math.min(1, (now - t0) / dur);
        const ease = 1 - Math.pow(1 - p, 3.6);
        state.rotation = startRot + (finalRot - startRot) * ease;
        drawWheel();

        const norm = ((Math.PI * 2 - (state.rotation % (Math.PI * 2))) + Math.PI * 2) % (Math.PI * 2);
        const curSector = Math.floor((norm / (Math.PI * 2)) * items.length);
        if (curSector !== lastSector) {
          lastSector = curSector;
          sfx.tick(520 + (1 - p) * 280);
          ptr.classList.add('kick');
          rPtr.classList.add('kick');
          setTimeout(() => { ptr.classList.remove('kick'); rPtr.classList.remove('kick'); }, 55);
        }
        if (p < 1) requestAnimationFrame(anim);
        else finishSpin(picked.item.name);
      }
      requestAnimationFrame(anim);
    } else if (state.mode === 'slot') {
      const picked = pickWeighted(items);
      const slotEl = document.getElementById('slotText');
      const subEl = document.getElementById('slotSub');
      subEl.textContent = '🎰 高速抽選中...';
      let steps = 0;
      const totalSteps = 28;
      function nextTick() {
        const cur = steps === totalSteps ? picked.item.name : items[steps % items.length].name;
        slotEl.textContent = cur;
        sfx.tick(480 + steps * 14);
        steps++;
        if (steps <= totalSteps) {
          const delay = 45 + Math.pow(steps / totalSteps, 2.4) * 240;
          setTimeout(nextTick, delay);
        } else {
          subEl.textContent = '✨ 抽選確定！';
          finishSpin(picked.item.name);
        }
      }
      nextTick();
    } else {
      const picked = pickWeighted(items);
      const orb = document.getElementById('gachaOrb');
      const cap = document.getElementById('gachaCaption');
      orb.classList.add('shaking');
      cap.textContent = '🔮 カプセル排出中...';
      let c = 0;
      const iv = setInterval(() => {
        sfx.tick(560 + c * 40);
        c++;
        if (c >= 10) {
          clearInterval(iv);
          orb.classList.remove('shaking');
          cap.textContent = '✨ カプセル開封！';
          finishSpin(picked.item.name);
        }
      }, 170);
    }
  }

  function initUI() {
    loadState();
    const selTheme = document.getElementById('selTheme');
    selTheme.innerHTML = Object.entries(THEMES)
      .map(([k, v]) => `<option value="${k}">${v.name}</option>`)
      .join('');
    selTheme.value = state.theme;
    document.getElementById('inpTitle').value = state.title;
    document.getElementById('selMode').value = state.mode;
    document.getElementById('selBg').value = state.bg;
    document.getElementById('inpVol').value = state.volume;
    document.getElementById('volLabel').textContent = state.volume + '%';
    document.getElementById('txtItems').value = state.rawText;

    const chkNoRep = document.getElementById('chkNoRepeat');
    if (chkNoRep) chkNoRep.checked = !!state.noRepeat;

    const selPreset = document.getElementById('selPreset');
    if (selPreset) {
      selPreset.innerHTML = '<option value="">-- 企画プリセットから選ぶ --</option>' +
        Object.keys(PRESETS).map(k => `<option value="${k}">${k}</option>`).join('');
      selPreset.addEventListener('change', () => {
        if (PRESETS[selPreset.value]) {
          document.getElementById('txtItems').value = PRESETS[selPreset.value];
          document.getElementById('inpTitle').value = '🎯 ' + selPreset.value;
        }
      });
    }

    document.getElementById('btnApply').addEventListener('click', () => {
      state.title = document.getElementById('inpTitle').value.trim() || '🎯 企画ルーレット';
      state.theme = selTheme.value;
      state.mode = document.getElementById('selMode').value;
      state.bg = document.getElementById('selBg').value;
      state.volume = Number(document.getElementById('inpVol').value);
      state.rawText = document.getElementById('txtItems').value;
      if (chkNoRep) state.noRepeat = chkNoRep.checked;
      saveState();
      applyTheme();
      sfx.click();
    });

    selTheme.addEventListener('change', () => { state.theme = selTheme.value; saveState(); applyTheme(); });
    document.getElementById('selMode').addEventListener('change', () => { state.mode = document.getElementById('selMode').value; saveState(); applyTheme(); });
    document.getElementById('selBg').addEventListener('change', () => { state.bg = document.getElementById('selBg').value; saveState(); applyTheme(); });
    document.getElementById('inpVol').addEventListener('input', (e) => {
      state.volume = Number(e.target.value);
      document.getElementById('volLabel').textContent = state.volume + '%';
      saveState();
    });

    document.getElementById('btnRestoreRemoved').addEventListener('click', () => {
      state.removedNames = [];
      saveState();
      drawWheel();
      sfx.click();
    });

    document.getElementById('btnSpin').addEventListener('click', runSpin);
    document.getElementById('btnRichSpin').addEventListener('click', runSpin);
    document.querySelectorAll('.skin-pill').forEach(pill => {
      pill.addEventListener('click', () => {
        const sk = pill.dataset.skin;
        if (!THEMES[sk]) return;
        state.theme = sk;
        selTheme.value = sk;
        saveState();
        applyTheme();
        sfx.click();
        if (window.boothTrack) window.boothTrack('play', 'booth-wheel-skin-' + sk);
      });
    });
    document.getElementById('gachaOrb').addEventListener('click', runSpin);
    document.getElementById('btnCloseWinner').addEventListener('click', () => {
      document.getElementById('winnerOverlay').classList.remove('show');
      drawWheel();
    });
    document.getElementById('btnToggleDrawer').addEventListener('click', () => {
      const open = document.getElementById('settingsDrawer').classList.toggle('open');
      document.body.classList.toggle('drawer-open', open);
    });
    document.getElementById('btnCloseDrawer').addEventListener('click', () => {
      document.getElementById('settingsDrawer').classList.remove('open');
      document.body.classList.remove('drawer-open');
    });
    document.getElementById('btnToggleStreamMode').addEventListener('click', () => {
      document.body.classList.toggle('stream-mode');
      document.getElementById('settingsDrawer').classList.remove('open');
      document.body.classList.remove('drawer-open');
    });
    if (document.getElementById('settingsDrawer').classList.contains('open')) {
      document.body.classList.add('drawer-open');
    }

    window.addEventListener('keydown', (e) => {
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
      if (e.code === 'Space') { e.preventDefault(); runSpin(); }
      if (e.key === 'h' || e.key === 'H') { document.body.classList.toggle('stream-mode'); }
    });

    renderHistory();
    applyTheme();
  }

  initUI();
})();
  </script>
__TRACKING_HTML__
</body>
</html>
"""

    extra_modes = (
        '<option value="slot">🎰 ドラムロール・スロット</option><option value="gacha">🔮 カプセルガチャ演出</option>'
        if is_pro
        else ""
    )
    preset_row = (
        '<div class="field"><label>企画プリセット読込 (PRO)</label><select id="selPreset"></select></div>'
        if is_pro
        else ""
    )
    pro_options = (
        '<label class="check-row"><input type="checkbox" id="chkNoRepeat" /> 当たった項目を自動で除外（重複なし抽選）</label>'
        if is_pro
        else ""
    )

    demo_skin_pills = (
        """<div class="skin-pills">
        <button type="button" class="skin-pill" data-skin="gothic_roulette">💀 ゴシック (AAA素材)</button>
        <button type="button" class="skin-pill" data-skin="kawaii_crystal">💎 ゆめかわクリスタル (AAA素材)</button>
        <button type="button" class="skin-pill" data-skin="neon_cyber">⚡ ネオンサイバー</button>
      </div>"""
        if is_demo
        else ""
    )

    replacements = {
        "__EDITION_BADGE__": edition_badge,
        "__BODY_BG__": "#090d16" if is_demo else "transparent",
        "__INIT_BODY_CLASS__": "bg-dark" if is_demo else "bg-obs",
        "__INIT_DRAWER_CLASS__": "open" if is_demo else "",
        "__STAGE_PAD__": "60px 16px 20px" if is_demo else "16px",
        "__CTRL_TOP__": "54px" if is_demo else "14px",
        "__DRAWER_TOP__": "96px" if is_demo else "54px",
        "__DEMO_BAR_HTML__": demo_bar_html,
        "__DEMO_SKIN_PILLS__": demo_skin_pills,
        "__EXTRA_MODES__": extra_modes,
        "__PRESET_ROW__": preset_row,
        "__WEIGHT_HINT__": " / 確率比率は「項目名,重み」" if is_pro else "",
        "__MAX_ITEMS__": str(max_items),
        "__PRO_OPTIONS__": pro_options,
        "__PRO_UPSELL_HTML__": pro_upsell_html,
        "__SHARED_SE_JS__": SHARED_SE_JS,
        "__IS_PRO_BOOL__": "true" if is_pro else "false",
        "__IS_DEMO_BOOL__": "true" if is_demo else "false",
        "__THEMES_JSON__": themes_json,
        "__RICH_SKINS_JSON__": rich_skins_json,
        "__PRESETS_JSON__": json.dumps(presets, ensure_ascii=False),
        "__TRACKING_HTML__": tracking_html,
        "__OG_META__": (
            """<meta property="og:type" content="website" />
  <meta property="og:title" content="StreamWheel LIVE DEMO | OBS透過＆効果音付きAAA配信ルーレット" />
  <meta property="og:description" content="OBSブラウザソースにローカルHTMLをドラッグするだけ！ゴシック＆VTuberクリスタルAAAスキン＋効果音内蔵・無料体験デモ。" />
  <meta property="og:url" content="https://studyhelperproject.github.io/trend-minigames/booth-demo/wheel/" />
  <meta property="og:image" content="https://studyhelperproject.github.io/trend-minigames/ogp/streamwheel-aaa.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="StreamWheel LIVE DEMO | OBS透過＆効果音付きAAA配信ルーレット" />
  <meta name="twitter:description" content="OBSにローカルHTMLをドラッグするだけ！ゴシック＆クリスタルAAAスキン＋WebAudio効果音付き配信ルーレット無料デモ。" />
  <meta name="twitter:image" content="https://studyhelperproject.github.io/trend-minigames/ogp/streamwheel-aaa.png" />"""
            if is_demo
            else ""
        ),
    }
    for k, v in replacements.items():
        html = html.replace(k, v)
    return html
