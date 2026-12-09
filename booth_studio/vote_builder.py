#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
商品④：StreamVote & HypeGauge（わんコメ連携・視聴者コメント参加型アンケート＆応援ハイプゲージ＆2陣営綱引きバトル）
- わんコメ(OneComme)公式 OneSDK (localhost:11180) 自動接続 ＋ 旧WebSocketフォールバック
- わんコメ無しでも動作する手動操作＆「模擬コメント体験」シミュレーター内蔵
- FREE版（アンケート2択・2テーマ・基本わんコメ連携） / PRO版（全3モード・4択・全8テーマ・ギフト倍率・締切タイマー） / DEMO版
"""

from .common import SHARED_SE_JS, cf_demo_tracking_js, get_themes_json


def build_stream_vote_html(edition: str, booth_item_url: str) -> str:
    is_pro = edition in ("pro", "demo")
    is_demo = edition == "demo"
    themes_json = get_themes_json(is_pro)
    title_suffix = "LIVE DEMO (PRO機能体験)" if is_demo else ("PRO完全版" if is_pro else "FREEお試し版")
    tracking_html = cf_demo_tracking_js("booth-vote") if is_demo else ""

    demo_banner = ""
    if is_demo:
        demo_banner = f"""
  <div class="demo-bar">
    <span>🎮 <strong>StreamVote &amp; HypeGauge 体験デモ</strong> — 「模擬コメント体験」を押すと視聴者コメント連動の動きを今すぐ試せます！</span>
    <div class="demo-actions">
      <a href="../index.html" class="demo-btn">← デモ一覧</a>
      <a href="{booth_item_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','vote-pro')" class="demo-btn primary">🛒 BOOTHで無料版／PRO版を見る &raquo;</a>
    </div>
  </div>"""
    elif not is_pro:
        demo_banner = f"""
  <div class="free-upsell" id="freeUpsell">
    <span>FREE版（2択アンケート・2テーマ）</span>
    <a href="{booth_item_url}" target="_blank" rel="noopener noreferrer">PRO完全版（全3モード・4択・応援ゲージ・綱引き・全8テーマ）を見る &raquo;</a>
  </div>"""

    bg_css = (
        "background: radial-gradient(circle at 20% 20%, #1e293b 0%, #090d16 70%);"
        if is_demo
        else "background: transparent;"
    )

    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StreamVote &amp; HypeGauge — {title_suffix}</title>
  <style>
    :root {{
      --bg: rgba(10, 14, 28, 0.90);
      --card: rgba(16, 24, 46, 0.94);
      --border: #00f0ff;
      --accent: #ff2a85;
      --accent2: #00f0ff;
      --text: #f8fafc;
      --muted: #94a3b8;
      --glow: 0 0 24px rgba(0, 240, 255, 0.35);
      --font: 'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 100%; height: 100%; overflow: hidden;
      font-family: var(--font); color: var(--text);
      {bg_css}
      user-select: none;
    }}
    canvas#confettiCanvas {{
      position: fixed; inset: 0; width: 100%; height: 100%;
      pointer-events: none; z-index: 90;
    }}
    .demo-bar {{
      position: fixed; top: 0; left: 0; right: 0; z-index: 80;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
      padding: 8px 16px; background: rgba(6, 9, 17, 0.94);
      border-bottom: 2px solid #fde047; font-size: 0.8rem; color: #f8fafc;
    }}
    .demo-actions {{ display: flex; gap: 8px; }}
    .demo-btn {{
      text-decoration: none; color: #e2e8f0; background: #1e293b; border: 1px solid #475569;
      padding: 5px 12px; border-radius: 999px; font-weight: 800; font-size: 0.76rem;
    }}
    .demo-btn.primary {{ background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; border: none; }}
    .free-upsell {{
      position: fixed; bottom: 8px; left: 10px; z-index: 30;
      background: rgba(15,23,42,0.88); border: 1px solid rgba(250,204,21,0.5);
      border-radius: 999px; padding: 4px 12px; font-size: 0.72rem; display: flex; gap: 8px; align-items: center;
    }}
    .free-upsell a {{ color: #fde047; font-weight: 800; text-decoration: none; }}
    body.stream-mode .free-upsell {{ opacity: 0; pointer-events: none; }}

    .toolbar {{
      position: fixed; top: {'52px' if is_demo else '12px'}; right: 12px; z-index: 70;
      display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; transition: opacity 0.25s, right 0.25s ease;
    }}
    body.drawer-open .toolbar {{ right: 400px; }}
    body.stream-mode .toolbar {{ opacity: 0.08; }}
    body.stream-mode .toolbar:hover {{ opacity: 1; }}
    .tool-btn {{
      background: rgba(15, 23, 42, 0.90); color: #f8fafc;
      border: 1.5px solid var(--border); border-radius: 10px;
      padding: 6px 11px; font-size: 0.78rem; font-weight: 800; cursor: pointer;
    }}
    .tool-btn:hover {{ filter: brightness(1.15); }}
    .tool-btn.sim {{ background: linear-gradient(90deg, #ec4899, #8b5cf6); border-color: #fde047; color: #fff; }}
    .conn-pill {{
      display: inline-flex; align-items: center; gap: 6px;
      padding: 6px 11px; border-radius: 10px; font-size: 0.75rem; font-weight: 800;
      background: rgba(15,23,42,0.9); border: 1.5px solid #475569; color: #cbd5e1; cursor: pointer;
    }}
    .conn-dot {{ width: 9px; height: 9px; border-radius: 50%; background: #94a3b8; display: inline-block; }}
    .conn-pill.connected {{ border-color: #4ade80; color: #bbf7d0; }}
    .conn-pill.connected .conn-dot {{ background: #4ade80; box-shadow: 0 0 8px #4ade80; }}
    .conn-pill.simulating {{ border-color: #fde047; color: #fef08a; }}
    .conn-pill.simulating .conn-dot {{ background: #fde047; box-shadow: 0 0 8px #fde047; }}

    .stage-wrap {{
      width: 100%; height: 100%;
      display: flex; align-items: center; justify-content: center;
      padding: {'86px 20px 24px' if is_demo else '54px 20px 24px'};
      transition: padding-right 0.25s ease;
    }}
    body.drawer-open .stage-wrap {{ padding-right: 400px; }}

    .widget-card {{
      width: min(680px, 100%);
      background: var(--bg);
      border: 3px solid var(--border);
      border-radius: 24px;
      padding: 22px 24px;
      box-shadow: var(--glow), 0 18px 44px rgba(0, 0, 0, 0.52);
      position: relative;
      transition: all 0.3s ease;
    }}
    .widget-card.fever {{
      border-color: #fde047;
      box-shadow: 0 0 38px rgba(250, 204, 21, 0.65), 0 18px 44px rgba(0, 0, 0, 0.6);
      animation: feverPulse 0.8s ease-in-out infinite alternate;
    }}
    @keyframes feverPulse {{
      from {{ transform: scale(1); }}
      to {{ transform: scale(1.015); }}
    }}

    .w-header {{
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
      margin-bottom: 14px; flex-wrap: wrap;
    }}
    .w-badge {{
      display: inline-block; background: var(--accent); color: #fff;
      font-size: 0.74rem; font-weight: 900; padding: 4px 12px; border-radius: 999px;
      letter-spacing: 0.04em;
    }}
    .w-meta {{
      display: flex; gap: 8px; align-items: center; font-size: 0.82rem; font-weight: 900; color: var(--muted);
    }}
    .w-timer {{
      background: rgba(0,0,0,0.32); border: 1.5px solid var(--accent2);
      color: var(--accent2); padding: 3px 10px; border-radius: 999px; font-variant-numeric: tabular-nums;
    }}
    .w-title {{
      font-size: clamp(1.25rem, 2.8vw, 1.65rem); font-weight: 900; line-height: 1.3;
      margin-bottom: 14px; color: var(--text);
    }}

    /* Poll Mode */
    .poll-list {{ display: flex; flex-direction: column; gap: 11px; }}
    .poll-row {{
      position: relative; background: var(--card); border: 2px solid rgba(255,255,255,0.14);
      border-radius: 14px; overflow: hidden; padding: 11px 14px; cursor: pointer;
      transition: transform 0.15s, border-color 0.25s;
    }}
    .poll-row:hover {{ transform: translateX(3px); border-color: var(--accent2); }}
    .poll-row.winner {{ border-color: #fde047; box-shadow: 0 0 18px rgba(250, 204, 21, 0.45); }}
    .poll-bar {{
      position: absolute; left: 0; top: 0; bottom: 0; width: 0%;
      opacity: 0.34; transition: width 0.45s cubic-bezier(0.22, 1, 0.36, 1);
      pointer-events: none;
    }}
    .poll-content {{
      position: relative; z-index: 2;
      display: flex; justify-content: space-between; align-items: center; gap: 10px;
    }}
    .poll-left {{ display: flex; align-items: center; gap: 10px; min-width: 0; }}
    .poll-key {{
      flex-shrink: 0; min-width: 34px; height: 34px; border-radius: 10px;
      display: inline-flex; align-items: center; justify-content: center;
      font-weight: 900; font-size: 0.95rem; color: #fff;
    }}
    .poll-label {{ font-weight: 900; font-size: 1.02rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .poll-stats {{ flex-shrink: 0; text-align: right; font-variant-numeric: tabular-nums; }}
    .poll-pct {{ font-size: 1.12rem; font-weight: 900; }}
    .poll-cnt {{ font-size: 0.74rem; color: var(--muted); font-weight: 800; }}

    /* Hype Gauge Mode */
    .hype-box {{ padding: 6px 0; }}
    .hype-top {{
      display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px;
    }}
    .hype-pct {{ font-size: 2.6rem; font-weight: 900; color: var(--accent2); font-variant-numeric: tabular-nums; }}
    .hype-count {{ font-size: 0.95rem; font-weight: 900; color: var(--muted); }}
    .hype-track {{
      height: 36px; border-radius: 999px; background: rgba(0,0,0,0.42);
      border: 2px solid var(--border); overflow: hidden; position: relative; margin-bottom: 14px;
    }}
    .hype-fill {{
      height: 100%; width: 0%; border-radius: 999px;
      background: linear-gradient(90deg, var(--accent2), var(--accent), #fde047);
      transition: width 0.35s cubic-bezier(0.22, 1, 0.36, 1);
      box-shadow: 0 0 18px var(--accent);
    }}
    .hype-keywords {{
      display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px;
    }}
    .kw-chip {{
      background: var(--card); border: 1px solid var(--border); color: var(--text);
      padding: 4px 10px; border-radius: 999px; font-size: 0.78rem; font-weight: 800; cursor: pointer;
    }}
    .kw-chip:hover {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
    .fever-banner {{
      display: none; text-align: center; padding: 10px 14px; border-radius: 14px;
      background: linear-gradient(90deg, #f59e0b, #ec4899, #8b5cf6);
      color: #fff; font-weight: 900; font-size: 1.08rem; margin-bottom: 12px;
      box-shadow: 0 0 22px rgba(236, 72, 153, 0.6);
    }}
    .fever-banner.show {{ display: block; }}

    /* VS Tug-of-War Mode */
    .vs-teams {{
      display: flex; justify-content: space-between; align-items: flex-end; gap: 12px; margin-bottom: 12px;
    }}
    .vs-side {{ flex: 1; }}
    .vs-side.right {{ text-align: right; }}
    .vs-name {{ font-size: 1.15rem; font-weight: 900; }}
    .vs-kw {{ font-size: 0.76rem; color: var(--muted); font-weight: 800; margin-top: 2px; }}
    .vs-score {{ font-size: 1.85rem; font-weight: 900; font-variant-numeric: tabular-nums; margin-top: 4px; }}
    .vs-bar-wrap {{
      height: 40px; border-radius: 999px; overflow: hidden; display: flex;
      border: 2.5px solid var(--border); background: rgba(0,0,0,0.4); position: relative; margin-bottom: 14px;
    }}
    .vs-left-bar {{
      height: 100%; width: 50%; background: linear-gradient(90deg, #ff2a85, #fb7185);
      transition: width 0.4s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .vs-right-bar {{
      height: 100%; flex: 1; background: linear-gradient(90deg, #38bdf8, #00c2ff);
    }}
    .vs-mid-spark {{
      position: absolute; top: 0; bottom: 0; width: 6px; left: 50%; transform: translateX(-50%);
      background: #fde047; box-shadow: 0 0 14px #fde047; transition: left 0.4s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .vs-quick-row {{ display: flex; gap: 10px; }}
    .vs-quick-btn {{
      flex: 1; border: none; border-radius: 12px; padding: 9px; font-weight: 900; font-size: 0.85rem;
      color: #fff; cursor: pointer;
    }}

    /* Action & Live Comment Feed Footer */
    .w-footer {{
      margin-top: 14px; padding-top: 12px; border-top: 1px dashed rgba(255,255,255,0.18);
      display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap;
    }}
    .live-toast {{
      font-size: 0.8rem; color: var(--muted); font-weight: 800;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 380px;
    }}
    .live-toast strong {{ color: var(--accent2); }}
    .quick-ctrls {{ display: flex; gap: 6px; transition: opacity 0.25s; }}
    body.stream-mode .quick-ctrls {{ opacity: 0; pointer-events: none; }}
    .q-btn {{
      background: rgba(255,255,255,0.1); color: var(--text); border: 1px solid rgba(255,255,255,0.22);
      border-radius: 8px; padding: 5px 10px; font-size: 0.76rem; font-weight: 800; cursor: pointer;
    }}
    .q-btn.accent {{ background: var(--accent); border-color: var(--accent); color: #fff; }}

    /* Settings Drawer */
    .drawer {{
      position: fixed; top: {'44px' if is_demo else '0'}; right: 0; bottom: 0; width: 385px; max-width: 94vw;
      background: rgba(9, 13, 24, 0.97); border-left: 2px solid var(--border);
      padding: 18px 16px 32px; overflow-y: auto; z-index: 75;
      transform: translateX(105%); transition: transform 0.25s ease; color: #f8fafc;
    }}
    .drawer.open {{ transform: translateX(0); }}
    .drawer h2 {{ font-size: 1.05rem; color: #fde047; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }}
    .field {{ margin-bottom: 13px; }}
    .field label {{ display: block; font-size: 0.76rem; color: #cbd5e1; font-weight: 800; margin-bottom: 4px; }}
    .field input[type="text"], .field input[type="number"], .field select, .field textarea {{
      width: 100%; background: #0f172a; color: #fff; border: 1px solid #334155;
      border-radius: 8px; padding: 7px 9px; font-size: 0.84rem; font-family: inherit;
    }}
    .field textarea {{ min-height: 92px; resize: vertical; line-height: 1.45; }}
    .check-row {{ display: flex; align-items: center; gap: 8px; font-size: 0.8rem; color: #e2e8f0; margin: 6px 0; }}
    .mode-pills {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }}
    .mode-pill {{
      background: #1e293b; color: #cbd5e1; border: 1.5px solid #334155; border-radius: 9px;
      padding: 8px 4px; font-size: 0.76rem; font-weight: 900; cursor: pointer; text-align: center;
    }}
    .mode-pill.active {{ background: #0284c7; color: #fff; border-color: #38bdf8; }}
    .mode-pill.locked {{ opacity: 0.45; cursor: not-allowed; }}
    .drawer-btn {{
      width: 100%; padding: 9px; border-radius: 10px; border: none; font-weight: 900; font-size: 0.84rem;
      cursor: pointer; margin-top: 6px;
    }}
    .drawer-btn.save {{ background: linear-gradient(90deg, #10b981, #06b6d4); color: #052e16; }}
    .drawer-btn.conn {{ background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; }}
    .hint {{ font-size: 0.72rem; color: #94a3b8; line-height: 1.45; margin-top: 4px; }}
    @media (max-width: 900px) {{
      body.drawer-open .stage-wrap {{ padding-right: 20px; }}
    }}
  </style>
</head>
<body>
  <canvas id="confettiCanvas"></canvas>
  {demo_banner}

  <div class="toolbar">
    <button class="conn-pill" id="btnOneComme" title="わんコメ(OneComme)へ接続／再接続">
      <span class="conn-dot"></span><span id="connLabel">わんコメ未接続</span>
    </button>
    <button class="tool-btn sim" id="btnSimulate">🎬 模擬コメント体験</button>
    <button class="tool-btn" id="btnStreamMode">👁 配信モード(H)</button>
    <button class="tool-btn" id="btnDrawer">⚙ 設定</button>
  </div>

  <div class="stage-wrap">
    <div class="widget-card" id="widgetCard">
      <div class="w-header">
        <span class="w-badge" id="modeBadge">💬 視聴者リアルタイム投票</span>
        <div class="w-meta">
          <span id="totalStat">合計 0 票</span>
          <span class="w-timer" id="timerBadge">受付中</span>
        </div>
      </div>

      <div class="w-title" id="widgetTitle">次の配信企画どれがいい？数字でコメントしてね！</div>

      <!-- Mode 1: Poll -->
      <div id="viewPoll">
        <div class="poll-list" id="pollList"></div>
      </div>

      <!-- Mode 2: Hype Gauge -->
      <div id="viewHype" class="hype-box" style="display:none;">
        <div class="fever-banner" id="feverBanner">🎉 100% 達成！FEVER TIME 発動！！ 🎉</div>
        <div class="hype-top">
          <div class="hype-pct" id="hypePct">0%</div>
          <div class="hype-count" id="hypeCount">0 / 30 pt</div>
        </div>
        <div class="hype-track"><div class="hype-fill" id="hypeFill"></div></div>
        <div class="hype-keywords" id="hypeKwChips"></div>
      </div>

      <!-- Mode 3: VS Tug-of-War -->
      <div id="viewVs" style="display:none;">
        <div class="vs-teams">
          <div class="vs-side left">
            <div class="vs-name" id="vsLeftName">🍄 きのこ派</div>
            <div class="vs-kw" id="vsLeftKw">コメント: きのこ / 1 / 左</div>
            <div class="vs-score" id="vsLeftScore" style="color:#fb7185;">0票 (50%)</div>
          </div>
          <div style="font-size:1.3rem;font-weight:900;color:#fde047;padding-bottom:8px;">VS</div>
          <div class="vs-side right">
            <div class="vs-name" id="vsRightName">🎋 たけのこ派</div>
            <div class="vs-kw" id="vsRightKw">コメント: たけのこ / 2 / 右</div>
            <div class="vs-score" id="vsRightScore" style="color:#38bdf8;">0票 (50%)</div>
          </div>
        </div>
        <div class="vs-bar-wrap">
          <div class="vs-left-bar" id="vsLeftBar"></div>
          <div class="vs-right-bar"></div>
          <div class="vs-mid-spark" id="vsMidSpark"></div>
        </div>
        <div class="vs-quick-row quick-ctrls">
          <button class="vs-quick-btn" id="btnVsLeft" style="background:linear-gradient(90deg,#e11d48,#fb7185);">+1 左に手動投票</button>
          <button class="vs-quick-btn" id="btnVsRight" style="background:linear-gradient(90deg,#0284c7,#38bdf8);">+1 右に手動投票</button>
        </div>
      </div>

      <div class="w-footer">
        <div class="live-toast" id="liveToast">コメント待機中（各項目クリックまたは「模擬コメント体験」でも動作）</div>
        <div class="quick-ctrls">
          <button class="q-btn accent" id="btnFinish">🏆 締切＆発表</button>
          <button class="q-btn" id="btnReset">🔄 リセット</button>
        </div>
      </div>
    </div>
  </div>

  <!-- Settings Drawer -->
  <aside class="drawer" id="drawer">
    <h2>
      <span>⚙ StreamVote 設定</span>
      <button class="q-btn" id="btnCloseDrawer">✕ 閉じる</button>
    </h2>

    <div class="field">
      <label>動作モード切替 {'（PRO全3モード）' if is_pro else '（FREEはアンケートのみ）'}</label>
      <div class="mode-pills">
        <button class="mode-pill active" data-mode="poll">📊 投票</button>
        <button class="mode-pill {'' if is_pro else 'locked'}" data-mode="hype">🔥 応援ゲージ</button>
        <button class="mode-pill {'' if is_pro else 'locked'}" data-mode="vs">⚔️ 2陣営VS</button>
      </div>
    </div>

    <div class="field">
      <label>デザインテーマ（全ツール共通統一デザイン）</label>
      <select id="selTheme"></select>
    </div>

    <div class="field">
      <label>ウィジェット見出しタイトル</label>
      <input type="text" id="inpTitle" />
    </div>

    <!-- Poll Settings -->
    <div id="cfgPoll">
      <div class="field">
        <label>選択肢設定（1行1項目：<code>番号キー,表示ラベル,反応ワード</code> {'最大4件' if is_pro else 'FREEは最大2件'}）</label>
        <textarea id="inpPollItems"></textarea>
        <div class="hint">例: <code>1,ホラーゲーム実況,1|ホラ|ホラー</code>（<code>|</code>区切りで複数ワード反応・全角数字も自動認識）</div>
      </div>
      <div class="field">
        <label>受付タイマー秒数（0で無制限）</label>
        <input type="number" id="inpPollSec" min="0" max="600" value="60" />
      </div>
      <label class="check-row"><input type="checkbox" id="chkOneVote" checked /> 一人1票に制限する（視聴者ごとの重複連投防止）</label>
    </div>

    <!-- Hype Settings -->
    <div id="cfgHype" style="display:none;">
      <div class="field">
        <label>100%達成までの目標ポイント</label>
        <input type="number" id="inpHypeTarget" min="5" max="10000" value="30" />
      </div>
      <div class="field">
        <label>反応キーワード（カンマ区切り・<code>*</code> のみで全コメント反応）</label>
        <input type="text" id="inpHypeKws" value="がんばれ,草,888,GG,神,かわいい,ナイス" />
      </div>
      <div class="field">
        <label>スパチャ／ギフト受信時の加算ポイント</label>
        <input type="number" id="inpGiftMult" min="1" max="100" value="5" />
      </div>
    </div>

    <!-- VS Settings -->
    <div id="cfgVs" style="display:none;">
      <div class="field">
        <label>左チーム名</label>
        <input type="text" id="inpVsLeftName" value="🍄 きのこ派" />
      </div>
      <div class="field">
        <label>左チーム反応ワード（カンマ区切り）</label>
        <input type="text" id="inpVsLeftKw" value="きのこ,1,左,A" />
      </div>
      <div class="field">
        <label>右チーム名</label>
        <input type="text" id="inpVsRightName" value="🎋 たけのこ派" />
      </div>
      <div class="field">
        <label>右チーム反応ワード（カンマ区切り）</label>
        <input type="text" id="inpVsRightKw" value="たけのこ,2,右,B" />
      </div>
    </div>

    <hr style="border:none;border-top:1px solid #334155;margin:14px 0;" />

    <div class="field">
      <label>📡 わんコメ (OneComme) 連携ポート番号</label>
      <input type="number" id="inpPort" min="1024" max="65535" value="11180" />
      <label class="check-row"><input type="checkbox" id="chkAutoConnect" /> OBS起動時にわんコメへ自動接続する</label>
      <button class="drawer-btn conn" id="btnReconnect">📡 わんコメに今すぐ接続</button>
      <div class="hint">わんコメ起動中に接続すると、YouTube / Twitch / ツイキャス等の視聴者コメントがリアルタイムに自動集計されます（OneSDK公式対応＋旧WebSocket自動フォールバック）。</div>
    </div>

    <label class="check-row"><input type="checkbox" id="chkSound" checked /> 効果音（投票音・達成ファンファーレ）を鳴らす</label>
    <button class="drawer-btn save" id="btnSaveCfg">💾 設定を保存して適用</button>
  </aside>

  <script>
    {SHARED_SE_JS}
    const IS_PRO = {'true' if is_pro else 'false'};
    const IS_DEMO = {'true' if is_demo else 'false'};
    const THEMES = {themes_json};
    const STORAGE_KEY = 'streamtools_vote_v1_{edition}';
    const sfx = new StreamSoundFX();

    const DEFAULT_STATE = {{
      mode: 'poll',
      theme: 'neon_cyber',
      title: '次の配信企画どれがいい？数字でコメントしてね！',
      pollItems: IS_PRO ? [
        {{ key: '1', label: 'ホラーゲーム実況 👻', kws: ['1', 'ホラ', 'ホラー'], votes: 0 }},
        {{ key: '2', label: '視聴者参加型カスタム 🎮', kws: ['2', '参加', 'カスタム'], votes: 0 }},
        {{ key: '3', label: 'リクエスト歌枠 🎤', kws: ['3', '歌', 'うた'], votes: 0 }},
        {{ key: '4', label: '雑談＆質問コーナー 💬', kws: ['4', '雑談', '質問'], votes: 0 }},
      ] : [
        {{ key: '1', label: 'ホラーゲーム実況 👻', kws: ['1', 'ホラ', 'ホラー'], votes: 0 }},
        {{ key: '2', label: '視聴者参加型カスタム 🎮', kws: ['2', '参加', 'カスタム'], votes: 0 }},
      ],
      pollSec: 60,
      oneVotePerUser: true,
      hypeTarget: 30,
      hypeCurrent: 0,
      hypeKws: ['がんばれ', '草', '888', 'GG', '神', 'かわいい', 'ナイス'],
      giftMult: 5,
      vsLeftName: '🍄 きのこ派',
      vsLeftKws: ['きのこ', '1', '左', 'A'],
      vsRightName: '🎋 たけのこ派',
      vsRightKws: ['たけのこ', '2', '右', 'B'],
      vsLeft: 0,
      vsRight: 0,
      port: 11180,
      autoConnect: false,
      sound: true,
    }};

    let state = loadState();
    let voters = new Map();
    let seenIds = new Set();
    let pollClosed = false;
    let remainingSec = state.pollSec;
    let timerHandle = null;
    let feverTriggered = false;
    let simHandle = null;
    let wsHandle = null;
    let oneSdkConnected = false;

    function loadState() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) {{
          const parsed = JSON.parse(raw);
          const merged = Object.assign({{}}, DEFAULT_STATE, parsed);
          if (!IS_PRO) {{
            merged.mode = 'poll';
            merged.pollItems = (merged.pollItems || DEFAULT_STATE.pollItems).slice(0, 2);
          }}
          if (!THEMES[merged.theme]) merged.theme = 'neon_cyber';
          return merged;
        }}
      }} catch (e) {{}}
      return JSON.parse(JSON.stringify(DEFAULT_STATE));
    }}

    function saveState() {{
      try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }} catch (e) {{}}
    }}

    function normalizeText(raw) {{
      if (!raw) return '';
      const div = document.createElement('div');
      div.innerHTML = String(raw);
      const txt = (div.textContent || div.innerText || '').trim();
      return txt.replace(/[０-９Ａ-Ｚａ-ｚ]/g, ch => String.fromCharCode(ch.charCodeAt(0) - 0xFEE0)).toLowerCase();
    }}

    function applyTheme(themeKey) {{
      const t = THEMES[themeKey] || THEMES.neon_cyber;
      const r = document.documentElement.style;
      r.setProperty('--bg', t.bg);
      r.setProperty('--card', t.card);
      r.setProperty('--border', t.border);
      r.setProperty('--accent', t.accent);
      r.setProperty('--accent2', t.accent2);
      r.setProperty('--text', t.text);
      r.setProperty('--muted', t.muted);
      r.setProperty('--glow', t.glow);
      r.setProperty('--font', t.font);
    }}

    function setToast(user, msg) {{
      const el = document.getElementById('liveToast');
      el.innerHTML = '💬 <strong>' + escapeHtml(user) + '</strong>: ' + escapeHtml(msg);
    }}

    function escapeHtml(s) {{
      return String(s).replace(/[&<>"']/g, m => ({{ '&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;' }}[m]));
    }}

    function render() {{
      applyTheme(state.theme);
      sfx.muted = !state.sound;
      document.getElementById('widgetTitle').textContent = state.title;
      document.getElementById('viewPoll').style.display = state.mode === 'poll' ? 'block' : 'none';
      document.getElementById('viewHype').style.display = state.mode === 'hype' ? 'block' : 'none';
      document.getElementById('viewVs').style.display = state.mode === 'vs' ? 'block' : 'none';

      const card = document.getElementById('widgetCard');
      const badge = document.getElementById('modeBadge');
      const totalStat = document.getElementById('totalStat');
      const timerBadge = document.getElementById('timerBadge');
      const palette = (THEMES[state.theme] || THEMES.neon_cyber).wheel;

      if (state.mode === 'poll') {{
        card.classList.remove('fever');
        badge.textContent = '📊 視聴者リアルタイム投票';
        const total = state.pollItems.reduce((a, b) => a + b.votes, 0);
        totalStat.textContent = '合計 ' + total + ' 票';
        timerBadge.textContent = pollClosed ? '🏆 結果確定' : (state.pollSec > 0 ? '残り ' + remainingSec + '秒' : '受付中');

        const maxVotes = Math.max(0, ...state.pollItems.map(i => i.votes));
        const list = document.getElementById('pollList');
        list.innerHTML = '';
        state.pollItems.forEach((item, idx) => {{
          const pct = total > 0 ? Math.round((item.votes / total) * 100) : 0;
          const col = palette[idx % palette.length];
          const isWin = pollClosed && maxVotes > 0 && item.votes === maxVotes;
          const row = document.createElement('div');
          row.className = 'poll-row' + (isWin ? ' winner' : '');
          row.innerHTML = `
            <div class="poll-bar" style="width:${{pct}}%;background:${{col}};"></div>
            <div class="poll-content">
              <div class="poll-left">
                <span class="poll-key" style="background:${{col}};">${{escapeHtml(item.key)}}</span>
                <span class="poll-label">${{isWin ? '👑 ' : ''}}${{escapeHtml(item.label)}}</span>
              </div>
              <div class="poll-stats">
                <div class="poll-pct">${{pct}}%</div>
                <div class="poll-cnt">${{item.votes}} 票</div>
              </div>
            </div>`;
          row.onclick = () => {{
            if (pollClosed) return;
            item.votes += 1;
            sfx.tick(580 + idx * 90);
            setToast('手動テスト', item.label + ' に +1票');
            saveState();
            render();
            if (window.boothTrack) window.boothTrack('play', 'booth-vote-poll');
          }};
          list.appendChild(row);
        }});
      }} else if (state.mode === 'hype') {{
        badge.textContent = '🔥 視聴者応援ハイプゲージ';
        const pct = Math.min(100, Math.round((state.hypeCurrent / Math.max(1, state.hypeTarget)) * 100));
        totalStat.textContent = state.hypeCurrent + ' / ' + state.hypeTarget + ' pt';
        timerBadge.textContent = pct >= 100 ? '🎉 FEVER!!' : '応援受付中';
        document.getElementById('hypePct').textContent = pct + '%';
        document.getElementById('hypeCount').textContent = state.hypeCurrent + ' / ' + state.hypeTarget + ' pt';
        document.getElementById('hypeFill').style.width = pct + '%';
        const isFever = pct >= 100;
        card.classList.toggle('fever', isFever);
        document.getElementById('feverBanner').classList.toggle('show', isFever);

        const chips = document.getElementById('hypeKwChips');
        chips.innerHTML = '';
        state.hypeKws.forEach(kw => {{
          const b = document.createElement('button');
          b.className = 'kw-chip';
          b.textContent = kw === '*' ? '💬 全コメントで+1pt' : '💬 ' + kw;
          b.onclick = () => handleIncomingComment('手動応援', 'manual-' + Math.random(), kw === '*' ? '応援！' : kw, false);
          chips.appendChild(b);
        }});
        const giftChip = document.createElement('button');
        giftChip.className = 'kw-chip';
        giftChip.style.borderColor = '#fde047';
        giftChip.style.color = '#fde047';
        giftChip.textContent = '🎁 ギフトテスト (+' + state.giftMult + 'pt)';
        giftChip.onclick = () => handleIncomingComment('ギフトテスト', 'gift-' + Math.random(), '応援スパチャ！', true);
        chips.appendChild(giftChip);
      }} else {{
        card.classList.remove('fever');
        badge.textContent = '⚔️ コメント2陣営 綱引きバトル';
        const tot = state.vsLeft + state.vsRight;
        const lPct = tot > 0 ? Math.round((state.vsLeft / tot) * 100) : 50;
        const rPct = 100 - lPct;
        totalStat.textContent = '合計 ' + tot + ' 票';
        timerBadge.textContent = pollClosed ? '🏆 決着！' : 'バトル中';
        document.getElementById('vsLeftName').textContent = state.vsLeftName;
        document.getElementById('vsRightName').textContent = state.vsRightName;
        document.getElementById('vsLeftKw').textContent = 'コメント: ' + state.vsLeftKws.join(' / ');
        document.getElementById('vsRightKw').textContent = 'コメント: ' + state.vsRightKws.join(' / ');
        document.getElementById('vsLeftScore').textContent = state.vsLeft + '票 (' + lPct + '%)';
        document.getElementById('vsRightScore').textContent = state.vsRight + '票 (' + rPct + '%)';
        document.getElementById('vsLeftBar').style.width = lPct + '%';
        document.getElementById('vsMidSpark').style.left = lPct + '%';
      }}
    }}

    function handleIncomingComment(userName, userId, rawComment, hasGift) {{
      if (pollClosed) return;
      const norm = normalizeText(rawComment);
      if (!norm && !hasGift) return;
      const uid = String(userId || userName || 'anon');

      if (state.mode === 'poll') {{
        const matchedIdx = state.pollItems.findIndex(item =>
          item.kws.some(k => {{
            const nk = normalizeText(k);
            return nk && (norm === nk || norm.startsWith(nk + ' ') || (nk.length >= 2 && norm.includes(nk)));
          }})
        );
        if (matchedIdx < 0) return;
        if (state.oneVotePerUser && voters.has(uid)) {{
          const prev = voters.get(uid);
          if (prev === matchedIdx) return;
          if (state.pollItems[prev] && state.pollItems[prev].votes > 0) state.pollItems[prev].votes -= 1;
        }}
        voters.set(uid, matchedIdx);
        state.pollItems[matchedIdx].votes += 1;
        sfx.tick(600 + matchedIdx * 85);
        setToast(userName, '「' + state.pollItems[matchedIdx].key + '」に投票！');
        saveState();
        render();
      }} else if (state.mode === 'hype') {{
        const matchAll = state.hypeKws.includes('*');
        const matched = hasGift || matchAll || state.hypeKws.some(k => norm.includes(normalizeText(k)));
        if (!matched) return;
        const pts = hasGift ? state.giftMult : 1;
        state.hypeCurrent += pts;
        sfx.tick(hasGift ? 920 : 700);
        setToast(userName, (hasGift ? '🎁ギフト +' + pts + 'pt! ' : '+' + pts + 'pt ') + rawComment);
        if (state.hypeCurrent >= state.hypeTarget && !feverTriggered) {{
          feverTriggered = true;
          sfx.fanfare();
          launchConfetti(document.getElementById('confettiCanvas'));
        }}
        saveState();
        render();
      }} else if (state.mode === 'vs') {{
        const hitLeft = state.vsLeftKws.some(k => {{
          const nk = normalizeText(k);
          return nk && (norm === nk || (nk.length >= 2 && norm.includes(nk)));
        }});
        const hitRight = state.vsRightKws.some(k => {{
          const nk = normalizeText(k);
          return nk && (norm === nk || (nk.length >= 2 && norm.includes(nk)));
        }});
        if (!hitLeft && !hitRight) return;
        const side = hitLeft ? 'L' : 'R';
        if (state.oneVotePerUser && voters.has(uid)) {{
          const prev = voters.get(uid);
          if (prev === side) return;
          if (prev === 'L' && state.vsLeft > 0) state.vsLeft -= 1;
          if (prev === 'R' && state.vsRight > 0) state.vsRight -= 1;
        }}
        voters.set(uid, side);
        if (side === 'L') state.vsLeft += 1; else state.vsRight += 1;
        sfx.tick(side === 'L' ? 560 : 780);
        setToast(userName, (side === 'L' ? state.vsLeftName : state.vsRightName) + ' を応援！');
        saveState();
        render();
      }}
    }}

    function processOneCommeArray(comments) {{
      if (!Array.isArray(comments)) return;
      comments.forEach(c => {{
        const cid = (c && c.data && c.data.id) || (c && c.id);
        if (cid) {{
          if (seenIds.has(cid)) return;
          seenIds.add(cid);
          if (seenIds.size > 4000) seenIds.clear();
        }}
        const d = (c && c.data) || c || {{}};
        const st = (c && c.state) || {{}};
        const userName = d.displayName || d.name || d.username || 'リスナー';
        const userId = d.userId || d.id || userName;
        const text = d.comment || d.message || '';
        const hasGift = Boolean(st.hasGift || d.hasGift || d.isGift);
        handleIncomingComment(userName, userId, text, hasGift);
      }});
    }}

    function setConnUI(status, text) {{
      const pill = document.getElementById('btnOneComme');
      pill.classList.remove('connected', 'simulating');
      if (status) pill.classList.add(status);
      document.getElementById('connLabel').textContent = text;
    }}

    function connectOneComme() {{
      const port = Number(state.port) || 11180;
      setConnUI('', 'わんコメ接続中...');

      function tryLegacyWs() {{
        try {{
          if (wsHandle) {{ wsHandle.close(); wsHandle = null; }}
          const ws = new WebSocket('ws://127.0.0.1:' + port + '/sub');
          wsHandle = ws;
          ws.onopen = () => setConnUI('connected', 'わんコメ接続中(WS)');
          ws.onmessage = (ev) => {{
            try {{
              const msg = JSON.parse(ev.data);
              if (msg && msg.type === 'comments' && msg.data && Array.isArray(msg.data.comments)) {{
                processOneCommeArray(msg.data.comments);
              }} else if (msg && Array.isArray(msg.comments)) {{
                processOneCommeArray(msg.comments);
              }}
            }} catch (e) {{}}
          }};
          ws.onerror = () => setConnUI('', 'わんコメ未検出(単体動作)');
          ws.onclose = () => {{ if (!oneSdkConnected) setConnUI('', 'わんコメ未接続'); }};
        }} catch (e) {{
          setConnUI('', 'わんコメ未検出(単体動作)');
        }}
      }}

      if (window.OneSDK) {{
        try {{
          window.OneSDK.setup({{ port, permissions: ['comments'], mode: 'diff' }});
          window.OneSDK.subscribe({{ action: 'comments', callback: processOneCommeArray }});
          window.OneSDK.connect();
          oneSdkConnected = true;
          setConnUI('connected', 'わんコメ接続済(OneSDK)');
          return;
        }} catch (e) {{ tryLegacyWs(); return; }}
      }}

      const sc = document.createElement('script');
      sc.src = 'http://127.0.0.1:' + port + '/templates/preset/__origin/js/onesdk.js';
      sc.onload = () => {{
        if (window.OneSDK) {{
          try {{
            window.OneSDK.setup({{ port, permissions: ['comments'], mode: 'diff' }});
            window.OneSDK.subscribe({{ action: 'comments', callback: processOneCommeArray }});
            window.OneSDK.connect();
            oneSdkConnected = true;
            setConnUI('connected', 'わんコメ接続済(OneSDK)');
            return;
          }} catch (e) {{}}
        }}
        tryLegacyWs();
      }};
      sc.onerror = () => tryLegacyWs();
      document.head.appendChild(sc);
    }}

    function startPollTimer() {{
      if (timerHandle) clearInterval(timerHandle);
      remainingSec = state.pollSec;
      if (state.mode !== 'poll' || state.pollSec <= 0) return;
      timerHandle = setInterval(() => {{
        if (pollClosed) {{ clearInterval(timerHandle); return; }}
        remainingSec -= 1;
        if (remainingSec <= 0) {{
          remainingSec = 0;
          finishAndAnnounce();
          clearInterval(timerHandle);
        }} else {{
          render();
        }}
      }}, 1000);
    }}

    function finishAndAnnounce() {{
      pollClosed = true;
      sfx.fanfare();
      launchConfetti(document.getElementById('confettiCanvas'));
      setToast('結果発表', '締切しました！集計結果を確定表示中');
      render();
      if (window.boothTrack) window.boothTrack('play', 'booth-vote-finish');
    }}

    function resetCounts() {{
      pollClosed = false;
      feverTriggered = false;
      voters.clear();
      state.pollItems.forEach(i => i.votes = 0);
      state.hypeCurrent = 0;
      state.vsLeft = 0;
      state.vsRight = 0;
      saveState();
      startPollTimer();
      setToast('システム', '集計をリセットしました');
      render();
    }}

    function runCommentSimulation() {{
      if (simHandle) {{ clearInterval(simHandle); simHandle = null; }}
      if (pollClosed) resetCounts();
      setConnUI('simulating', '模擬コメント再生中');
      const users = ['ゆい', 'たくみ', 'あおい', 'れん', 'みく', 'そら', 'はると', 'かなで', 'りく', 'ひなた', 'こうき', 'さくら'];
      let step = 0;
      if (window.boothTrack) window.boothTrack('play', 'booth-vote-sim-' + state.mode);
      simHandle = setInterval(() => {{
        const u = users[step % users.length] + '_' + step;
        const uname = users[step % users.length];
        if (state.mode === 'poll') {{
          const pick = state.pollItems[Math.floor(Math.random() * state.pollItems.length)];
          handleIncomingComment(uname, u, pick.key, false);
        }} else if (state.mode === 'hype') {{
          const isGift = step === 8;
          const kw = state.hypeKws[step % state.hypeKws.length];
          handleIncomingComment(uname, u, isGift ? 'ナイスプレイ！応援してます！' : (kw === '*' ? 'がんばれー！' : kw + '！！'), isGift);
        }} else {{
          const left = Math.random() < 0.54;
          const kw = left ? state.vsLeftKws[0] : state.vsRightKws[0];
          handleIncomingComment(uname, u, kw + 'しか勝たん！', false);
        }}
        step++;
        if (step >= 12) {{
          clearInterval(simHandle);
          simHandle = null;
          setConnUI(oneSdkConnected ? 'connected' : '', oneSdkConnected ? 'わんコメ接続済(OneSDK)' : 'わんコメ未接続');
        }}
      }}, 260);
    }}

    // Drawer UI sync
    function syncDrawerFromState() {{
      const sel = document.getElementById('selTheme');
      sel.innerHTML = '';
      Object.entries(THEMES).forEach(([k, v]) => {{
        const opt = document.createElement('option');
        opt.value = k;
        opt.textContent = v.name;
        if (k === state.theme) opt.selected = true;
        sel.appendChild(opt);
      }});
      document.getElementById('inpTitle').value = state.title;
      document.getElementById('inpPollItems').value = state.pollItems
        .map(i => `${{i.key}},${{i.label}},${{i.kws.join('|')}}`).join('\\n');
      document.getElementById('inpPollSec').value = state.pollSec;
      document.getElementById('chkOneVote').checked = state.oneVotePerUser;
      document.getElementById('inpHypeTarget').value = state.hypeTarget;
      document.getElementById('inpHypeKws').value = state.hypeKws.join(',');
      document.getElementById('inpGiftMult').value = state.giftMult;
      document.getElementById('inpVsLeftName').value = state.vsLeftName;
      document.getElementById('inpVsLeftKw').value = state.vsLeftKws.join(',');
      document.getElementById('inpVsRightName').value = state.vsRightName;
      document.getElementById('inpVsRightKw').value = state.vsRightKws.join(',');
      document.getElementById('inpPort').value = state.port;
      document.getElementById('chkAutoConnect').checked = state.autoConnect;
      document.getElementById('chkSound').checked = state.sound;

      document.querySelectorAll('.mode-pill').forEach(btn => {{
        btn.classList.toggle('active', btn.dataset.mode === state.mode);
      }});
      document.getElementById('cfgPoll').style.display = state.mode === 'poll' ? 'block' : 'none';
      document.getElementById('cfgHype').style.display = state.mode === 'hype' ? 'block' : 'none';
      document.getElementById('cfgVs').style.display = state.mode === 'vs' ? 'block' : 'none';
    }}

    function toggleDrawer(forceOpen) {{
      const d = document.getElementById('drawer');
      const willOpen = typeof forceOpen === 'boolean' ? forceOpen : !d.classList.contains('open');
      d.classList.toggle('open', willOpen);
      document.body.classList.toggle('drawer-open', willOpen);
    }}

    document.getElementById('btnDrawer').onclick = () => toggleDrawer();
    document.getElementById('btnCloseDrawer').onclick = () => toggleDrawer(false);
    document.getElementById('btnStreamMode').onclick = () => document.body.classList.toggle('stream-mode');
    document.getElementById('btnSimulate').onclick = runCommentSimulation;
    document.getElementById('btnOneComme').onclick = connectOneComme;
    document.getElementById('btnReconnect').onclick = connectOneComme;
    document.getElementById('btnFinish').onclick = finishAndAnnounce;
    document.getElementById('btnReset').onclick = resetCounts;
    document.getElementById('btnVsLeft').onclick = () => handleIncomingComment('手動投票', 'mL-' + Math.random(), state.vsLeftKws[0], false);
    document.getElementById('btnVsRight').onclick = () => handleIncomingComment('手動投票', 'mR-' + Math.random(), state.vsRightKws[0], false);

    document.querySelectorAll('.mode-pill').forEach(btn => {{
      btn.onclick = () => {{
        const m = btn.dataset.mode;
        if (!IS_PRO && m !== 'poll') {{
          alert('応援ハイプゲージ＆2陣営VSモードはPRO完全版でご利用いただけます！');
          return;
        }}
        state.mode = m;
        pollClosed = false;
        feverTriggered = false;
        if (m === 'hype' && state.title.includes('配信企画')) state.title = '🔥 視聴者応援ハイプゲージ！コメントで満タンにしよう！';
        if (m === 'vs' && (state.title.includes('配信企画') || state.title.includes('ハイプ'))) state.title = '⚔️ 究極の2択！コメント綱引きバトル！';
        if (m === 'poll' && (state.title.includes('ハイプ') || state.title.includes('綱引き'))) state.title = '次の配信企画どれがいい？数字でコメントしてね！';
        syncDrawerFromState();
        saveState();
        startPollTimer();
        render();
        if (window.boothTrack) window.boothTrack('play', 'booth-vote-mode-' + m);
      }};
    }});

    document.getElementById('btnSaveCfg').onclick = () => {{
      state.theme = document.getElementById('selTheme').value;
      state.title = document.getElementById('inpTitle').value.trim() || state.title;
      const maxItems = IS_PRO ? 4 : 2;
      const lines = document.getElementById('inpPollItems').value.split('\\n').map(s => s.trim()).filter(Boolean).slice(0, maxItems);
      if (lines.length >= 2) {{
        state.pollItems = lines.map((line, i) => {{
          const parts = line.split(',');
          const key = (parts[0] || String(i + 1)).trim();
          const label = (parts[1] || ('選択肢' + (i + 1))).trim();
          const kws = (parts[2] || key).split('|').map(s => s.trim()).filter(Boolean);
          const prev = state.pollItems[i];
          return {{ key, label, kws, votes: prev && prev.label === label ? prev.votes : 0 }};
        }});
      }}
      state.pollSec = Math.max(0, Number(document.getElementById('inpPollSec').value) || 0);
      state.oneVotePerUser = document.getElementById('chkOneVote').checked;
      state.hypeTarget = Math.max(5, Number(document.getElementById('inpHypeTarget').value) || 30);
      state.hypeKws = document.getElementById('inpHypeKws').value.split(',').map(s => s.trim()).filter(Boolean);
      if (!state.hypeKws.length) state.hypeKws = ['*'];
      state.giftMult = Math.max(1, Number(document.getElementById('inpGiftMult').value) || 5);
      state.vsLeftName = document.getElementById('inpVsLeftName').value.trim() || '左チーム';
      state.vsLeftKws = document.getElementById('inpVsLeftKw').value.split(',').map(s => s.trim()).filter(Boolean);
      state.vsRightName = document.getElementById('inpVsRightName').value.trim() || '右チーム';
      state.vsRightKws = document.getElementById('inpVsRightKw').value.split(',').map(s => s.trim()).filter(Boolean);
      state.port = Number(document.getElementById('inpPort').value) || 11180;
      state.autoConnect = document.getElementById('chkAutoConnect').checked;
      state.sound = document.getElementById('chkSound').checked;
      saveState();
      startPollTimer();
      render();
      sfx.chime();
      toggleDrawer(false);
    }};

    document.addEventListener('keydown', (e) => {{
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
      if (e.key === 'h' || e.key === 'H') document.body.classList.toggle('stream-mode');
    }});

    syncDrawerFromState();
    render();
    startPollTimer();
    if (state.autoConnect && !IS_DEMO) connectOneComme();
  </script>
  {tracking_html}
</body>
</html>
"""
