#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Global English Storefront & OBS Guide Builder (Plan 2: USD Direct Sales via Stripe Payment Links)
- Outputs:
  - dist/en/index.html & docs/en/index.html (High-converting English OBS Widgets Storefront)
  - dist/en/obs-setup-guide/index.html & docs/en/obs-setup-guide/index.html (Global SEO Guide)
- Pricing optimized for global Twitch / YouTube OBS streamers ($9 / $12 / $19 All-In-One Pack)
- Connects directly to Stripe Payment Links once created via Stripe MCP (zero fixed cost!)
"""

import json
from pathlib import Path
from .common import cf_demo_tracking_js

DEFAULT_STRIPE_LINKS = {
    "wheel_usd": "",
    "counter_usd": "",
    "vote_usd": "",
    "bundle_usd": "",
}


def load_stripe_links(config_path: Path) -> dict:
    links = dict(DEFAULT_STRIPE_LINKS)
    if config_path.exists():
        try:
            data = json.loads(config_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                for k in links:
                    if isinstance(data.get(k), str) and data[k].startswith("https://"):
                        links[k] = data[k]
        except Exception:
            pass
    return links


def build_english_storefront(
    site_base_url: str,
    booth_urls: dict,
    stripe_links: dict,
    target_roots: list,
) -> list:
    has_live_stripe = any(v.startswith("https://") for v in stripe_links.values())

    def buy_btn(key: str, fallback_booth_key: str, label_stripe: str, label_fallback: str) -> str:
        s_url = stripe_links.get(key, "")
        if s_url:
            return (
                f'<a href="{s_url}" target="_blank" rel="noopener noreferrer" '
                f'onclick="if(window.boothTrack)window.boothTrack(\'stripe-click\',\'{key}\')" '
                f'class="btn buy">{label_stripe}</a>'
            )
        fb_url = booth_urls.get(fallback_booth_key, booth_urls["shop"])
        return (
            f'<a href="{fb_url}" target="_blank" rel="noopener noreferrer" '
            f'onclick="if(window.boothTrack)window.boothTrack(\'booth-click\',\'en-{key}\')" '
            f'class="btn buy">{label_fallback}</a>'
        )

    store_ld = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "StreamTools Studio — OBS Browser Source HTML5 Widgets Pack",
        "applicationCategory": "MultimediaApplication",
        "operatingSystem": "Windows, macOS (OBS Studio Browser Source)",
        "offers": {
            "@type": "AggregateOffer",
            "lowPrice": "0",
            "highPrice": "19",
            "priceCurrency": "USD",
        },
    }

    checkout_badge = (
        "⚡ Instant Digital Download via Stripe Checkout (Zero Subscription)"
        if has_live_stripe
        else "⚡ Instant Digital Download — No Install, 100% Offline OBS Browser Source"
    )

    store_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>OBS Browser Source HTML5 Widgets (Roulette, Death Counter, Live Poll) | StreamTools Studio</title>
  <meta name="description" content="Zero-install, transparent HTML5 OBS Studio widgets for Twitch & YouTube streamers: Custom Spinning Wheel, 4-in-1 Death/Win/Queue Counter, Live Comment Poll & Hype Gauge. Commercial & monetized stream safe." />
  <link rel="canonical" href="{site_base_url}/en/" />
  <meta property="og:title" content="Transparent OBS Browser Source Widgets — Wheel, Counter, Live Poll & Ticker" />
  <meta property="og:description" content="Drop-in local HTML5 OBS overlays with 8 matching themes, WebAudio SFX, confetti, and auto-save. Try live demos in your browser first!" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{site_base_url}/en/" />
  <meta property="og:image" content="{site_base_url}/ogp/portal.png" />
  <script type="application/ld+json">{json.dumps(store_ld, ensure_ascii=False)}</script>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      background: radial-gradient(circle at 20% 10%, #1e293b 0%, #050811 70%);
      color: #f8fafc; line-height: 1.65; min-height: 100vh;
    }}
    .wrap {{ max-width: 1080px; margin: 0 auto; padding: 28px 18px 72px; }}
    .top-bar {{
      display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;
      margin-bottom: 18px; font-size: 0.84rem;
    }}
    .top-bar a {{ color: #38bdf8; text-decoration: none; font-weight: 700; }}
    .hero {{
      background: linear-gradient(145deg, rgba(15,23,42,0.96), rgba(59,17,84,0.84));
      border: 2px solid #00f0ff; border-radius: 24px; padding: 34px 24px; text-align: center;
      margin-bottom: 28px; box-shadow: 0 18px 46px rgba(0,0,0,0.6);
    }}
    .pill {{
      display: inline-block; background: linear-gradient(90deg, #ec4899, #f97316);
      color: #fff; font-size: 0.78rem; font-weight: 900; padding: 5px 15px; border-radius: 999px; margin-bottom: 12px;
    }}
    h1 {{ font-size: clamp(1.6rem, 4vw, 2.5rem); line-height: 1.25; margin-bottom: 12px; }}
    .lead {{ font-size: 0.98rem; color: #cbd5e1; max-width: 760px; margin: 0 auto 20px; }}
    .trust-row {{
      display: flex; justify-content: center; flex-wrap: wrap; gap: 10px; margin-top: 14px;
      font-size: 0.8rem; color: #fde047; font-weight: 800;
    }}
    .trust-row span {{ background: rgba(15,23,42,0.85); border: 1px solid rgba(250,204,21,0.4); padding: 4px 12px; border-radius: 999px; }}
    .grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; margin-bottom: 30px; }}
    @media (max-width: 760px) {{ .grid {{ grid-template-columns: 1fr; }} }}
    .card {{
      background: rgba(15, 23, 42, 0.96); border: 2px solid rgba(56, 189, 248, 0.45);
      border-radius: 20px; padding: 22px; display: flex; flex-direction: column; justify-content: space-between;
    }}
    .card.featured {{ border-color: #fde047; background: linear-gradient(160deg, rgba(46,16,32,0.92), rgba(15,23,42,0.96)); }}
    .demo-gif {{
      width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 14px;
      border: 1.5px solid rgba(56, 189, 248, 0.45); margin-bottom: 14px; display: block;
    }}
    .tag {{ font-size: 0.75rem; font-weight: 900; color: #fde047; text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 6px; }}
    .card h2 {{ font-size: 1.24rem; margin-bottom: 8px; color: #fff; }}
    .card p {{ font-size: 0.88rem; color: #cbd5e1; margin-bottom: 12px; }}
    .spec {{ font-size: 0.82rem; color: #94a3b8; margin-bottom: 14px; padding-left: 18px; }}
    .spec li {{ margin-bottom: 5px; }}
    .price {{ font-size: 1.15rem; font-weight: 900; color: #4ade80; margin-bottom: 12px; }}
    .btn {{
      display: block; text-align: center; text-decoration: none; font-weight: 900;
      padding: 12px 16px; border-radius: 12px; font-size: 0.92rem; margin-bottom: 9px;
    }}
    .btn.demo {{ background: linear-gradient(90deg, #0284c7, #38bdf8); color: #fff; }}
    .btn.buy {{ background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; }}
    .bundle {{
      background: linear-gradient(135deg, rgba(127,29,29,0.78), rgba(15,23,42,0.96));
      border: 2.5px solid #fde047; border-radius: 22px; padding: 28px 22px; text-align: center; margin-bottom: 28px;
    }}
    .bundle h2 {{ font-size: 1.5rem; color: #fde047; margin-bottom: 10px; }}
    .bundle p {{ max-width: 720px; margin: 0 auto 16px; color: #e2e8f0; font-size: 0.94rem; }}
    footer {{ text-align: center; font-size: 0.8rem; color: #64748b; margin-top: 32px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="top-bar">
      <strong>StreamTools Studio — OBS Creator Widgets</strong>
      <div>
        <a href="obs-setup-guide/index.html">📘 30-Second OBS Setup Guide</a>
        &nbsp;|&nbsp;
        <a href="../booth-demo/index.html">🇯🇵 日本語ページ (BOOTH)</a>
      </div>
    </div>

    <div class="hero">
      <span class="pill">{checkout_badge}</span>
      <h1>Drop-In Transparent OBS Widgets<br />for Twitch, YouTube &amp; VTuber Streams</h1>
      <p class="lead">Zero external servers, zero chroma-key headaches, zero monthly fees. Just add our single local HTML5 file as an OBS Browser Source and run interactive wheels, counters, queues, and live polls with 8 matching themes.</p>
      <div class="trust-row">
        <span>✅ Works 100% Offline in OBS</span>
        <span>✅ Transparent Background Built-In</span>
        <span>✅ 8 Matching Overlay Themes</span>
        <span>✅ Monetized / Commercial Streams OK</span>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <div>
          <img src="../booth-demo/assets/01_streamwheel_demo.gif" alt="StreamWheel PRO OBS Roulette Preview" class="demo-gif" loading="lazy" />
          <div class="tag">🎡 Interactive Giveaway &amp; Challenge Wheel</div>
          <h2>StreamWheel PRO</h2>
          <p>Smooth physics spinning wheel, drumroll slot machine, and gacha capsule modes for subathons, viewer punishments, and song requests.</p>
          <ul class="spec">
            <li>3 animations: Wheel / Slot Machine / Gacha Capsule</li>
            <li>Weighted odds, auto-remove winners &amp; custom presets</li>
            <li>Built-in WebAudio sound effects + confetti burst</li>
          </ul>
          <div class="price">$9 USD one-time (Free trial on BOOTH)</div>
        </div>
        <div>
          <a href="../booth-demo/wheel/index.html" class="btn demo">▶ Try Interactive Live Demo</a>
          {buy_btn("wheel_usd", "wheel", "💳 Buy StreamWheel PRO ($9)", "🛒 Get Free / PRO on BOOTH ($6–$9)")}
        </div>
      </div>

      <div class="card">
        <div>
          <img src="../booth-demo/assets/02_streamcounter_demo.gif" alt="StreamCounter & Board PRO Preview" class="demo-gif" loading="lazy" />
          <div class="tag">📊 4-in-1 Essential Streamer HUD</div>
          <h2>StreamCounter &amp; Board PRO</h2>
          <p>Four everyday streaming overlays unified into a single auto-saving OBS browser source with arrow-key hotkeys.</p>
          <ul class="spec">
            <li>Death / Goal Counter with progress bar &amp; confetti</li>
            <li>Win / Loss / Win-Rate / Streak Board (FPS &amp; Fighting)</li>
            <li>Viewer Participation Queue + Pomodoro Focus Timer</li>
          </ul>
          <div class="price">$9 USD one-time (Free trial on BOOTH)</div>
        </div>
        <div>
          <a href="../booth-demo/counter/index.html" class="btn demo">▶ Try All 4 Modes Live</a>
          {buy_btn("counter_usd", "counter", "💳 Buy StreamCounter PRO ($9)", "🛒 Get Free / PRO on BOOTH")}
        </div>
      </div>

      <div class="card featured">
        <div>
          <img src="../booth-demo/assets/04_streamvote_demo.gif" alt="StreamVote & HypeGauge PRO Preview" class="demo-gif" loading="lazy" />
          <div class="tag">🔥 Live Chat Reactive Widget</div>
          <h2>StreamVote &amp; HypeGauge PRO</h2>
          <p>Turn live viewer chat into real-time polls, 100% FEVER hype gauges, and 2-team tug-of-war battles (OneComme OneSDK + manual mode).</p>
          <ul class="spec">
            <li>Live 4-Option Poll with 1-vote-per-viewer lock &amp; timer</li>
            <li>Hype Gauge with SuperChat/Gift multiplier &amp; FEVER burst</li>
            <li>2-Team Chat Tug-of-War Battle + built-in simulator</li>
          </ul>
          <div class="price">$12 USD one-time</div>
        </div>
        <div>
          <a href="../booth-demo/vote/index.html" class="btn demo">▶ Simulate Live Chat Demo</a>
          {buy_btn("vote_usd", "vote", "💳 Buy StreamVote PRO ($12)", "🛒 View on StreamTools Shop")}
        </div>
      </div>

      <div class="card featured">
        <div>
          <img src="../booth-demo/assets/03_completepack_demo.gif" alt="OBS Complete Creator Bundle Preview" class="demo-gif" loading="lazy" />
          <div class="tag">👑 Best Value + Exclusive Ticker</div>
          <h2>All-In-One OBS Creator Pack</h2>
          <p>Includes StreamWheel PRO + StreamCounter PRO + exclusive StreamTicker &amp; RuleBoard PRO with 8 matching themes.</p>
          <ul class="spec">
            <li>Unified visual branding across your entire OBS scene</li>
            <li>Bonus auto-sliding Stream Rules &amp; Breaking News Ticker</li>
            <li>Lifetime updates &amp; full commercial streaming license</li>
          </ul>
          <div class="price">$19 USD one-time (Save over buying separately)</div>
        </div>
        <div>
          <a href="../booth-demo/ticker/index.html" class="btn demo">▶ Try Bonus Ticker &amp; RuleBoard</a>
          {buy_btn("bundle_usd", "pack", "👑 Buy All-In-One Pack ($19)", "👑 Get Complete Pack on BOOTH")}
        </div>
      </div>
    </div>

    <div class="bundle">
      <h2>👑 Upgrade Your Entire OBS Scene in 30 Seconds</h2>
      <p>Every widget runs locally in OBS Studio (Windows &amp; macOS) with zero browser lag, zero subscriptions, and instant offline auto-save. Try every live demo above before you buy!</p>
      <div style="max-width:360px;margin:0 auto;">
        {buy_btn("bundle_usd", "pack", "💳 Get All-In-One OBS Pack ($19) »", "🛒 Open StreamTools Official Shop »")}
      </div>
    </div>

    <footer>
      <p>StreamTools Studio — Local HTML5 OBS Browser Source Overlays (Windows / macOS OBS Studio)</p>
    </footer>
  </div>
  {cf_demo_tracking_js('en-store-home')}
</body>
</html>
"""

    guide_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>How to Add a Transparent HTML5 Wheel &amp; Death Counter to OBS (30-Second Guide)</title>
  <meta name="description" content="Step-by-step guide to adding zero-install, transparent HTML5 browser source widgets (roulette wheel, death counter, viewer queue, live poll) to OBS Studio without chroma key." />
  <link rel="canonical" href="{site_base_url}/en/obs-setup-guide/" />
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#070b14; color:#f1f5f9; line-height:1.75; margin:0; padding:26px 16px 64px; }}
    .wrap {{ max-width: 820px; margin: 0 auto; }}
    a {{ color: #38bdf8; }}
    .box {{ background:#0f172a; border:2px solid #00f0ff; border-radius:20px; padding:26px; margin-bottom:24px; }}
    h1 {{ font-size: clamp(1.4rem, 3.4vw, 2rem); color:#fff; margin:0 0 10px; }}
    h2 {{ font-size: 1.2rem; color:#fde047; margin:24px 0 10px; border-left:4px solid #ec4899; padding-left:10px; }}
    code {{ background:#050811; border:1px solid #334155; color:#4ade80; padding:2px 7px; border-radius:6px; }}
    .btn {{ display:inline-block; background:linear-gradient(90deg,#facc15,#f97316); color:#090d16; font-weight:900; padding:11px 18px; border-radius:12px; text-decoration:none; margin-top:10px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <p style="font-size:0.84rem;margin-bottom:14px;"><a href="../index.html">← Back to StreamTools Studio (EN)</a></p>
    <div class="box">
      <h1>How to Add Transparent HTML5 Overlays to OBS Studio in 30 Seconds</h1>
      <p>Skip green-screen chroma key glitches and laggy web tabs. Local HTML5 OBS Browser Source widgets render directly inside OBS at 60fps with native alpha transparency.</p>
      <a href="../index.html" class="btn">▶ Explore Live Demos &amp; Widgets »</a>
    </div>
    <h2>Step 1. Add a Local Browser Source in OBS</h2>
    <ol>
      <li>Unzip your widget package anywhere on your PC or Mac.</li>
      <li>In OBS Studio, click <strong>+</strong> under Sources and choose <strong>Browser</strong>.</li>
      <li>Check <strong>Local file</strong> and select the widget <code>.html</code> file.</li>
      <li>Set Width to <code>1280</code> and Height to <code>720</code>, then click OK.</li>
    </ol>
    <h2>Step 2. Control Live During Your Stream (Interact Window)</h2>
    <ol>
      <li>Right-click the Browser Source in OBS and select <strong>Interact</strong>.</li>
      <li>Spin wheels with <code>Space</code>, update counters with <code>↑</code> / <code>↓</code>, and toggle clean Stream Mode with <code>H</code>.</li>
      <li>All counts, themes, and queue lists auto-save locally even if you restart OBS.</li>
    </ol>
  </div>
  {cf_demo_tracking_js('en-obs-guide')}
</body>
</html>
"""

    for root in target_roots:
        (root / "en").mkdir(parents=True, exist_ok=True)
        (root / "en" / "obs-setup-guide").mkdir(parents=True, exist_ok=True)
        (root / "en" / "index.html").write_text(store_html, encoding="utf-8", newline="\n")
        (root / "en" / "obs-setup-guide" / "index.html").write_text(guide_html, encoding="utf-8", newline="\n")

    return [
        f"{site_base_url}/en/",
        f"{site_base_url}/en/obs-setup-guide/",
    ]
