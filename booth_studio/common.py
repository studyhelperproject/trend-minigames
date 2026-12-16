#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OBS配信者向けBOOTHデジタル商品 共通テーマ・WebAudio効果音・OBS同期基盤
- 外部CDN不要・完全オフライン動作（ローカルHTML / OBSブラウザソース / カスタムドック対応）
- 無料版(FREE)と有料版(PRO)を1ソースから安全にビルド分離
"""

import json
from pathlib import Path

CLOUDFLARE_BEACON_HTML = (
    "<!-- Cloudflare Web Analytics -->"
    "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
    "data-cf-beacon='{\"token\": \"0ec3287332604ee58676804a94371bdb\"}'></script>"
    "<!-- End Cloudflare Web Analytics -->"
)

THEMES = {
    "neon_cyber": {
        "name": "ネオンサイバー",
        "pro": False,
        "bg": "rgba(10, 14, 28, 0.90)",
        "card": "rgba(16, 24, 46, 0.94)",
        "border": "#00f0ff",
        "accent": "#ff2a85",
        "accent2": "#00f0ff",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "wheel": ["#ff2a85", "#00c2ff", "#8b5cf6", "#10b981", "#f59e0b", "#ec4899", "#3b82f6", "#14b8a6"],
        "glow": "0 0 24px rgba(0, 240, 255, 0.35)",
        "font": "'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif",
    },
    "pastel_girly": {
        "name": "パステルガーリー",
        "pro": False,
        "bg": "rgba(255, 245, 250, 0.94)",
        "card": "rgba(255, 255, 255, 0.96)",
        "border": "#ff85b3",
        "accent": "#ff5c93",
        "accent2": "#a78bfa",
        "text": "#4a2c40",
        "muted": "#9d6b84",
        "wheel": ["#ff85b3", "#a78bfa", "#60d5fa", "#fbbf24", "#6ee7b7", "#fda4af", "#c4b5fd", "#fdba74"],
        "glow": "0 8px 24px rgba(255, 133, 179, 0.32)",
        "font": "'Hiragino Maru Gothic ProN', 'Yu Gothic', 'Meiryo', sans-serif",
    },
    "retro_pixel": {
        "name": "レトロゲーム",
        "pro": True,
        "bg": "rgba(17, 17, 34, 0.94)",
        "card": "rgba(26, 26, 56, 0.96)",
        "border": "#facc15",
        "accent": "#ef4444",
        "accent2": "#22c55e",
        "text": "#fefce8",
        "muted": "#cbd5e1",
        "wheel": ["#ef4444", "#3b82f6", "#22c55e", "#eab308", "#a855f7", "#f97316", "#06b6d4", "#ec4899"],
        "glow": "0 0 0 4px #000, 0 8px 0 #000",
        "font": "'MS Gothic', 'Consolas', monospace",
    },
    "wafuu_modern": {
        "name": "和風モダン",
        "pro": True,
        "bg": "rgba(28, 18, 22, 0.93)",
        "card": "rgba(42, 24, 30, 0.95)",
        "border": "#d4af37",
        "accent": "#c81e3a",
        "accent2": "#e6b85c",
        "text": "#fdf6e3",
        "muted": "#d6bfa9",
        "wheel": ["#c81e3a", "#1e4e5f", "#d4af37", "#5c3d6e", "#2e6b4e", "#b85c38", "#3b5998", "#9c3d54"],
        "glow": "0 8px 28px rgba(212, 175, 55, 0.28)",
        "font": "'Yu Mincho', 'Hiragino Mincho ProN', serif",
    },
    "cafe_wood": {
        "name": "カフェナチュラル",
        "pro": True,
        "bg": "rgba(250, 243, 232, 0.95)",
        "card": "rgba(255, 252, 246, 0.97)",
        "border": "#b07d4f",
        "accent": "#c06034",
        "accent2": "#4f8a6e",
        "text": "#3f2b1d",
        "muted": "#8a6d56",
        "wheel": ["#d97742", "#5c9e7d", "#e3b23c", "#7c6b9c", "#c85a53", "#4c86a8", "#9e7b56", "#d48c70"],
        "glow": "0 8px 22px rgba(176, 125, 79, 0.25)",
        "font": "'Hiragino Maru Gothic ProN', 'Meiryo', sans-serif",
    },
    "dark_luxury": {
        "name": "ダークラグジュアリー",
        "pro": True,
        "bg": "rgba(12, 12, 16, 0.94)",
        "card": "rgba(22, 22, 28, 0.96)",
        "border": "#f5d061",
        "accent": "#f5d061",
        "accent2": "#cbd5e1",
        "text": "#fafafa",
        "muted": "#a1a1aa",
        "wheel": ["#b48a28", "#3f3f46", "#8c6d1f", "#52525b", "#ca9a2e", "#27272a", "#9f7a24", "#71717a"],
        "glow": "0 0 28px rgba(245, 208, 97, 0.25)",
        "font": "'Yu Gothic', 'Meiryo', sans-serif",
    },
    "pop_comic": {
        "name": "ポップアメコミ",
        "pro": True,
        "bg": "rgba(255, 238, 88, 0.95)",
        "card": "rgba(255, 255, 255, 0.98)",
        "border": "#111827",
        "accent": "#ff2e63",
        "accent2": "#08d9d6",
        "text": "#111827",
        "muted": "#4b5563",
        "wheel": ["#ff2e63", "#08d9d6", "#ffbe0b", "#8338ec", "#3a86ff", "#fb5607", "#06d6a0", "#ef476f"],
        "glow": "6px 6px 0px #111827",
        "font": "'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif",
    },
    "minimal_glass": {
        "name": "透過ミニマル",
        "pro": True,
        "bg": "rgba(15, 23, 42, 0.58)",
        "card": "rgba(15, 23, 42, 0.72)",
        "border": "rgba(255, 255, 255, 0.35)",
        "accent": "#38bdf8",
        "accent2": "#a78bfa",
        "text": "#ffffff",
        "muted": "#cbd5e1",
        "wheel": ["#38bdf8", "#818cf8", "#34d399", "#fbbf24", "#f472b6", "#fb7185", "#2dd4bf", "#a78bfa"],
        "glow": "0 8px 32px rgba(0, 0, 0, 0.35)",
        "font": "'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif",
    },
    "gothic_roulette": {
        "name": "ダークゴシック ★リッチ素材",
        "pro": True,
        "richSkin": "gothic_roulette",
        "bg": "rgba(14, 12, 16, 0.94)",
        "card": "rgba(24, 20, 26, 0.96)",
        "border": "#a17a46",
        "accent": "#b91c1c",
        "accent2": "#d4af37",
        "text": "#f5efe6",
        "muted": "#b8a898",
        "wheel": ["#991b1b", "#1e293b", "#7c2d12", "#334155", "#b91c1c", "#27272a", "#92400e", "#3f3f46"],
        "glow": "0 0 32px rgba(185, 28, 28, 0.42)",
        "font": "'Yu Mincho', 'Hiragino Mincho ProN', serif",
    },
    "kawaii_crystal": {
        "name": "ゆめかわクリスタル ★リッチ素材",
        "pro": True,
        "richSkin": "kawaii_crystal",
        "bg": "rgba(255, 240, 248, 0.94)",
        "card": "rgba(255, 255, 255, 0.96)",
        "border": "#e5b887",
        "accent": "#f472b6",
        "accent2": "#c084fc",
        "text": "#4a2545",
        "muted": "#9d6b8a",
        "wheel": ["#ff85b3", "#c4b5fd", "#7dd3fc", "#fcd34d", "#6ee7b7", "#fda4af", "#f9a8d4", "#a5f3fc"],
        "glow": "0 10px 30px rgba(244, 114, 182, 0.35)",
        "font": "'Hiragino Maru Gothic ProN', 'Yu Gothic', 'Meiryo', sans-serif",
    },
}


SHARED_SE_JS = """
class StreamSoundFX {
  constructor() {
    this.ctx = null;
    this.volume = 0.45;
    this.muted = false;
  }
  ensureCtx() {
    if (this.muted) return null;
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (AC) this.ctx = new AC();
    }
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
    return this.ctx;
  }
  tick(pitch = 660) {
    const ctx = this.ensureCtx();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(pitch, now);
    osc.frequency.exponentialRampToValueAtTime(pitch * 0.55, now + 0.045);
    gain.gain.setValueAtTime(this.volume * 0.32, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.05);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.055);
  }
  click() {
    this.tick(520);
  }
  fanfare() {
    const ctx = this.ensureCtx();
    if (!ctx) return;
    const notes = [523.25, 659.25, 783.99, 1046.5];
    notes.forEach((freq, i) => {
      const now = ctx.currentTime + i * 0.085;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = i === notes.length - 1 ? 'sawtooth' : 'triangle';
      osc.frequency.setValueAtTime(freq, now);
      const dur = i === notes.length - 1 ? 0.55 : 0.16;
      gain.gain.setValueAtTime(this.volume * 0.28, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + dur);
      osc.connect(gain).connect(ctx.destination);
      osc.start(now);
      osc.stop(now + dur + 0.02);
    });
  }
  chime() {
    const ctx = this.ensureCtx();
    if (!ctx) return;
    [880, 1174.66].forEach((freq, i) => {
      const now = ctx.currentTime + i * 0.14;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now);
      gain.gain.setValueAtTime(this.volume * 0.3, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.45);
      osc.connect(gain).connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.48);
    });
  }
}

function launchConfetti(canvasEl) {
  if (!canvasEl) return;
  const ctx = canvasEl.getContext('2d');
  canvasEl.width = window.innerWidth;
  canvasEl.height = window.innerHeight;
  const colors = ['#fde047', '#ff2a85', '#00f0ff', '#4ade80', '#a78bfa', '#fb923c'];
  const pieces = Array.from({ length: 85 }, () => ({
    x: canvasEl.width * (0.2 + Math.random() * 0.6),
    y: canvasEl.height * 0.32,
    vx: (Math.random() - 0.5) * 14,
    vy: -Math.random() * 13 - 4,
    size: 6 + Math.random() * 7,
    rot: Math.random() * 360,
    vr: (Math.random() - 0.5) * 14,
    color: colors[Math.floor(Math.random() * colors.length)],
    life: 1.0,
  }));
  let frames = 0;
  function step() {
    ctx.clearRect(0, 0, canvasEl.width, canvasEl.height);
    let alive = false;
    for (const p of pieces) {
      p.x += p.vx;
      p.y += p.vy;
      p.vy += 0.36;
      p.rot += p.vr;
      p.life -= 0.011;
      if (p.life > 0 && p.y < canvasEl.height + 20) {
        alive = true;
        ctx.save();
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.translate(p.x, p.y);
        ctx.rotate((p.rot * Math.PI) / 180);
        ctx.fillStyle = p.color;
        ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.65);
        ctx.restore();
      }
    }
    frames++;
    if (alive && frames < 140) requestAnimationFrame(step);
    else ctx.clearRect(0, 0, canvasEl.width, canvasEl.height);
  }
  requestAnimationFrame(step);
}
"""


def cf_demo_tracking_js(demo_slug: str) -> str:
    """GitHub Pages上のライブデモでのみ動作するCloudflare RUMイベント計測JS"""
    return f"""
<script>
(function() {{
  if (window.location.hostname !== 'studyhelperproject.github.io') return;
  window.boothTrack = function(evType, label) {{
    try {{
      const uid = 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {{
        const r = Math.random() * 16 | 0;
        return (c === 'x' ? r : (r & 0x3 | 0x8)).toString(16);
      }});
      const payload = {{
        memory: {{}}, timings: {{}}, firstPaint: 0, firstContentfulPaint: 0,
        startTime: Math.ceil(performance.timeOrigin + performance.now()),
        pageloadId: uid, eventType: 1, nt: 'routing-apis', ntapi: 1,
        location: 'https://studyhelperproject.github.io/trend-minigames/ev/' + evType + '/' + (label || '{demo_slug}'),
        referrer: window.location.origin + window.location.pathname,
        versions: {{ fl: '', js: '2026.10.1', timings: 1 }},
        siteToken: '0ec3287332604ee58676804a94371bdb'
      }};
      if (navigator.sendBeacon) {{
        payload.st = 1;
        navigator.sendBeacon('https://cloudflareinsights.com/cdn-cgi/rum', new Blob([JSON.stringify(payload)], {{ type: 'application/json' }}));
      }} else {{
        payload.st = 2;
        const xhr = new XMLHttpRequest();
        xhr.open('POST', 'https://cloudflareinsights.com/cdn-cgi/rum', true);
        xhr.setRequestHeader('content-type', 'application/json');
        xhr.send(JSON.stringify(payload));
      }}
    }} catch (e) {{}}
  }};
}})();
</script>
{CLOUDFLARE_BEACON_HTML}
"""


THEME_EN_NAMES = {
    "neon_cyber": "Neon Cyber",
    "pastel_girly": "Pastel Girly",
    "retro_pixel": "Retro Pixel",
    "wafuu_modern": "Japanese Modern",
    "cafe_wood": "Cafe Natural",
    "dark_luxury": "Dark Luxury",
    "pop_comic": "Pop Comic",
    "minimal_glass": "Minimal Glass",
    "gothic_roulette": "Gothic Death Roulette ★AAA",
    "kawaii_crystal": "Kawaii Pastel Crystal ★AAA",
}


def get_rich_skins_json(is_pro: bool) -> str:
    if not is_pro:
        return "{}"
    p = Path(__file__).resolve().parent / "rich_skins_data.json"
    if p.exists():
        return p.read_text(encoding="utf-8")
    return "{}"


def get_themes_json(is_pro: bool) -> str:
    filtered = {k: v for k, v in THEMES.items() if is_pro or not v["pro"]}
    return json.dumps(filtered, ensure_ascii=False)


def get_themes_json_en(is_pro: bool) -> str:
    filtered = {}
    for k, v in THEMES.items():
        if is_pro or not v["pro"]:
            item = dict(v)
            item["name"] = THEME_EN_NAMES.get(k, v["name"])
            item["font"] = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
            filtered[k] = item
    return json.dumps(filtered, ensure_ascii=False)


def build_offline_guide_html_en(product_title: str, edition_label: str, filename_main: str, extra_tips: list) -> str:
    tips_li = "".join(f"<li>{t}</li>" for t in extra_tips)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Setup Guide | {product_title} ({edition_label})</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#0f172a; color:#f8fafc; margin:0; padding:32px 16px; line-height:1.7; }}
    .box {{ max-width:780px; margin:0 auto; background:#1e293b; border:1px solid #38bdf8; border-radius:16px; padding:28px; }}
    h1 {{ font-size:1.5rem; color:#fde047; margin-top:0; }}
    h2 {{ font-size:1.1rem; color:#38bdf8; margin-top:24px; border-left:4px solid #fde047; padding-left:10px; }}
    code {{ background:#090d16; color:#4ade80; padding:2px 8px; border-radius:6px; font-weight:700; }}
    ol, ul {{ padding-left:22px; }}
    li {{ margin-bottom:8px; }}
    .note {{ background:rgba(250,204,21,0.12); border:1px solid #fde047; border-radius:10px; padding:12px 14px; font-size:0.9rem; margin-top:16px; }}
  </style>
</head>
<body>
  <div class="box">
    <h1>📘 {product_title} ({edition_label}) — 30-Second Setup Guide</h1>
    <p>This overlay is a <strong>100% offline, zero-install HTML5 widget</strong>. Load it directly into an OBS Studio Browser Source for native alpha transparency and zero lag.</p>

    <h2>Step 1. Add to OBS Studio (30 Seconds)</h2>
    <ol>
      <li>Extract the downloaded ZIP folder anywhere on your Windows or Mac computer.</li>
      <li>In OBS Studio, click <strong>+</strong> under Sources and choose <strong>Browser</strong>.</li>
      <li>Check <strong>Local file</strong> and select <code>{filename_main}</code>.</li>
      <li>Set Width to <code>1280</code> and Height to <code>720</code> (or your preferred size), then click OK.</li>
      <li><em>Tip:</em> If transparent glow colors look slightly dark in OBS, right-click the Browser Source → <strong>Blending Mode → SRGB Off</strong>.</li>
    </ol>

    <h2>Step 2. Control Live During Your Stream (Interact Window)</h2>
    <ol>
      <li>Right-click the Browser Source in OBS and click <strong>Interact</strong>.</li>
      <li>Use the top-right <strong>⚙ Settings</strong> button to switch themes, customize labels, or toggle sound effects.</li>
      <li>Enable <strong>Stream Mode (H)</strong> to fade out toolbar buttons while live (hover near the top-right corner anytime to restore them).</li>
    </ol>

    <h2>Step 3. Pro Tips &amp; Shortcuts</h2>
    <ul>
      {tips_li}
    </ul>

    <div class="note">
      <strong>✅ License &amp; Commercial Streaming Rights</strong><br />
      • Permitted for monetized YouTube, Twitch, Kick, and VTuber agency streams and recorded VODs with zero extra fees.<br />
      • Settings, queues, and counts auto-save inside your OBS Browser Source localStorage.<br />
      • Redistribution, resale, or claiming authorship of the source HTML files is prohibited.
    </div>
  </div>
</body>
</html>
"""


def build_offline_guide_html(product_title: str, edition_label: str, filename_main: str, extra_tips: list) -> str:
    tips_li = "".join(f"<li>{t}</li>" for t in extra_tips)
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>使い方ガイド | {product_title} ({edition_label})</title>
  <style>
    body {{ font-family: 'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif; background:#0f172a; color:#f8fafc; margin:0; padding:32px 16px; line-height:1.7; }}
    .box {{ max-width:780px; margin:0 auto; background:#1e293b; border:1px solid #38bdf8; border-radius:16px; padding:28px; }}
    h1 {{ font-size:1.5rem; color:#fde047; margin-top:0; }}
    h2 {{ font-size:1.1rem; color:#38bdf8; margin-top:24px; border-left:4px solid #fde047; padding-left:10px; }}
    code {{ background:#090d16; color:#4ade80; padding:2px 8px; border-radius:6px; font-weight:700; }}
    ol, ul {{ padding-left:22px; }}
    li {{ margin-bottom:8px; }}
    .note {{ background:rgba(250,204,21,0.12); border:1px solid #fde047; border-radius:10px; padding:12px 14px; font-size:0.9rem; margin-top:16px; }}
  </style>
</head>
<body>
  <div class="box">
    <h1>📘 {product_title}（{edition_label}）かんたん導入ガイド</h1>
    <p>このツールは <strong>インストール不要・完全オフライン対応</strong> の HTML5 ウィジェットです。OBS Studio のブラウザソースにそのまま読み込むだけで、背景透過の配信演出としてすぐにお使いいただけます。</p>

    <h2>Step 1. OBS Studio に追加する（30秒）</h2>
    <ol>
      <li>ダウンロードした ZIP ファイルを好きなフォルダに解凍します。</li>
      <li>OBS Studio の「ソース」欄の <strong>「＋」→「ブラウザ」</strong> を選び、好きな名前を付けて OK を押します。</li>
      <li><strong>「ローカルファイル」にチェック</strong> を入れ、「参照」から <code>{filename_main}</code> を選択します。</li>
      <li>幅を <code>1280</code>、高さを <code>720</code>（またはお好みのサイズ）にして OK を押すと、背景透過で配信画面に表示されます！</li>
    </ol>

    <h2>Step 2. 配信中の操作方法（OBS「対話」機能）</h2>
    <ol>
      <li>OBS のソース一覧で追加したブラウザソースを右クリックし、<strong>「対話（Interact）」</strong> をクリックします。</li>
      <li>別ウィンドウが開くので、画面右上の <strong>「⚙ 設定パネル」</strong> ボタンからテーマ切替・項目編集・リセット・音声設定を行えます。</li>
      <li>配信画面に操作パネルを映したくない時は、<strong>「配信モード（UI非表示）」</strong> をONにしてください（マウスを画面右上隅に合わせると再表示ボタンが出ます）。</li>
    </ol>

    <h2>Step 3. 便利な活用ポイント</h2>
    <ul>
      {tips_li}
    </ul>

    <div class="note">
      <strong>✅ ライセンス・利用規約（商用利用・収益化配信OK）</strong><br />
      ・YouTube / Twitch / ツイキャス / ニコ生 / IRIAM等の収益化配信・動画投稿・企業所属VTuber様でも追加料金なしで自由にご利用いただけます。<br />
      ・設定内容はお使いのPC（ブラウザ/OBS内のlocalStorage）に自動保存されます。<br />
      ・本ファイル自体の再配布・転売・自作発言はご遠慮ください。
    </div>
  </div>
</body>
</html>
"""
