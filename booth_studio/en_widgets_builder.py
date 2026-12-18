#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Native English HTML5 OBS Browser Source Widgets Builder
- Used for:
  1. English Interactive Live Demos (/en/demo/{wheel,counter,vote,ticker}/)
  2. Bilingual Stripe Global PRO ZIPs (booth_release/stripe_pro/)
  3. Free Public GitHub SEO Magnet Repo (ONLY free editions!)
"""

import json
from .common import SHARED_SE_JS, cf_demo_tracking_js, get_rich_skins_json, get_themes_json_en


def build_stream_wheel_en_html(edition: str, buy_url: str) -> str:
    is_pro = edition in ("pro", "demo")
    is_demo = edition == "demo"
    themes_json = get_themes_json_en(is_pro)
    rich_skins_json = get_rich_skins_json(is_pro)
    badge = "LIVE DEMO (Full PRO)" if is_demo else ("PRO Edition" if is_pro else "FREE Edition")
    max_items = 999 if is_pro else 6
    tracking_html = cf_demo_tracking_js("en-demo-wheel") if is_demo else ""
    body_bg = "radial-gradient(circle at 20% 15%, #1e293b 0%, #090d16 70%)" if is_demo else "transparent"

    presets = {
        "Subathon Wheel": "10 Pushups,1\nSpeak in Accent 3m,2\nVoice Impression,2\nViewer Chooses Next Game,2\nHydrate & Stretch,2\nSpin Twice!,1",
        "Punishment Wheel": "Drop Weapon Challenge,1\nNo Healing Round,2\nReverse Controls 2m,1\nWhisper Only 2m,2\nDrink Spicy/Sour Shot,1\nLucky Escape!,2",
        "Game Challenges": "Starter Gear Only,1\nNo Hit Attempt,1\nHUD Off Challenge,1\nEnglish Only Mode,1\nChat Picks Loadout,2\nSpeedrun Boss,1",
        "Song Requests": "Anime Opening,2\nAcoustic Chill,1\n2000s Throwback,2\nUpbeat Banger,2\nViewer Surprise,1\nHigh Note Challenge,1",
    }

    top_bar = ""
    if is_demo:
        top_bar = f"""
  <div class="demo-bar">
    <span>🎡 <strong>StreamWheel PRO Live Demo</strong> — Test Spinning Wheel, Slot Machine &amp; Gacha modes across 8 OBS themes!</span>
    <div class="demo-actions">
      <a href="../../index.html" class="demo-btn">← All Widgets</a>
      <a href="{buy_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('stripe-click','en-demo-wheel')" class="demo-btn primary">💳 Buy PRO ($9) &raquo;</a>
    </div>
  </div>"""
    elif not is_pro:
        top_bar = f"""
  <div class="free-pill">
    <span>FREE Edition (Wheel • 2 Themes • Max 6 Items)</span>
    <a href="{buy_url}" target="_blank" rel="noopener noreferrer">Upgrade to PRO ($9: Slot + Gacha + 8 Themes + Weights) &raquo;</a>
  </div>"""

    extra_modes = (
        '<option value="slot">🎰 Drumroll Slot</option><option value="gacha">🔮 Gacha Capsule</option>'
        if is_pro
        else ""
    )
    pro_only_cfg = (
        """
      <div class="field">
        <label>Quick Idea Presets</label>
        <select id="selPreset"></select>
      </div>
      <label class="check-row"><input type="checkbox" id="chkNoRepeat" /> Auto-remove winner (No repeats)</label>
      <button class="btn-sub" id="btnRestore">↩ Restore Removed Items</button>"""
        if is_pro
        else """
      <div class="upsell-box">
        <strong>✨ Unlock in StreamWheel PRO ($9):</strong><br />
        • Slot Machine &amp; Gacha Capsule modes<br />
        • 8 matching overlay themes &amp; unlimited items<br />
        • Weighted odds (e.g. <code>Jackpot,1</code>) &amp; no-repeat mode
      </div>"""
    )

    og_meta = (
        """
  <meta property="og:type" content="website" />
  <meta property="og:title" content="StreamWheel Live Demo — Transparent OBS Wheel &amp; Gacha Overlay" />
  <meta property="og:description" content="Drop 1 offline HTML into OBS Studio for transparent spinning wheel, slot &amp; gacha alerts with Gothic &amp; Kawaii Crystal AAA skins and built-in SFX." />
  <meta property="og:url" content="https://studyhelperproject.github.io/trend-minigames/en/demo/wheel/" />
  <meta property="og:image" content="https://studyhelperproject.github.io/trend-minigames/ogp/streamwheel-aaa.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="StreamWheel Live Demo — Transparent OBS Wheel &amp; Gacha Overlay" />
  <meta name="twitter:description" content="Drop 1 offline HTML into OBS Studio: Gothic &amp; Kawaii Crystal AAA wheel skins + built-in sound effects." />
  <meta name="twitter:image" content="https://studyhelperproject.github.io/trend-minigames/ogp/streamwheel-aaa.png" />"""
        if is_demo
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StreamWheel {badge} — OBS Transparent Wheel Overlay</title>{og_meta}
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
      --font: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 100%; height: 100%; overflow: hidden;
      font-family: var(--font); color: var(--text);
      background: {body_bg}; user-select: none;
    }}
    canvas#confettiCanvas {{ position: fixed; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 90; }}
    .demo-bar {{
      position: fixed; top: 0; left: 0; right: 0; z-index: 85;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
      padding: 8px 16px; background: rgba(6, 9, 17, 0.95); color: #f8fafc;
      border-bottom: 2px solid #fde047; font-size: 0.8rem;
    }}
    .demo-actions {{ display: flex; gap: 8px; }}
    .demo-btn {{
      text-decoration: none; color: #e2e8f0; background: #1e293b; border: 1px solid #475569;
      padding: 5px 12px; border-radius: 999px; font-weight: 800; font-size: 0.76rem;
    }}
    .demo-btn.primary {{ background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; border: none; }}
    .free-pill {{
      position: fixed; bottom: 8px; left: 10px; z-index: 40;
      background: rgba(15,23,42,0.88); border: 1px solid rgba(250,204,21,0.5);
      border-radius: 999px; padding: 4px 12px; font-size: 0.72rem; display: flex; gap: 8px;
    }}
    .free-pill a {{ color: #fde047; font-weight: 800; text-decoration: none; }}
    body.stream-mode .free-pill {{ opacity: 0; pointer-events: none; }}

    .toolbar {{
      position: fixed; top: {'52px' if is_demo else '12px'}; right: 12px; z-index: 80;
      display: flex; gap: 6px; transition: opacity 0.25s, right 0.25s ease;
    }}
    body.drawer-open .toolbar {{ right: 396px; }}
    body.stream-mode .toolbar {{ opacity: 0.08; }}
    body.stream-mode .toolbar:hover {{ opacity: 1; }}
    .tool-btn {{
      background: rgba(15, 23, 42, 0.92); color: #f8fafc; border: 1.5px solid var(--border);
      border-radius: 10px; padding: 6px 12px; font-size: 0.78rem; font-weight: 800; cursor: pointer;
    }}
    .stage-wrap {{
      width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
      padding: {'66px 20px 18px' if is_demo else '20px'}; transition: padding-right 0.25s ease;
    }}
    body.drawer-open .stage-wrap {{ padding-right: 396px; }}
    .widget-box {{
      width: min(560px, 100%); background: var(--bg); border: 3px solid var(--border);
      border-radius: 24px; padding: 20px 22px; box-shadow: var(--glow), 0 18px 46px rgba(0,0,0,0.55);
      text-align: center; position: relative;
    }}
    .w-title {{ font-size: 1.38rem; font-weight: 900; margin-bottom: 14px; color: var(--text); }}

    .wheel-area {{ position: relative; width: 340px; height: 340px; margin: 0 auto 14px; max-width: 72vw; max-height: 72vw; }}
    canvas#wheelCanvas {{ width: 100%; height: 100%; display: block; }}
    .pointer {{
      position: absolute; top: -12px; left: 50%; transform: translateX(-50%);
      width: 0; height: 0; border-left: 16px solid transparent; border-right: 16px solid transparent;
      border-top: 30px solid var(--accent); filter: drop-shadow(0 2px 6px rgba(0,0,0,0.7));
      transition: transform 0.05s;
    }}
    .pointer.kick {{ transform: translateX(-50%) rotate(-10deg); }}
    .rich-outer-rim {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: contain; pointer-events: none; z-index: 3; display: none; }}
    .rich-center-cap {{ position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 22%; height: auto; pointer-events: none; z-index: 4; display: none; filter: drop-shadow(0 4px 10px rgba(0,0,0,0.65)); }}
    .rich-pointer {{ position: absolute; top: -4%; left: 50%; transform: translateX(-50%); height: 22%; width: auto; pointer-events: none; z-index: 6; display: none; filter: drop-shadow(0 4px 8px rgba(0,0,0,0.75)); transition: transform 0.06s ease; }}
    .rich-pointer.kick {{ transform: translateX(-50%) rotate(-12deg); }}
    .rich-spin-btn {{ background: transparent; border: none; padding: 0; cursor: pointer; display: none; align-items: center; justify-content: center; transition: transform 0.14s ease; }}
    .rich-spin-btn img {{ height: 90px; width: auto; display: block; filter: drop-shadow(0 8px 18px rgba(0,0,0,0.55)); }}
    .rich-spin-btn:hover {{ transform: scale(1.06); }}
    .rich-spin-btn:disabled {{ opacity: 0.55; cursor: not-allowed; transform: none; }}
    .rich-corner {{ position: absolute; width: 50px; height: 50px; pointer-events: none; z-index: 2; display: none; opacity: 0.92; }}
    .rich-corner.c-tl {{ top: 8px; left: 8px; }}
    .rich-corner.c-tr {{ top: 8px; right: 8px; transform: scaleX(-1); }}
    .rich-corner.c-bl {{ bottom: 8px; left: 8px; transform: scaleY(-1); }}
    .rich-corner.c-br {{ bottom: 8px; right: 8px; transform: scale(-1, -1); }}
    .rich-banner-img {{ width: min(260px, 72%); height: auto; display: none; filter: drop-shadow(0 6px 16px rgba(0,0,0,0.7)); }}
    .skin-pills {{ display: flex; flex-wrap: wrap; gap: 6px; justify-content: center; margin-top: 10px; }}
    .skin-pill {{ background: var(--card); color: var(--text); border: 1.5px solid var(--border); border-radius: 999px; padding: 4px 11px; font-size: 0.72rem; font-weight: 900; cursor: pointer; }}
    .skin-pill.active {{ background: var(--accent); color: #fff; border-color: #fde047; }}

    .slot-box, .gacha-box {{
      display: none; min-height: 220px; border-radius: 18px; background: var(--card);
      border: 2px solid var(--accent2); padding: 28px 18px; margin-bottom: 14px;
      flex-direction: column; align-items: center; justify-content: center; gap: 12px;
    }}
    .slot-text {{
      font-size: 1.85rem; font-weight: 900; color: #fde047; padding: 14px 20px;
      background: rgba(0,0,0,0.45); border: 2px solid var(--accent); border-radius: 14px; width: 100%;
    }}
    .gacha-orb {{
      width: 112px; height: 112px; border-radius: 50%; cursor: pointer;
      background: radial-gradient(circle at 32% 30%, #fff 0%, var(--accent) 45%, var(--accent2) 100%);
      border: 4px solid #fde047; box-shadow: 0 0 28px var(--accent);
      display: flex; align-items: center; justify-content: center; font-size: 2.2rem;
    }}
    .gacha-orb.shaking {{ animation: gShake 0.16s infinite alternate; }}
    @keyframes gShake {{ from {{ transform: translate(-4px, -2px) rotate(-6deg); }} to {{ transform: translate(4px, 2px) rotate(6deg); }} }}

    .spin-btn {{
      background: linear-gradient(90deg, var(--accent), var(--accent2)); color: #fff;
      border: none; border-radius: 14px; padding: 12px 30px; font-size: 1.05rem; font-weight: 900;
      cursor: pointer; box-shadow: 0 8px 20px rgba(0,0,0,0.4);
    }}
    .spin-btn:disabled {{ opacity: 0.5; cursor: not-allowed; }}
    .hint-key {{ font-size: 0.76rem; color: var(--muted); margin-top: 8px; }}
    body.stream-mode .spin-btn, body.stream-mode .hint-key {{ opacity: 0.12; }}

    .winner-overlay {{
      display: none; position: absolute; inset: 14px; border-radius: 20px; z-index: 30;
      background: rgba(9, 13, 24, 0.94); border: 3px solid #fde047;
      flex-direction: column; align-items: center; justify-content: center; padding: 20px; gap: 12px;
    }}
    .winner-overlay.show {{ display: flex; }}
    .win-tag {{ background: #ec4899; color: #fff; font-size: 0.8rem; font-weight: 900; padding: 4px 14px; border-radius: 999px; }}
    .win-name {{ font-size: 1.85rem; font-weight: 900; color: #fde047; word-break: break-word; }}

    .drawer {{
      position: fixed; top: {'44px' if is_demo else '0'}; right: 0; bottom: 0; width: 380px; max-width: 94vw;
      background: rgba(9, 13, 24, 0.97); border-left: 2px solid var(--border);
      padding: 18px 16px 32px; overflow-y: auto; z-index: 75;
      transform: translateX(105%); transition: transform 0.25s ease; color: #f8fafc;
    }}
    .drawer.open {{ transform: translateX(0); }}
    .drawer h2 {{ font-size: 1.05rem; color: #fde047; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }}
    .field {{ margin-bottom: 12px; }}
    .field label {{ display: block; font-size: 0.76rem; color: #cbd5e1; font-weight: 800; margin-bottom: 4px; }}
    .field input[type="text"], .field select, .field textarea {{
      width: 100%; background: #0f172a; color: #fff; border: 1px solid #334155;
      border-radius: 8px; padding: 7px 9px; font-size: 0.84rem; font-family: inherit;
    }}
    .field textarea {{ min-height: 112px; resize: vertical; line-height: 1.45; }}
    .check-row {{ display: flex; align-items: center; gap: 8px; font-size: 0.8rem; margin: 8px 0; }}
    .btn-save, .btn-sub {{
      width: 100%; padding: 9px; border-radius: 10px; border: none; font-weight: 900; cursor: pointer; margin-top: 6px;
    }}
    .btn-save {{ background: linear-gradient(90deg, #10b981, #06b6d4); color: #052e16; }}
    .btn-sub {{ background: #1e293b; color: #e2e8f0; border: 1px solid #475569; }}
    .upsell-box {{
      background: rgba(250,204,21,0.1); border: 1px solid #fde047; border-radius: 10px;
      padding: 10px 12px; font-size: 0.78rem; color: #e2e8f0; line-height: 1.5; margin-top: 8px;
    }}
    @media (max-width: 900px) {{
      body.drawer-open .stage-wrap, body.drawer-open .toolbar {{ padding-right: 20px; right: 12px; }}
    }}
  </style>
</head>
<body>
  <canvas id="confettiCanvas"></canvas>
  {top_bar}
  <div class="toolbar">
    <button class="tool-btn" id="btnStreamMode">👁 Stream Mode (H)</button>
    <button class="tool-btn" id="btnDrawer">⚙ Settings</button>
  </div>

  <div class="stage-wrap">
    <div class="widget-box">
      <img class="rich-corner c-tl" id="rcTL" alt="" />
      <img class="rich-corner c-tr" id="rcTR" alt="" />
      <img class="rich-corner c-bl" id="rcBL" alt="" />
      <img class="rich-corner c-br" id="rcBR" alt="" />
      <div class="w-title" id="wheelTitle">🎯 Subathon Challenge Wheel</div>
      <div class="wheel-area" id="wheelArea">
        <canvas id="wheelCanvas" width="380" height="380"></canvas>
        <div class="pointer" id="pointerArrow"></div>
        <img class="rich-outer-rim" id="richOuterRim" alt="" />
        <img class="rich-center-cap" id="richCenterCap" alt="" />
        <img class="rich-pointer" id="richPointer" alt="" />
      </div>
      <div class="slot-box" id="slotBox">
        <div id="slotSub" style="font-size:0.86rem;color:var(--muted);font-weight:800;">Ready to Roll</div>
        <div class="slot-text" id="slotText">???</div>
      </div>
      <div class="gacha-box" id="gachaBox">
        <div class="gacha-orb" id="gachaOrb">🔮</div>
        <div id="gachaCaption" style="font-size:0.9rem;color:var(--muted);font-weight:800;">Click Capsule or Press Space!</div>
      </div>

      <button class="spin-btn" id="btnSpin">🎡 SPIN NOW! (Space)</button>
      <button class="rich-spin-btn" id="btnRichSpin" title="Spin Now (Space)"><img id="richSpinImg" alt="SPIN" /></button>
      {''.join(['<div class="skin-pills"><button type="button" class="skin-pill" data-skin="gothic_roulette">💀 Gothic Death (AAA)</button><button type="button" class="skin-pill" data-skin="kawaii_crystal">💎 Kawaii Crystal (AAA)</button><button type="button" class="skin-pill" data-skin="neon_cyber">⚡ Neon Cyber</button></div>']) if is_demo else ''}
      <div class="hint-key">Press <strong>Space</strong> to spin • Press <strong>H</strong> to toggle clean Stream Mode</div>

      <div class="winner-overlay" id="winnerOverlay">
        <img class="rich-banner-img" id="richBannerImg" alt="WINNER" />
        <span class="win-tag" id="winTag">🎉 WINNER SELECTED</span>
        <div class="win-name" id="winName">Result</div>
        <button class="spin-btn" id="btnCloseWin" style="padding:9px 22px;font-size:0.9rem;">OK / Spin Again</button>
      </div>
    </div>
  </div>

  <aside class="drawer" id="drawer">
    <h2><span>⚙ StreamWheel Settings</span><button class="tool-btn" id="btnCloseDrawer" style="padding:4px 9px;">✕</button></h2>
    <div class="field"><label>Overlay Title</label><input type="text" id="inpTitle" /></div>
    <div class="field"><label>Animation Mode</label><select id="selMode"><option value="wheel">🎡 Spinning Wheel</option>{extra_modes}</select></div>
    <div class="field"><label>Design Theme</label><select id="selTheme"></select></div>
    <div class="field"><label>Items (1 per line, add <code>,weight</code> for odds • {'Unlimited' if is_pro else 'Max 6 in FREE'})</label><textarea id="txtItems"></textarea></div>
    {pro_only_cfg}
    <div class="field" style="margin-top:10px;"><label>SFX Volume (<span id="volLbl">50%</span>)</label><input type="range" id="inpVol" min="0" max="100" value="50" style="width:100%;" /></div>
    <button class="btn-save" id="btnSave">💾 Save &amp; Apply</button>
  </aside>

  <script>
    {SHARED_SE_JS}
    const IS_PRO = {'true' if is_pro else 'false'};
    const IS_DEMO = {'true' if is_demo else 'false'};
    const MAX_ITEMS = {max_items};
    const THEMES = {themes_json};
    const RICH_SKINS = {rich_skins_json};
    const PRESETS = {json.dumps(presets, ensure_ascii=False)};
    const STORAGE_KEY = IS_DEMO ? 'streamtools_wheel_en_demo_v2_rich' : 'streamtools_wheel_en_v1_{edition}';
    const sfx = new StreamSoundFX();

    let state = {{
      title: '🎯 Subathon Challenge Wheel',
      mode: 'wheel',
      theme: (IS_DEMO && RICH_SKINS.gothic_roulette) ? 'gothic_roulette' : 'neon_cyber',
      rawText: PRESETS['Subathon Wheel'],
      noRepeat: false,
      removed: [],
      volume: 50,
      rotation: 0,
      spinning: false,
    }};

    function loadState() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) Object.assign(state, JSON.parse(raw));
        state.spinning = false;
        if (!THEMES[state.theme]) state.theme = 'neon_cyber';
        if (!IS_PRO) state.mode = 'wheel';
      }} catch (e) {{}}
    }}
    function saveState() {{ try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }} catch (e) {{}} }}

    function parseItems() {{
      const lines = (state.rawText || '').split(/\\r?\\n/).map(s => s.trim()).filter(Boolean).slice(0, MAX_ITEMS);
      const out = [];
      for (const line of lines) {{
        const parts = line.split(',');
        const name = parts[0].trim();
        const w = parts.length > 1 ? Math.max(1, Number(parts[parts.length - 1]) || 1) : 1;
        if (!name) continue;
        if (IS_PRO && state.noRepeat && state.removed.includes(name)) continue;
        out.push({{ name, weight: IS_PRO ? w : 1 }});
      }}
      return out.length ? out : [{{ name: 'Add Items in Settings', weight: 1 }}];
    }}

    function pickWeighted(items) {{
      const total = items.reduce((a, b) => a + b.weight, 0);
      let r = Math.random() * total;
      for (let i = 0; i < items.length; i++) {{
        r -= items[i].weight;
        if (r <= 0) return {{ item: items[i], index: i }};
      }}
      return {{ item: items[items.length - 1], index: items.length - 1 }};
    }}

    function applyTheme() {{
      const t = THEMES[state.theme] || THEMES.neon_cyber;
      const r = document.documentElement.style;
      r.setProperty('--bg', t.bg); r.setProperty('--card', t.card);
      r.setProperty('--border', t.border); r.setProperty('--accent', t.accent);
      r.setProperty('--accent2', t.accent2); r.setProperty('--text', t.text);
      r.setProperty('--muted', t.muted); r.setProperty('--glow', t.glow);
      document.getElementById('wheelTitle').textContent = state.title;
      document.getElementById('wheelArea').style.display = state.mode === 'wheel' ? 'block' : 'none';
      document.getElementById('slotBox').style.display = state.mode === 'slot' ? 'flex' : 'none';
      document.getElementById('gachaBox').style.display = state.mode === 'gacha' ? 'flex' : 'none';

      const skin = (IS_PRO && t.richSkin && RICH_SKINS[t.richSkin]) ? RICH_SKINS[t.richSkin] : null;
      const rimEl = document.getElementById('richOuterRim');
      const capEl = document.getElementById('richCenterCap');
      const rPtrEl = document.getElementById('richPointer');
      const cPtrEl = document.getElementById('pointerArrow');
      const btnFlat = document.getElementById('btnSpin');
      const btnRich = document.getElementById('btnRichSpin');
      const rSpinImg = document.getElementById('richSpinImg');
      const rBanner = document.getElementById('richBannerImg');
      const winTag = document.getElementById('winTag');

      if (skin && skin.outer_rim) {{ rimEl.src = skin.outer_rim; rimEl.style.display = 'block'; }} else {{ rimEl.style.display = 'none'; }}
      if (skin && skin.center_cap) {{ capEl.src = skin.center_cap; capEl.style.display = 'block'; }} else {{ capEl.style.display = 'none'; }}
      if (skin && skin.pointer) {{ rPtrEl.src = skin.pointer; rPtrEl.style.display = 'block'; cPtrEl.style.display = 'none'; }} else {{ rPtrEl.style.display = 'none'; cPtrEl.style.display = 'block'; }}
      if (skin && skin.spin_btn) {{ rSpinImg.src = skin.spin_btn; btnRich.style.display = 'inline-flex'; btnFlat.style.display = 'none'; }} else {{ btnRich.style.display = 'none'; btnFlat.style.display = 'inline-block'; }}
      if (skin && skin.banner_jackpot) {{ rBanner.src = skin.banner_jackpot; rBanner.style.display = 'block'; winTag.style.display = 'none'; }} else {{ rBanner.style.display = 'none'; winTag.style.display = 'inline-block'; }}
      ['rcTL', 'rcTR', 'rcBL', 'rcBR'].forEach(cid => {{
        const el = document.getElementById(cid);
        if (skin && skin.corner_tl) {{ el.src = skin.corner_tl; el.style.display = 'block'; }} else {{ el.style.display = 'none'; }}
      }});
      document.querySelectorAll('.skin-pill').forEach(p => p.classList.toggle('active', p.dataset.skin === state.theme));
      drawWheel();
    }}

    function drawWheel() {{
      const cv = document.getElementById('wheelCanvas');
      const ctx = cv.getContext('2d');
      const t = THEMES[state.theme] || THEMES.neon_cyber;
      const skin = (IS_PRO && t.richSkin && RICH_SKINS[t.richSkin]) ? RICH_SKINS[t.richSkin] : null;
      const W = cv.width, H = cv.height, cx = W / 2, cy = H / 2;
      const rad = skin ? Math.round(cx * ((skin.innerRatio || 0.74) + 0.02)) : (W / 2 - 14);
      ctx.clearRect(0, 0, W, H);
      const items = parseItems();
      const totalW = items.reduce((a, b) => a + b.weight, 0);
      let ang = state.rotation - Math.PI / 2;

      items.forEach((it, idx) => {{
        const slice = (it.weight / totalW) * Math.PI * 2;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.arc(cx, cy, rad, ang, ang + slice);
        ctx.closePath();
        ctx.fillStyle = t.wheel[idx % t.wheel.length];
        ctx.fill();
        ctx.lineWidth = 3;
        ctx.strokeStyle = '#ffffff';
        ctx.stroke();

        ctx.save();
        ctx.translate(cx, cy);
        ctx.rotate(ang + slice / 2);
        ctx.textAlign = 'right';
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 14px sans-serif';
        ctx.shadowColor = 'rgba(0,0,0,0.8)';
        ctx.shadowBlur = 4;
        const lbl = it.name.length > 14 ? it.name.slice(0, 13) + '…' : it.name;
        ctx.fillText(lbl, rad - 12, 5, Math.max(40, rad * 0.54));
        ctx.restore();
        ang += slice;
      }});

      if (!skin || !skin.center_cap) {{
        ctx.beginPath();
        ctx.arc(cx, cy, 34, 0, Math.PI * 2);
        ctx.fillStyle = '#0f172a';
        ctx.fill();
        ctx.lineWidth = 4;
        ctx.strokeStyle = '#fde047';
        ctx.stroke();
        ctx.fillStyle = '#fde047';
        ctx.font = '900 15px sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('GO', cx, cy);
      }}
    }}

    function finishSpin(name) {{
      state.spinning = false;
      document.getElementById('btnSpin').disabled = false;
      document.getElementById('btnRichSpin').disabled = false;
      document.getElementById('winName').textContent = name;
      document.getElementById('winnerOverlay').classList.add('show');
      sfx.fanfare();
      launchConfetti(document.getElementById('confettiCanvas'));
      if (IS_PRO && state.noRepeat && !state.removed.includes(name)) state.removed.push(name);
      saveState();
    }}

    function runSpin() {{
      if (state.spinning) return;
      const items = parseItems();
      if (!items.length) return;
      if (window.boothTrack) window.boothTrack('play', 'en-wheel-' + state.mode);
      state.spinning = true;
      document.getElementById('btnSpin').disabled = true;
      document.getElementById('btnRichSpin').disabled = true;
      document.getElementById('winnerOverlay').classList.remove('show');
      sfx.volume = state.volume / 100;

      if (state.mode === 'wheel') {{
        const totalW = items.reduce((a, b) => a + b.weight, 0);
        const picked = pickWeighted(items);
        let acc = 0;
        for (let i = 0; i < picked.index; i++) acc += items[i].weight;
        const midFrac = (acc + picked.item.weight * (0.25 + Math.random() * 0.5)) / totalW;
        const targetAngle = (1 - midFrac) * Math.PI * 2;
        const startRot = state.rotation;
        const finalRot = startRot + 7 * Math.PI * 2 + ((targetAngle - (startRot % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2));
        const dur = 4000;
        const t0 = performance.now();
        let lastSec = -1;
        const ptr = document.getElementById('pointerArrow');
        const rPtr = document.getElementById('richPointer');
        function anim(now) {{
          const p = Math.min(1, (now - t0) / dur);
          const ease = 1 - Math.pow(1 - p, 3.5);
          state.rotation = startRot + (finalRot - startRot) * ease;
          drawWheel();
          const norm = ((Math.PI * 2 - (state.rotation % (Math.PI * 2))) + Math.PI * 2) % (Math.PI * 2);
          const sec = Math.floor((norm / (Math.PI * 2)) * items.length);
          if (sec !== lastSec) {{
            lastSec = sec;
            sfx.tick(540 + (1 - p) * 260);
            ptr.classList.add('kick');
            rPtr.classList.add('kick');
            setTimeout(() => {{ ptr.classList.remove('kick'); rPtr.classList.remove('kick'); }}, 55);
          }}
          if (p < 1) requestAnimationFrame(anim);
          else finishSpin(picked.item.name);
        }}
        requestAnimationFrame(anim);
      }} else if (state.mode === 'slot') {{
        const picked = pickWeighted(items);
        const slotEl = document.getElementById('slotText');
        document.getElementById('slotSub').textContent = '🎰 Rolling...';
        let steps = 0;
        function next() {{
          slotEl.textContent = steps === 26 ? picked.item.name : items[steps % items.length].name;
          sfx.tick(480 + steps * 15);
          steps++;
          if (steps <= 26) setTimeout(next, 45 + Math.pow(steps / 26, 2.4) * 220);
          else {{ document.getElementById('slotSub').textContent = '✨ Locked In!'; finishSpin(picked.item.name); }}
        }}
        next();
      }} else {{
        const picked = pickWeighted(items);
        const orb = document.getElementById('gachaOrb');
        orb.classList.add('shaking');
        document.getElementById('gachaCaption').textContent = '🔮 Opening Capsule...';
        let c = 0;
        const iv = setInterval(() => {{
          sfx.tick(560 + c * 40);
          c++;
          if (c >= 10) {{ clearInterval(iv); orb.classList.remove('shaking'); finishSpin(picked.item.name); }}
        }}, 160);
      }}
    }}

    loadState();
    const selTheme = document.getElementById('selTheme');
    selTheme.innerHTML = Object.entries(THEMES).map(([k, v]) => `<option value="${{k}}">${{v.name}}</option>`).join('');
    selTheme.value = state.theme;
    document.getElementById('inpTitle').value = state.title;
    document.getElementById('selMode').value = state.mode;
    document.getElementById('txtItems').value = state.rawText;
    document.getElementById('inpVol').value = state.volume;
    document.getElementById('volLbl').textContent = state.volume + '%';
    const chkNR = document.getElementById('chkNoRepeat');
    if (chkNR) chkNR.checked = !!state.noRepeat;
    const selPreset = document.getElementById('selPreset');
    if (selPreset) {{
      selPreset.innerHTML = '<option value="">-- Choose Preset --</option>' + Object.keys(PRESETS).map(k => `<option value="${{k}}">${{k}}</option>`).join('');
      selPreset.onchange = () => {{
        if (PRESETS[selPreset.value]) {{
          document.getElementById('txtItems').value = PRESETS[selPreset.value];
          document.getElementById('inpTitle').value = '🎯 ' + selPreset.value;
        }}
      }};
    }}
    const btnRes = document.getElementById('btnRestore');
    if (btnRes) btnRes.onclick = () => {{ state.removed = []; saveState(); drawWheel(); sfx.click(); }};

    document.getElementById('btnSave').onclick = () => {{
      state.title = document.getElementById('inpTitle').value.trim() || state.title;
      state.mode = document.getElementById('selMode').value;
      state.theme = selTheme.value;
      state.rawText = document.getElementById('txtItems').value;
      state.volume = Number(document.getElementById('inpVol').value);
      if (chkNR) state.noRepeat = chkNR.checked;
      saveState(); applyTheme(); sfx.click();
    }};
    document.getElementById('inpVol').oninput = e => {{ state.volume = Number(e.target.value); document.getElementById('volLbl').textContent = state.volume + '%'; saveState(); }};
    document.getElementById('btnSpin').onclick = runSpin;
    document.getElementById('btnRichSpin').onclick = runSpin;
    document.querySelectorAll('.skin-pill').forEach(pill => {{
      pill.onclick = () => {{
        const sk = pill.dataset.skin;
        if (!THEMES[sk]) return;
        state.theme = sk;
        selTheme.value = sk;
        saveState();
        applyTheme();
        sfx.click();
        if (window.boothTrack) window.boothTrack('play', 'en-wheel-skin-' + sk);
      }};
    }});
    document.getElementById('gachaOrb').onclick = runSpin;
    document.getElementById('btnCloseWin').onclick = () => {{ document.getElementById('winnerOverlay').classList.remove('show'); drawWheel(); }};
    document.getElementById('btnDrawer').onclick = () => {{ const o = document.getElementById('drawer').classList.toggle('open'); document.body.classList.toggle('drawer-open', o); }};
    document.getElementById('btnCloseDrawer').onclick = () => {{ document.getElementById('drawer').classList.remove('open'); document.body.classList.remove('drawer-open'); }};
    document.getElementById('btnStreamMode').onclick = () => {{ document.body.classList.toggle('stream-mode'); document.getElementById('drawer').classList.remove('open'); document.body.classList.remove('drawer-open'); }};
    window.addEventListener('keydown', e => {{
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
      if (e.code === 'Space') {{ e.preventDefault(); runSpin(); }}
      if (e.key === 'h' || e.key === 'H') document.body.classList.toggle('stream-mode');
    }});
    applyTheme();
  </script>
  {tracking_html}
</body>
</html>
"""


def build_stream_counter_en_html(edition: str, buy_url: str) -> str:
    is_pro = edition in ("pro", "demo")
    is_demo = edition == "demo"
    themes_json = get_themes_json_en(is_pro)
    badge = "LIVE DEMO (Full PRO)" if is_demo else ("PRO Edition" if is_pro else "FREE Edition")
    tracking_html = cf_demo_tracking_js("en-demo-counter") if is_demo else ""
    body_bg = "radial-gradient(circle at 20% 15%, #1e293b 0%, #090d16 70%)" if is_demo else "transparent"

    top_bar = ""
    if is_demo:
        top_bar = f"""
  <div class="demo-bar">
    <span>📊 <strong>StreamCounter &amp; Board PRO Live Demo</strong> — Switch between Death Counter, Win/Streak Board, Viewer Queue &amp; Pomodoro Timer!</span>
    <div class="demo-actions">
      <a href="../../index.html" class="demo-btn">← All Widgets</a>
      <a href="{buy_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('stripe-click','en-demo-counter')" class="demo-btn primary">💳 Buy PRO ($9) &raquo;</a>
    </div>
  </div>"""
    elif not is_pro:
        top_bar = f"""
  <div class="free-pill">
    <span>FREE Edition (Death Counter + Clock • 2 Themes)</span>
    <a href="{buy_url}" target="_blank" rel="noopener noreferrer">Upgrade to PRO ($9: Win/Streak + Viewer Queue + 8 Themes) &raquo;</a>
  </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StreamCounter &amp; Board {badge} — 4-in-1 OBS Overlay</title>
  <style>
    :root {{
      --bg: rgba(10, 14, 28, 0.90); --card: rgba(16, 24, 46, 0.94); --border: #00f0ff;
      --accent: #ff2a85; --accent2: #00f0ff; --text: #f8fafc; --muted: #94a3b8;
      --glow: 0 0 24px rgba(0, 240, 255, 0.35);
      --font: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 100%; height: 100%; overflow: hidden; font-family: var(--font);
      color: var(--text); background: {body_bg}; user-select: none;
    }}
    canvas#confettiCanvas {{ position: fixed; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 90; }}
    .demo-bar {{
      position: fixed; top: 0; left: 0; right: 0; z-index: 85;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
      padding: 8px 16px; background: rgba(6, 9, 17, 0.95); border-bottom: 2px solid #fde047; font-size: 0.8rem;
    }}
    .demo-actions {{ display: flex; gap: 8px; }}
    .demo-btn {{ text-decoration: none; color: #e2e8f0; background: #1e293b; border: 1px solid #475569; padding: 5px 12px; border-radius: 999px; font-weight: 800; font-size: 0.76rem; }}
    .demo-btn.primary {{ background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; border: none; }}
    .free-pill {{
      position: fixed; bottom: 8px; left: 10px; z-index: 40; background: rgba(15,23,42,0.88);
      border: 1px solid rgba(250,204,21,0.5); border-radius: 999px; padding: 4px 12px; font-size: 0.72rem; display: flex; gap: 8px;
    }}
    .free-pill a {{ color: #fde047; font-weight: 800; text-decoration: none; }}
    body.stream-mode .free-pill {{ opacity: 0; pointer-events: none; }}

    .toolbar {{
      position: fixed; top: {'52px' if is_demo else '12px'}; right: 12px; z-index: 80;
      display: flex; gap: 6px; transition: opacity 0.25s, right 0.25s ease;
    }}
    body.drawer-open .toolbar {{ right: 396px; }}
    body.stream-mode .toolbar {{ opacity: 0.08; }}
    body.stream-mode .toolbar:hover {{ opacity: 1; }}
    .tool-btn {{
      background: rgba(15, 23, 42, 0.92); color: #f8fafc; border: 1.5px solid var(--border);
      border-radius: 10px; padding: 6px 12px; font-size: 0.78rem; font-weight: 800; cursor: pointer;
    }}
    .stage-wrap {{
      width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
      padding: {'66px 20px 20px' if is_demo else '20px'}; transition: padding-right 0.25s ease;
    }}
    body.drawer-open .stage-wrap {{ padding-right: 396px; }}
    .card {{
      width: min(560px, 100%); background: var(--bg); border: 3px solid var(--border);
      border-radius: 24px; padding: 22px 24px; box-shadow: var(--glow), 0 18px 46px rgba(0,0,0,0.55);
    }}
    .mode-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin-bottom: 16px; }}
    body.stream-mode .mode-row {{ display: none; }}
    .m-pill {{
      background: var(--card); border: 1.5px solid rgba(255,255,255,0.18); color: var(--muted);
      border-radius: 10px; padding: 7px 4px; font-size: 0.74rem; font-weight: 900; cursor: pointer; text-align: center;
    }}
    .m-pill.active {{ background: var(--accent); color: #fff; border-color: #fde047; }}
    .m-pill.locked {{ opacity: 0.45; cursor: not-allowed; }}

    .head-lbl {{ font-size: 0.84rem; font-weight: 900; color: var(--accent2); letter-spacing: 0.05em; text-transform: uppercase; }}
    .big-num {{ font-size: 3.1rem; font-weight: 900; font-variant-numeric: tabular-nums; margin: 6px 0 12px; }}
    .track {{ height: 20px; border-radius: 999px; background: rgba(0,0,0,0.4); border: 1.5px solid var(--border); overflow: hidden; margin-bottom: 14px; }}
    .fill {{ height: 100%; width: 0%; background: linear-gradient(90deg, var(--accent2), var(--accent)); transition: width 0.3s ease; }}
    .btn-row {{ display: flex; gap: 8px; flex-wrap: wrap; }}
    body.stream-mode .btn-row {{ opacity: 0; pointer-events: none; }}
    .c-btn {{
      flex: 1; min-width: 90px; background: var(--card); color: var(--text); border: 1.5px solid var(--border);
      border-radius: 11px; padding: 9px 10px; font-size: 0.85rem; font-weight: 900; cursor: pointer;
    }}
    .c-btn.primary {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
    .vs-stats {{ display: flex; gap: 10px; margin-bottom: 12px; }}
    .stat-pill {{ flex: 1; background: var(--card); border: 1.5px solid rgba(255,255,255,0.18); border-radius: 12px; padding: 8px 12px; font-weight: 900; text-align: center; }}
    .q-cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin: 10px 0 12px; }}
    .q-col h4 {{ font-size: 0.78rem; color: var(--accent2); margin-bottom: 6px; }}
    .q-item {{ background: var(--card); border: 1px solid rgba(255,255,255,0.15); border-radius: 8px; padding: 6px 9px; font-size: 0.84rem; font-weight: 800; margin-bottom: 5px; display: flex; justify-content: space-between; }}

    .drawer {{
      position: fixed; top: {'44px' if is_demo else '0'}; right: 0; bottom: 0; width: 380px; max-width: 94vw;
      background: rgba(9, 13, 24, 0.97); border-left: 2px solid var(--border);
      padding: 18px 16px 32px; overflow-y: auto; z-index: 75;
      transform: translateX(105%); transition: transform 0.25s ease; color: #f8fafc;
    }}
    .drawer.open {{ transform: translateX(0); }}
    .drawer h2 {{ font-size: 1.05rem; color: #fde047; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }}
    .field {{ margin-bottom: 12px; }}
    .field label {{ display: block; font-size: 0.76rem; color: #cbd5e1; font-weight: 800; margin-bottom: 4px; }}
    .field input, .field select {{ width: 100%; background: #0f172a; color: #fff; border: 1px solid #334155; border-radius: 8px; padding: 7px 9px; font-size: 0.84rem; }}
    .btn-save {{ width: 100%; padding: 9px; border-radius: 10px; border: none; font-weight: 900; background: linear-gradient(90deg, #10b981, #06b6d4); color: #052e16; cursor: pointer; margin-top: 8px; }}
    @media (max-width: 900px) {{
      body.drawer-open .stage-wrap, body.drawer-open .toolbar {{ padding-right: 20px; right: 12px; }}
    }}
  </style>
</head>
<body>
  <canvas id="confettiCanvas"></canvas>
  {top_bar}
  <div class="toolbar">
    <button class="tool-btn" id="btnStreamMode">👁 Stream Mode (H)</button>
    <button class="tool-btn" id="btnDrawer">⚙ Settings</button>
  </div>
  <div class="stage-wrap">
    <div class="card">
      <div class="mode-row">
        <button class="m-pill active" data-mode="death">💀 Deaths</button>
        <button class="m-pill {'' if is_pro else 'locked'}" data-mode="versus">⚔️ Win/Streak</button>
        <button class="m-pill {'' if is_pro else 'locked'}" data-mode="queue">🎮 Queue</button>
        <button class="m-pill" data-mode="timer">⏱️ Clock</button>
      </div>

      <div id="viewDeath">
        <div class="head-lbl" id="deathLabel">DEATH &amp; GOAL COUNTER</div>
        <div class="big-num" id="deathNum">0 / 50</div>
        <div class="track"><div class="fill" id="deathFill"></div></div>
        <div class="btn-row">
          <button class="c-btn primary" id="btnDPlus">+1 Death (↑)</button>
          <button class="c-btn" id="btnDMinus">-1 (↓)</button>
          <button class="c-btn" id="btnDReset">Reset</button>
        </div>
      </div>

      <div id="viewVersus" style="display:none;">
        <div class="head-lbl">RANKED WIN / LOSS &amp; STREAK</div>
        <div class="big-num" id="vsNum">WIN 0 - LOSE 0</div>
        <div class="vs-stats">
          <div class="stat-pill" id="vsRate">Win Rate: 0%</div>
          <div class="stat-pill" id="vsStreak" style="color:#fde047;">🔥 0 Streak</div>
        </div>
        <div class="btn-row">
          <button class="c-btn primary" id="btnWin">+1 WIN</button>
          <button class="c-btn" id="btnLose">+1 LOSS</button>
          <button class="c-btn" id="btnVsReset">Reset</button>
        </div>
      </div>

      <div id="viewQueue" style="display:none;">
        <div class="head-lbl">VIEWER PARTICIPATION QUEUE (AUTO-ROTATE)</div>
        <div class="q-cols">
          <div class="q-col"><h4>▶ Playing Now</h4><div id="qPlaying"></div></div>
          <div class="q-col"><h4>⏳ Up Next</h4><div id="qWaiting"></div></div>
        </div>
        <div class="btn-row">
          <input type="text" id="inpNewPlayer" placeholder="Viewer name + Enter" style="flex:2;min-width:140px;background:#0f172a;color:#fff;border:1px solid var(--border);border-radius:10px;padding:8px 10px;" />
          <button class="c-btn primary" id="btnNextTurn">Next Turn ↻</button>
        </div>
      </div>

      <div id="viewTimer" style="display:none;">
        <div class="head-lbl" id="timerTitle">POMODORO FOCUS TIMER</div>
        <div class="big-num" id="timerDisp">25:00</div>
        <div class="track"><div class="fill" id="timerFill"></div></div>
        <div class="btn-row">
          <button class="c-btn primary" id="btnTStart">▶ Start / Pause</button>
          <button class="c-btn" id="btnTSwitch">Switch 25m/5m</button>
          <button class="c-btn" id="btnTReset">Reset</button>
        </div>
      </div>
    </div>
  </div>

  <aside class="drawer" id="drawer">
    <h2><span>⚙ StreamCounter Settings</span><button class="tool-btn" id="btnCloseDrawer" style="padding:4px 9px;">✕</button></h2>
    <div class="field"><label>Design Theme</label><select id="selTheme"></select></div>
    <div class="field"><label>Counter Label</label><input type="text" id="inpDLabel" value="DEATH &amp; GOAL COUNTER" /></div>
    <div class="field"><label>Goal Target</label><input type="number" id="inpDGoal" min="1" max="9999" value="50" /></div>
    <div class="field"><label>Queue Party Slots</label><input type="number" id="inpSlots" min="1" max="8" value="2" /></div>
    <button class="btn-save" id="btnSave">💾 Save &amp; Apply</button>
  </aside>

  <script>
    {SHARED_SE_JS}
    const IS_PRO = {'true' if is_pro else 'false'};
    const THEMES = {themes_json};
    const STORAGE_KEY = 'streamtools_counter_en_v1_{edition}';
    const sfx = new StreamSoundFX();
    let state = {{
      mode: 'death', theme: 'neon_cyber', dLabel: 'DEATH & GOAL COUNTER', deaths: 12, dGoal: 50,
      wins: 8, losses: 2, streak: 4, bestStreak: 4,
      slots: 2, playing: [{{ name: 'Alex', games: 1 }}, {{ name: 'Maya', games: 1 }}],
      waiting: [{{ name: 'Kai', games: 0 }}, {{ name: 'Luna', games: 0 }}, {{ name: 'Noah', games: 0 }}],
      focusSec: 1500, breakSec: 300, isFocus: true, remSec: 1500, running: false
    }};
    let timerIv = null;

    function loadState() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) Object.assign(state, JSON.parse(raw));
        state.running = false;
        if (!THEMES[state.theme]) state.theme = 'neon_cyber';
        if (!IS_PRO && (state.mode === 'versus' || state.mode === 'queue')) state.mode = 'death';
      }} catch (e) {{}}
    }}
    function saveState() {{ try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }} catch (e) {{}} }}

    function applyTheme() {{
      const t = THEMES[state.theme] || THEMES.neon_cyber;
      const r = document.documentElement.style;
      r.setProperty('--bg', t.bg); r.setProperty('--card', t.card);
      r.setProperty('--border', t.border); r.setProperty('--accent', t.accent);
      r.setProperty('--accent2', t.accent2); r.setProperty('--text', t.text);
      r.setProperty('--muted', t.muted); r.setProperty('--glow', t.glow);
    }}

    function render() {{
      applyTheme();
      document.querySelectorAll('.m-pill').forEach(b => b.classList.toggle('active', b.dataset.mode === state.mode));
      document.getElementById('viewDeath').style.display = state.mode === 'death' ? 'block' : 'none';
      document.getElementById('viewVersus').style.display = state.mode === 'versus' ? 'block' : 'none';
      document.getElementById('viewQueue').style.display = state.mode === 'queue' ? 'block' : 'none';
      document.getElementById('viewTimer').style.display = state.mode === 'timer' ? 'block' : 'none';

      document.getElementById('deathLabel').textContent = state.dLabel;
      document.getElementById('deathNum').textContent = state.deaths + ' / ' + state.dGoal;
      document.getElementById('deathFill').style.width = Math.min(100, Math.round((state.deaths / Math.max(1, state.dGoal)) * 100)) + '%';

      const tot = state.wins + state.losses;
      const rate = tot > 0 ? Math.round((state.wins / tot) * 100) : 0;
      document.getElementById('vsNum').textContent = `WIN ${{state.wins}} - LOSE ${{state.losses}}`;
      document.getElementById('vsRate').textContent = `Win Rate: ${{rate}}%`;
      document.getElementById('vsStreak').textContent = `🔥 ${{state.streak}} Streak`;

      document.getElementById('qPlaying').innerHTML = state.playing.map(p => `<div class="q-item"><span>${{p.name}}</span><span style="color:var(--muted);">×${{p.games}}</span></div>`).join('') || '<div style="color:var(--muted);font-size:0.8rem;">Empty</div>';
      document.getElementById('qWaiting').innerHTML = state.waiting.map((p, i) => `<div class="q-item"><span>${{i + 1}}. ${{p.name}}</span><span style="color:var(--muted);">×${{p.games}}</span></div>`).join('') || '<div style="color:var(--muted);font-size:0.8rem;">Empty</div>';

      const m = String(Math.floor(state.remSec / 60)).padStart(2, '0');
      const s = String(state.remSec % 60).padStart(2, '0');
      document.getElementById('timerTitle').textContent = state.isFocus ? 'POMODORO FOCUS (25m)' : 'SHORT BREAK (5m)';
      document.getElementById('timerDisp').textContent = `${{m}}:${{s}}`;
      const baseSec = state.isFocus ? state.focusSec : state.breakSec;
      document.getElementById('timerFill').style.width = Math.round(((baseSec - state.remSec) / Math.max(1, baseSec)) * 100) + '%';
    }}

    function addDeath(delta) {{
      state.deaths = Math.max(0, state.deaths + delta);
      sfx.tick(delta > 0 ? 640 : 420);
      if (state.deaths >= state.dGoal && delta > 0) {{ sfx.fanfare(); launchConfetti(document.getElementById('confettiCanvas')); }}
      saveState(); render();
      if (window.boothTrack) window.boothTrack('play', 'en-counter-death');
    }}

    loadState();
    const selTheme = document.getElementById('selTheme');
    selTheme.innerHTML = Object.entries(THEMES).map(([k, v]) => `<option value="${{k}}">${{v.name}}</option>`).join('');
    selTheme.value = state.theme;
    document.getElementById('inpDLabel').value = state.dLabel;
    document.getElementById('inpDGoal').value = state.dGoal;
    document.getElementById('inpSlots').value = state.slots;

    document.querySelectorAll('.m-pill').forEach(btn => {{
      btn.onclick = () => {{
        const m = btn.dataset.mode;
        if (!IS_PRO && (m === 'versus' || m === 'queue')) {{ alert('Win/Streak & Viewer Queue modes are included in PRO ($9)!'); return; }}
        state.mode = m; saveState(); render();
        if (window.boothTrack) window.boothTrack('play', 'en-counter-mode-' + m);
      }};
    }});

    document.getElementById('btnDPlus').onclick = () => addDeath(1);
    document.getElementById('btnDMinus').onclick = () => addDeath(-1);
    document.getElementById('btnDReset').onclick = () => {{ state.deaths = 0; saveState(); render(); }};
    document.getElementById('btnWin').onclick = () => {{ state.wins++; state.streak++; sfx.tick(760); saveState(); render(); }};
    document.getElementById('btnLose').onclick = () => {{ state.losses++; state.streak = 0; sfx.tick(360); saveState(); render(); }};
    document.getElementById('btnVsReset').onclick = () => {{ state.wins = 0; state.losses = 0; state.streak = 0; saveState(); render(); }};

    document.getElementById('inpNewPlayer').onkeydown = e => {{
      if (e.key === 'Enter' && e.target.value.trim()) {{
        state.waiting.push({{ name: e.target.value.trim(), games: 0 }});
        e.target.value = ''; sfx.click(); saveState(); render();
      }}
    }};
    document.getElementById('btnNextTurn').onclick = () => {{
      if (state.playing.length) {{
        const done = state.playing.shift();
        state.waiting.push(done);
      }}
      while (state.playing.length < state.slots && state.waiting.length) {{
        const nxt = state.waiting.shift();
        nxt.games += 1;
        state.playing.push(nxt);
      }}
      sfx.chime(); saveState(); render();
      if (window.boothTrack) window.boothTrack('play', 'en-counter-queue');
    }};

    document.getElementById('btnTStart').onclick = () => {{
      state.running = !state.running;
      clearInterval(timerIv);
      if (state.running) {{
        timerIv = setInterval(() => {{
          if (state.remSec > 0) state.remSec--;
          else {{ state.isFocus = !state.isFocus; state.remSec = state.isFocus ? state.focusSec : state.breakSec; sfx.chime(); }}
          render();
        }}, 1000);
      }}
    }};
    document.getElementById('btnTSwitch').onclick = () => {{ state.isFocus = !state.isFocus; state.remSec = state.isFocus ? state.focusSec : state.breakSec; state.running = false; clearInterval(timerIv); render(); }};
    document.getElementById('btnTReset').onclick = () => {{ state.remSec = state.isFocus ? state.focusSec : state.breakSec; state.running = false; clearInterval(timerIv); render(); }};

    document.getElementById('btnSave').onclick = () => {{
      state.theme = selTheme.value;
      state.dLabel = document.getElementById('inpDLabel').value.trim() || state.dLabel;
      state.dGoal = Math.max(1, Number(document.getElementById('inpDGoal').value) || 50);
      state.slots = Math.max(1, Number(document.getElementById('inpSlots').value) || 2);
      saveState(); render(); sfx.click();
    }};
    document.getElementById('btnDrawer').onclick = () => {{ const o = document.getElementById('drawer').classList.toggle('open'); document.body.classList.toggle('drawer-open', o); }};
    document.getElementById('btnCloseDrawer').onclick = () => {{ document.getElementById('drawer').classList.remove('open'); document.body.classList.remove('drawer-open'); }};
    document.getElementById('btnStreamMode').onclick = () => {{ document.body.classList.toggle('stream-mode'); document.getElementById('drawer').classList.remove('open'); document.body.classList.remove('drawer-open'); }};
    window.addEventListener('keydown', e => {{
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
      if (e.key === 'ArrowUp' && state.mode === 'death') addDeath(1);
      if (e.key === 'ArrowDown' && state.mode === 'death') addDeath(-1);
      if (e.key === 'h' || e.key === 'H') document.body.classList.toggle('stream-mode');
    }});
    render();
  </script>
  {tracking_html}
</body>
</html>
"""


def build_stream_vote_en_html(edition: str, buy_url: str) -> str:
    is_pro = edition in ("pro", "demo")
    is_demo = edition == "demo"
    themes_json = get_themes_json_en(is_pro)
    badge = "LIVE DEMO (Full PRO)" if is_demo else ("PRO Edition" if is_pro else "FREE Edition")
    tracking_html = cf_demo_tracking_js("en-demo-vote") if is_demo else ""
    body_bg = "radial-gradient(circle at 20% 15%, #1e293b 0%, #090d16 70%)" if is_demo else "transparent"

    top_bar = ""
    if is_demo:
        top_bar = f"""
  <div class="demo-bar">
    <span>💬 <strong>StreamVote &amp; HypeGauge PRO Live Demo</strong> — Click "Simulate Live Chat" to preview real-time Polls, Hype Gauge &amp; VS Battles!</span>
    <div class="demo-actions">
      <a href="../../index.html" class="demo-btn">← All Widgets</a>
      <a href="{buy_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('stripe-click','en-demo-vote')" class="demo-btn primary">💳 Buy PRO ($12) &raquo;</a>
    </div>
  </div>"""
    elif not is_pro:
        top_bar = f"""
  <div class="free-pill">
    <span>FREE Edition (2-Option Live Poll • 2 Themes)</span>
    <a href="{buy_url}" target="_blank" rel="noopener noreferrer">Upgrade to PRO ($12: 4 Options + Hype Gauge + VS Battle + 8 Themes) &raquo;</a>
  </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StreamVote &amp; HypeGauge {badge} — OBS Chat Reactive Overlay</title>
  <style>
    :root {{
      --bg: rgba(10, 14, 28, 0.90); --card: rgba(16, 24, 46, 0.94); --border: #00f0ff;
      --accent: #ff2a85; --accent2: #00f0ff; --text: #f8fafc; --muted: #94a3b8;
      --glow: 0 0 24px rgba(0, 240, 255, 0.35);
      --font: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      width: 100%; height: 100%; overflow: hidden; font-family: var(--font);
      color: var(--text); background: {body_bg}; user-select: none;
    }}
    canvas#confettiCanvas {{ position: fixed; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 90; }}
    .demo-bar {{
      position: fixed; top: 0; left: 0; right: 0; z-index: 85;
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;
      padding: 8px 16px; background: rgba(6, 9, 17, 0.95); border-bottom: 2px solid #fde047; font-size: 0.8rem;
    }}
    .demo-actions {{ display: flex; gap: 8px; }}
    .demo-btn {{ text-decoration: none; color: #e2e8f0; background: #1e293b; border: 1px solid #475569; padding: 5px 12px; border-radius: 999px; font-weight: 800; font-size: 0.76rem; }}
    .demo-btn.primary {{ background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; border: none; }}
    .free-pill {{
      position: fixed; bottom: 8px; left: 10px; z-index: 40; background: rgba(15,23,42,0.88);
      border: 1px solid rgba(250,204,21,0.5); border-radius: 999px; padding: 4px 12px; font-size: 0.72rem; display: flex; gap: 8px;
    }}
    .free-pill a {{ color: #fde047; font-weight: 800; text-decoration: none; }}
    body.stream-mode .free-pill {{ opacity: 0; pointer-events: none; }}

    .toolbar {{
      position: fixed; top: {'52px' if is_demo else '12px'}; right: 12px; z-index: 80;
      display: flex; gap: 6px; transition: opacity 0.25s, right 0.25s ease;
    }}
    body.drawer-open .toolbar {{ right: 396px; }}
    body.stream-mode .toolbar {{ opacity: 0.08; }}
    body.stream-mode .toolbar:hover {{ opacity: 1; }}
    .tool-btn {{
      background: rgba(15, 23, 42, 0.92); color: #f8fafc; border: 1.5px solid var(--border);
      border-radius: 10px; padding: 6px 11px; font-size: 0.76rem; font-weight: 800; cursor: pointer;
    }}
    .tool-btn.sim {{ background: linear-gradient(90deg, #ec4899, #8b5cf6); border-color: #fde047; }}
    .stage-wrap {{
      width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
      padding: {'78px 20px 20px' if is_demo else '48px 20px 20px'}; transition: padding-right 0.25s ease;
    }}
    body.drawer-open .stage-wrap {{ padding-right: 396px; }}
    .widget-card {{
      width: min(650px, 100%); background: var(--bg); border: 3px solid var(--border);
      border-radius: 24px; padding: 22px 24px; box-shadow: var(--glow), 0 18px 44px rgba(0,0,0,0.52);
    }}
    .w-header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }}
    .w-badge {{ background: var(--accent); color: #fff; font-size: 0.74rem; font-weight: 900; padding: 4px 12px; border-radius: 999px; }}
    .w-meta {{ font-size: 0.82rem; font-weight: 900; color: var(--muted); }}
    .w-title {{ font-size: 1.38rem; font-weight: 900; margin-bottom: 14px; }}
    .poll-row {{
      position: relative; background: var(--card); border: 2px solid rgba(255,255,255,0.14);
      border-radius: 14px; overflow: hidden; padding: 11px 14px; cursor: pointer; margin-bottom: 10px;
    }}
    .poll-bar {{ position: absolute; left: 0; top: 0; bottom: 0; width: 0%; opacity: 0.36; transition: width 0.4s ease; }}
    .poll-content {{ position: relative; z-index: 2; display: flex; justify-content: space-between; align-items: center; }}
    .poll-key {{ display: inline-flex; width: 32px; height: 32px; align-items: center; justify-content: center; border-radius: 9px; font-weight: 900; margin-right: 10px; }}
    .hype-track {{ height: 34px; border-radius: 999px; background: rgba(0,0,0,0.42); border: 2px solid var(--border); overflow: hidden; margin: 10px 0 14px; }}
    .hype-fill {{ height: 100%; width: 0%; background: linear-gradient(90deg, var(--accent2), var(--accent), #fde047); transition: width 0.35s ease; }}
    .vs-bar-wrap {{ height: 38px; border-radius: 999px; overflow: hidden; display: flex; border: 2px solid var(--border); margin: 12px 0; }}
    .vs-left {{ height: 100%; width: 50%; background: linear-gradient(90deg, #ff2a85, #fb7185); transition: width 0.35s ease; }}
    .vs-right {{ height: 100%; flex: 1; background: linear-gradient(90deg, #38bdf8, #00c2ff); }}
    .w-footer {{ margin-top: 12px; padding-top: 10px; border-top: 1px dashed rgba(255,255,255,0.18); display: flex; justify-content: space-between; align-items: center; font-size: 0.8rem; color: var(--muted); }}
    .q-btn {{ background: rgba(255,255,255,0.1); color: var(--text); border: 1px solid rgba(255,255,255,0.22); border-radius: 8px; padding: 5px 10px; font-size: 0.76rem; font-weight: 800; cursor: pointer; }}
    body.stream-mode .q-btn {{ opacity: 0; pointer-events: none; }}

    .drawer {{
      position: fixed; top: {'44px' if is_demo else '0'}; right: 0; bottom: 0; width: 380px; max-width: 94vw;
      background: rgba(9, 13, 24, 0.97); border-left: 2px solid var(--border); padding: 18px 16px 32px; overflow-y: auto; z-index: 75;
      transform: translateX(105%); transition: transform 0.25s ease; color: #f8fafc;
    }}
    .drawer.open {{ transform: translateX(0); }}
    .drawer h2 {{ font-size: 1.05rem; color: #fde047; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }}
    .mode-pills {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-bottom: 12px; }}
    .mode-pill {{ background: #1e293b; color: #cbd5e1; border: 1.5px solid #334155; border-radius: 9px; padding: 8px 4px; font-size: 0.75rem; font-weight: 900; cursor: pointer; }}
    .mode-pill.active {{ background: #0284c7; color: #fff; border-color: #38bdf8; }}
    .mode-pill.locked {{ opacity: 0.45; cursor: not-allowed; }}
    .field {{ margin-bottom: 12px; }}
    .field label {{ display: block; font-size: 0.76rem; color: #cbd5e1; font-weight: 800; margin-bottom: 4px; }}
    .field input, .field select, .field textarea {{ width: 100%; background: #0f172a; color: #fff; border: 1px solid #334155; border-radius: 8px; padding: 7px 9px; font-size: 0.84rem; font-family: inherit; }}
    .btn-save {{ width: 100%; padding: 9px; border-radius: 10px; border: none; font-weight: 900; background: linear-gradient(90deg, #10b981, #06b6d4); color: #052e16; cursor: pointer; }}
    @media (max-width: 900px) {{ body.drawer-open .stage-wrap, body.drawer-open .toolbar {{ padding-right: 20px; right: 12px; }} }}
  </style>
</head>
<body>
  <canvas id="confettiCanvas"></canvas>
  {top_bar}
  <div class="toolbar">
    <button class="tool-btn sim" id="btnSimulate">🎬 Simulate Live Chat</button>
    <button class="tool-btn" id="btnStreamMode">👁 Stream Mode (H)</button>
    <button class="tool-btn" id="btnDrawer">⚙ Settings</button>
  </div>
  <div class="stage-wrap">
    <div class="widget-card">
      <div class="w-header">
        <span class="w-badge" id="modeBadge">💬 LIVE STREAM POLL</span>
        <span class="w-meta" id="totalStat">0 Votes</span>
      </div>
      <div class="w-title" id="wTitle">What should we play next? Type 1–4 in chat!</div>
      <div id="viewPoll"></div>
      <div id="viewHype" style="display:none;">
        <div style="display:flex;justify-content:space-between;align-items:baseline;">
          <div style="font-size:2.4rem;font-weight:900;color:var(--accent2);" id="hypePct">0%</div>
          <div id="hypeCnt" style="font-weight:800;color:var(--muted);">0 / 30 pt</div>
        </div>
        <div class="hype-track"><div class="hype-fill" id="hypeFill"></div></div>
        <div style="display:flex;gap:8px;">
          <button class="q-btn" id="btnHype1">+1 Hype Chat</button>
          <button class="q-btn" id="btnHype5">🎁 +5 SuperChat</button>
        </div>
      </div>
      <div id="viewVs" style="display:none;">
        <div style="display:flex;justify-content:space-between;font-weight:900;font-size:1.15rem;">
          <span style="color:#fb7185;" id="vsL">Team Cats 50%</span>
          <span style="color:#38bdf8;" id="vsR">50% Team Dogs</span>
        </div>
        <div class="vs-bar-wrap"><div class="vs-left" id="vsLBar"></div><div class="vs-right"></div></div>
        <div style="display:flex;gap:8px;">
          <button class="q-btn" id="btnVsL">+1 Left</button>
          <button class="q-btn" id="btnVsR">+1 Right</button>
        </div>
      </div>
      <div class="w-footer">
        <span id="liveToast">Waiting for votes (click any row or "Simulate Live Chat")</span>
        <div>
          <button class="q-btn" id="btnFinish">🏆 Finish</button>
          <button class="q-btn" id="btnReset">🔄 Reset</button>
        </div>
      </div>
    </div>
  </div>
  <aside class="drawer" id="drawer">
    <h2><span>⚙ StreamVote Settings</span><button class="tool-btn" id="btnCloseDrawer" style="padding:4px 9px;">✕</button></h2>
    <div class="mode-pills">
      <button class="mode-pill active" data-mode="poll">📊 Poll</button>
      <button class="mode-pill {'' if is_pro else 'locked'}" data-mode="hype">🔥 Hype</button>
      <button class="mode-pill {'' if is_pro else 'locked'}" data-mode="vs">⚔️ VS</button>
    </div>
    <div class="field"><label>Design Theme</label><select id="selTheme"></select></div>
    <div class="field"><label>Question / Heading</label><input type="text" id="inpTitle" /></div>
    <div class="field"><label>Options (Key,Label per line • {'Max 4' if is_pro else 'Max 2 in FREE'})</label><textarea id="inpItems" style="min-height:92px;"></textarea></div>
    <div class="field"><label>OneComme Local Port (OneSDK)</label><input type="number" id="inpPort" value="11180" /></div>
    <button class="btn-save" id="btnSave">💾 Save &amp; Apply</button>
  </aside>
  <script>
    {SHARED_SE_JS}
    const IS_PRO = {'true' if is_pro else 'false'};
    const THEMES = {themes_json};
    const STORAGE_KEY = 'streamtools_vote_en_v1_{edition}';
    const sfx = new StreamSoundFX();
    let state = {{
      mode: 'poll', theme: 'neon_cyber', title: 'What should we play next? Type 1–4 in chat!',
      items: IS_PRO ? [
        {{ key: '1', label: 'Horror Co-op 👻', votes: 0 }},
        {{ key: '2', label: 'Viewer Custom Lobby 🎮', votes: 0 }},
        {{ key: '3', label: 'Karaoke Requests 🎤', votes: 0 }},
        {{ key: '4', label: 'Just Chatting Q&A 💬', votes: 0 }},
      ] : [
        {{ key: '1', label: 'Horror Co-op 👻', votes: 0 }},
        {{ key: '2', label: 'Viewer Custom Lobby 🎮', votes: 0 }},
      ],
      hype: 0, hypeGoal: 30, vsLeft: 0, vsRight: 0, port: 11180
    }};
    let simIv = null, fevered = false;

    function loadState() {{
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) Object.assign(state, JSON.parse(raw));
        if (!THEMES[state.theme]) state.theme = 'neon_cyber';
        if (!IS_PRO) {{ state.mode = 'poll'; state.items = state.items.slice(0, 2); }}
      }} catch (e) {{}}
    }}
    function saveState() {{ try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }} catch (e) {{}} }}

    function applyTheme() {{
      const t = THEMES[state.theme] || THEMES.neon_cyber;
      const r = document.documentElement.style;
      r.setProperty('--bg', t.bg); r.setProperty('--card', t.card);
      r.setProperty('--border', t.border); r.setProperty('--accent', t.accent);
      r.setProperty('--accent2', t.accent2); r.setProperty('--text', t.text);
      r.setProperty('--muted', t.muted); r.setProperty('--glow', t.glow);
    }}

    function render() {{
      applyTheme();
      const pal = (THEMES[state.theme] || THEMES.neon_cyber).wheel;
      document.getElementById('wTitle').textContent = state.title;
      document.getElementById('viewPoll').style.display = state.mode === 'poll' ? 'block' : 'none';
      document.getElementById('viewHype').style.display = state.mode === 'hype' ? 'block' : 'none';
      document.getElementById('viewVs').style.display = state.mode === 'vs' ? 'block' : 'none';
      document.querySelectorAll('.mode-pill').forEach(b => b.classList.toggle('active', b.dataset.mode === state.mode));

      if (state.mode === 'poll') {{
        document.getElementById('modeBadge').textContent = '📊 LIVE STREAM POLL';
        const tot = state.items.reduce((a, b) => a + b.votes, 0);
        document.getElementById('totalStat').textContent = tot + ' Votes';
        const box = document.getElementById('viewPoll');
        box.innerHTML = '';
        state.items.forEach((it, idx) => {{
          const pct = tot > 0 ? Math.round((it.votes / tot) * 100) : 0;
          const col = pal[idx % pal.length];
          const row = document.createElement('div');
          row.className = 'poll-row';
          row.innerHTML = `<div class="poll-bar" style="width:${{pct}}%;background:${{col}};"></div><div class="poll-content"><div><span class="poll-key" style="background:${{col}};">${{it.key}}</span><strong>${{it.label}}</strong></div><div><strong>${{pct}}%</strong> <span style="font-size:0.78rem;color:var(--muted);">(${{it.votes}})</span></div></div>`;
          row.onclick = () => {{ it.votes++; sfx.tick(620 + idx * 80); saveState(); render(); }};
          box.appendChild(row);
        }});
      }} else if (state.mode === 'hype') {{
        document.getElementById('modeBadge').textContent = '🔥 STREAM HYPE GAUGE';
        const pct = Math.min(100, Math.round((state.hype / Math.max(1, state.hypeGoal)) * 100));
        document.getElementById('totalStat').textContent = state.hype + ' / ' + state.hypeGoal + ' pt';
        document.getElementById('hypePct').textContent = pct + '%';
        document.getElementById('hypeCnt').textContent = state.hype + ' / ' + state.hypeGoal + ' pt';
        document.getElementById('hypeFill').style.width = pct + '%';
      }} else {{
        document.getElementById('modeBadge').textContent = '⚔️ CHAT TUG-OF-WAR';
        const tot = state.vsLeft + state.vsRight;
        const lp = tot > 0 ? Math.round((state.vsLeft / tot) * 100) : 50;
        document.getElementById('totalStat').textContent = tot + ' Votes';
        document.getElementById('vsL').textContent = `Team Cats ${{lp}}% (${{state.vsLeft}})`;
        document.getElementById('vsR').textContent = `(${{state.vsRight}}) ${{100 - lp}}% Team Dogs`;
        document.getElementById('vsLBar').style.width = lp + '%';
      }}
    }}

    function boostHype(pts, user) {{
      state.hype += pts;
      sfx.tick(pts > 1 ? 920 : 680);
      document.getElementById('liveToast').textContent = `💬 ${{user}}: +${{pts}}pt HYPE!`;
      if (state.hype >= state.hypeGoal && !fevered) {{ fevered = true; sfx.fanfare(); launchConfetti(document.getElementById('confettiCanvas')); }}
      saveState(); render();
    }}

    loadState();
    const selTheme = document.getElementById('selTheme');
    selTheme.innerHTML = Object.entries(THEMES).map(([k, v]) => `<option value="${{k}}">${{v.name}}</option>`).join('');
    selTheme.value = state.theme;
    document.getElementById('inpTitle').value = state.title;
    document.getElementById('inpItems').value = state.items.map(i => `${{i.key}},${{i.label}}`).join('\\n');
    document.getElementById('inpPort').value = state.port;

    document.querySelectorAll('.mode-pill').forEach(b => {{
      b.onclick = () => {{
        const m = b.dataset.mode;
        if (!IS_PRO && m !== 'poll') {{ alert('Hype Gauge & VS Battle are included in PRO ($12)!'); return; }}
        state.mode = m; saveState(); render();
      }};
    }});
    document.getElementById('btnSimulate').onclick = () => {{
      if (simIv) clearInterval(simIv);
      const users = ['Alex', 'Maya', 'Kai', 'Luna', 'Noah', 'Chloe', 'Leo', 'Zoe'];
      let step = 0;
      if (window.boothTrack) window.boothTrack('play', 'en-vote-sim-' + state.mode);
      simIv = setInterval(() => {{
        const u = users[step % users.length];
        if (state.mode === 'poll') {{
          const p = state.items[Math.floor(Math.random() * state.items.length)];
          p.votes++; sfx.tick(600);
          document.getElementById('liveToast').textContent = `💬 ${{u}}: voted "${{p.key}}"!`;
          saveState(); render();
        }} else if (state.mode === 'hype') {{
          boostHype(step === 7 ? 5 : 2, u);
        }} else {{
          if (Math.random() < 0.55) state.vsLeft++; else state.vsRight++;
          sfx.tick(650); document.getElementById('liveToast').textContent = `💬 ${{u}}: boosted team!`;
          saveState(); render();
        }}
        if (++step >= 10) clearInterval(simIv);
      }}, 240);
    }};
    document.getElementById('btnHype1').onclick = () => boostHype(1, 'Manual');
    document.getElementById('btnHype5').onclick = () => boostHype(5, 'SuperChat');
    document.getElementById('btnVsL').onclick = () => {{ state.vsLeft++; sfx.tick(580); saveState(); render(); }};
    document.getElementById('btnVsR').onclick = () => {{ state.vsRight++; sfx.tick(760); saveState(); render(); }};
    document.getElementById('btnFinish').onclick = () => {{ sfx.fanfare(); launchConfetti(document.getElementById('confettiCanvas')); document.getElementById('liveToast').textContent = '🏆 Poll Closed — Final Results Locked!'; }};
    document.getElementById('btnReset').onclick = () => {{ state.items.forEach(i => i.votes = 0); state.hype = 0; state.vsLeft = 0; state.vsRight = 0; fevered = false; saveState(); render(); }};
    document.getElementById('btnSave').onclick = () => {{
      state.theme = selTheme.value;
      state.title = document.getElementById('inpTitle').value.trim() || state.title;
      const lines = document.getElementById('inpItems').value.split('\\n').map(s => s.trim()).filter(Boolean).slice(0, IS_PRO ? 4 : 2);
      if (lines.length >= 2) state.items = lines.map((l, idx) => {{ const p = l.split(','); return {{ key: (p[0] || String(idx + 1)).trim(), label: (p[1] || 'Option').trim(), votes: 0 }}; }});
      state.port = Number(document.getElementById('inpPort').value) || 11180;
      saveState(); render(); sfx.click();
    }};
    document.getElementById('btnDrawer').onclick = () => {{ const o = document.getElementById('drawer').classList.toggle('open'); document.body.classList.toggle('drawer-open', o); }};
    document.getElementById('btnCloseDrawer').onclick = () => {{ document.getElementById('drawer').classList.remove('open'); document.body.classList.remove('drawer-open'); }};
    document.getElementById('btnStreamMode').onclick = () => {{ document.body.classList.toggle('stream-mode'); document.getElementById('drawer').classList.remove('open'); document.body.classList.remove('drawer-open'); }};
    window.addEventListener('keydown', e => {{
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
      if (e.key === 'h' || e.key === 'H') document.body.classList.toggle('stream-mode');
    }});
    render();
  </script>
  {tracking_html}
</body>
</html>
"""


def build_stream_ticker_en_html(edition: str, buy_url: str) -> str:
    is_demo = edition == "demo"
    themes_json = get_themes_json_en(True)
    badge = "LIVE DEMO (Pack Bonus)" if is_demo else "PRO Edition"
    tracking_html = cf_demo_tracking_js("en-demo-ticker") if is_demo else ""
    body_bg = "radial-gradient(circle at 20% 15%, #1e293b 0%, #090d16 70%)" if is_demo else "transparent"

    top_bar = ""
    if is_demo:
        top_bar = f"""
  <div class="demo-bar">
    <span>📢 <strong>StreamTicker &amp; RuleBoard PRO Live Demo</strong> — Auto-sliding Welcome/Rule Card + Breaking News Bottom Marquee!</span>
    <div class="demo-actions">
      <a href="../../index.html" class="demo-btn">← All Widgets</a>
      <a href="{buy_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('stripe-click','en-demo-ticker')" class="demo-btn primary">👑 Buy All-In-One Pack ($19) &raquo;</a>
    </div>
  </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>StreamTicker &amp; RuleBoard {badge} — OBS Overlay</title>
  <style>
    :root {{
      --bg: rgba(10, 14, 28, 0.90); --card: rgba(16, 24, 46, 0.94); --border: #00f0ff;
      --accent: #ff2a85; --accent2: #00f0ff; --text: #f8fafc; --muted: #94a3b8;
      --glow: 0 0 24px rgba(0, 240, 255, 0.35);
      --font: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ width: 100%; height: 100%; overflow: hidden; font-family: var(--font); color: var(--text); background: {body_bg}; }}
    .demo-bar {{
      position: fixed; top: 0; left: 0; right: 0; z-index: 85; display: flex; justify-content: space-between;
      align-items: center; flex-wrap: wrap; gap: 8px; padding: 8px 16px; background: rgba(6, 9, 17, 0.95);
      border-bottom: 2px solid #fde047; font-size: 0.8rem;
    }}
    .demo-actions {{ display: flex; gap: 8px; }}
    .demo-btn {{ text-decoration: none; color: #e2e8f0; background: #1e293b; border: 1px solid #475569; padding: 5px 12px; border-radius: 999px; font-weight: 800; font-size: 0.76rem; }}
    .demo-btn.primary {{ background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; border: none; }}
    .toolbar {{ position: fixed; top: {'52px' if is_demo else '12px'}; right: 12px; z-index: 80; display: flex; gap: 6px; transition: opacity 0.25s; }}
    body.stream-mode .toolbar {{ opacity: 0.08; }}
    body.stream-mode .toolbar:hover {{ opacity: 1; }}
    .tool-btn {{ background: rgba(15, 23, 42, 0.92); color: #f8fafc; border: 1.5px solid var(--border); border-radius: 10px; padding: 6px 12px; font-size: 0.78rem; font-weight: 800; cursor: pointer; }}

    .board {{
      position: fixed; top: {'86px' if is_demo else '28px'}; left: 26px; width: min(460px, 88vw);
      background: var(--bg); border: 3px solid var(--border); border-radius: 20px; padding: 18px 22px; box-shadow: var(--glow);
    }}
    .rb-badge {{ display: inline-block; background: var(--accent); color: #fff; font-size: 0.74rem; font-weight: 900; padding: 3px 11px; border-radius: 999px; margin-bottom: 8px; }}
    .rb-title {{ font-size: 1.25rem; font-weight: 900; margin-bottom: 6px; }}
    .rb-body {{ font-size: 0.92rem; color: var(--muted); line-height: 1.5; }}

    .ticker-bar {{
      position: fixed; bottom: 18px; left: 20px; right: 20px; height: 48px;
      background: var(--bg); border: 2px solid var(--border); border-radius: 14px;
      display: flex; align-items: center; overflow: hidden; box-shadow: var(--glow);
    }}
    .tk-pill {{ background: var(--accent); color: #fff; font-weight: 900; font-size: 0.8rem; padding: 0 16px; height: 100%; display: flex; align-items: center; flex-shrink: 0; }}
    .tk-wrap {{ flex: 1; overflow: hidden; white-space: nowrap; }}
    .tk-track {{ display: inline-block; padding-left: 100%; font-weight: 800; font-size: 0.95rem; animation: scrollTk 22s linear infinite; }}
    @keyframes scrollTk {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-100%); }} }}

    .drawer {{
      position: fixed; top: {'44px' if is_demo else '0'}; right: 0; bottom: 0; width: 360px; max-width: 92vw;
      background: rgba(9, 13, 24, 0.97); border-left: 2px solid var(--border); padding: 18px 16px 32px; overflow-y: auto; z-index: 75;
      transform: translateX(105%); transition: transform 0.25s ease; color: #f8fafc;
    }}
    .drawer.open {{ transform: translateX(0); }}
    .field {{ margin-bottom: 12px; }}
    .field label {{ display: block; font-size: 0.76rem; color: #cbd5e1; font-weight: 800; margin-bottom: 4px; }}
    .field input, .field select, .field textarea {{ width: 100%; background: #0f172a; color: #fff; border: 1px solid #334155; border-radius: 8px; padding: 7px 9px; font-size: 0.84rem; }}
    .btn-save {{ width: 100%; padding: 9px; border-radius: 10px; border: none; font-weight: 900; background: linear-gradient(90deg, #10b981, #06b6d4); color: #052e16; cursor: pointer; }}
  </style>
</head>
<body>
  {top_bar}
  <div class="toolbar">
    <button class="tool-btn" id="btnStreamMode">👁 Stream Mode (H)</button>
    <button class="tool-btn" id="btnDrawer">⚙ Settings</button>
  </div>
  <div class="board" id="boardEl">
    <span class="rb-badge" id="rbBadge">📌 INFO 1/3</span>
    <div class="rb-title" id="rbTitle">Welcome to the Stream!</div>
    <div class="rb-body" id="rbBody">Say hi in chat! Follow &amp; drop a like if you're enjoying the stream.</div>
  </div>
  <div class="ticker-bar" id="tickerEl">
    <div class="tk-pill">LIVE INFO</div>
    <div class="tk-wrap"><div class="tk-track" id="tkTrack"></div></div>
  </div>
  <aside class="drawer" id="drawer">
    <h2 style="font-size:1.05rem;color:#fde047;margin-bottom:12px;display:flex;justify-content:space-between;"><span>⚙ Ticker Settings</span><button class="tool-btn" id="btnCloseDrawer" style="padding:4px 9px;">✕</button></h2>
    <div class="field"><label>Theme</label><select id="selTheme"></select></div>
    <div class="field"><label>Layout</label><select id="selLayout"><option value="both">Card + Bottom Ticker</option><option value="board">Card Only</option><option value="ticker">Ticker Only</option></select></div>
    <div class="field"><label>Rule Cards (Title | Body, 1 per line)</label><textarea id="txtSlides" style="min-height:110px;"></textarea></div>
    <div class="field"><label>Bottom Marquee Text</label><textarea id="txtTicker" style="min-height:66px;"></textarea></div>
    <button class="btn-save" id="btnSave">💾 Save &amp; Apply</button>
  </aside>
  <script>
    const THEMES = {themes_json};
    const STORAGE_KEY = 'streamtools_ticker_en_v1_{edition}';
    let state = {{
      theme: 'neon_cyber', layout: 'both',
      slides: '🎉 Welcome In! | Say hi in chat! Drop a follow or like to support the stream!\\n📌 Stream Rules | Be respectful, no spoilers or backseating unless asked!\\n📣 Discord & Clips | Join our community Discord and share your favorite clips!',
      ticker: '🔥 Welcome to the stream! Follow & subscribe to join viewer games  ★  New subathon wheel triggers every 5 subs!  ★  Be kind in chat and have fun!'
    }};
    let idx = 0, iv = null;
    try {{ const raw = localStorage.getItem(STORAGE_KEY); if (raw) Object.assign(state, JSON.parse(raw)); }} catch (e) {{}}
    if (!THEMES[state.theme]) state.theme = 'neon_cyber';

    function applyAll() {{
      const t = THEMES[state.theme] || THEMES.neon_cyber;
      const r = document.documentElement.style;
      r.setProperty('--bg', t.bg); r.setProperty('--card', t.card); r.setProperty('--border', t.border);
      r.setProperty('--accent', t.accent); r.setProperty('--accent2', t.accent2); r.setProperty('--text', t.text);
      r.setProperty('--muted', t.muted); r.setProperty('--glow', t.glow);
      document.getElementById('boardEl').style.display = state.layout === 'ticker' ? 'none' : 'block';
      document.getElementById('tickerEl').style.display = state.layout === 'board' ? 'none' : 'flex';
      document.getElementById('tkTrack').textContent = state.ticker;
      const list = state.slides.split(/\\r?\\n/).map(s => s.trim()).filter(Boolean).map(s => {{
        const p = s.split('|'); return {{ title: (p[0] || 'INFO').trim(), body: (p.slice(1).join('|') || p[0]).trim() }};
      }});
      clearInterval(iv);
      function show() {{
        if (!list.length) return;
        const cur = list[idx % list.length];
        document.getElementById('rbBadge').textContent = `📌 INFO ${{(idx % list.length) + 1}}/${{list.length}}`;
        document.getElementById('rbTitle').textContent = cur.title;
        document.getElementById('rbBody').textContent = cur.body;
        idx++;
      }}
      show();
      iv = setInterval(show, 6500);
    }}

    const selTheme = document.getElementById('selTheme');
    selTheme.innerHTML = Object.entries(THEMES).map(([k, v]) => `<option value="${{k}}">${{v.name}}</option>`).join('');
    selTheme.value = state.theme;
    document.getElementById('selLayout').value = state.layout;
    document.getElementById('txtSlides').value = state.slides;
    document.getElementById('txtTicker').value = state.ticker;
    document.getElementById('btnSave').onclick = () => {{
      state.theme = selTheme.value; state.layout = document.getElementById('selLayout').value;
      state.slides = document.getElementById('txtSlides').value; state.ticker = document.getElementById('txtTicker').value;
      try {{ localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }} catch (e) {{}}
      applyAll();
      if (window.boothTrack) window.boothTrack('play', 'en-ticker-apply');
    }};
    document.getElementById('btnDrawer').onclick = () => document.getElementById('drawer').classList.toggle('open');
    document.getElementById('btnCloseDrawer').onclick = () => document.getElementById('drawer').classList.remove('open');
    document.getElementById('btnStreamMode').onclick = () => document.body.classList.toggle('stream-mode');
    window.addEventListener('keydown', e => {{
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) return;
      if (e.key === 'h' || e.key === 'H') document.body.classList.toggle('stream-mode');
    }});
    applyAll();
  </script>
  {tracking_html}
</body>
</html>
"""
