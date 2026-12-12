#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Global English Storefront & High-Intent OBS SEO Guide Builder
- Outputs:
  - /en/index.html (Storefront wired to live Stripe Checkout + native English demos)
  - /en/obs-setup-guide/index.html (30-second OBS quickstart)
  - /en/obs-wheel-overlay/index.html (SEO landing page + FAQPage JSON-LD)
  - /en/obs-death-counter/index.html (SEO landing page + FAQPage JSON-LD)
  - /en/obs-live-poll-overlay/index.html (SEO landing page + FAQPage JSON-LD)
  - /en/obs-viewer-queue/index.html (SEO landing page + FAQPage JSON-LD)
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
  <title>OBS Browser Source HTML5 Widgets (Spinning Wheel, Death Counter, Live Poll) | StreamTools Studio</title>
  <meta name="description" content="Zero-install, transparent HTML5 OBS Studio widgets for Twitch & YouTube streamers: Custom Spinning Wheel, 4-in-1 Death/Win/Queue Counter, Live Comment Poll & Hype Gauge. Commercial & monetized stream safe." />
  <link rel="canonical" href="{site_base_url}/en/" />
  <meta property="og:title" content="Transparent OBS Browser Source Widgets — Wheel, Counter, Live Poll & Ticker" />
  <meta property="og:description" content="Drop-in local HTML5 OBS overlays with 8 matching themes, WebAudio SFX, confetti, and auto-save. Try live English demos in your browser first!" />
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
    .guides-strip {{
      background: rgba(15, 23, 42, 0.88); border: 1px solid #334155; border-radius: 18px;
      padding: 20px; margin-bottom: 22px;
    }}
    .guides-strip h3 {{ font-size: 1.05rem; color: #38bdf8; margin-bottom: 10px; }}
    .guides-links {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .guides-links a {{
      background: #1e293b; border: 1px solid #475569; color: #e2e8f0; text-decoration: none;
      padding: 6px 12px; border-radius: 10px; font-size: 0.82rem; font-weight: 700;
    }}
    footer {{ text-align: center; font-size: 0.8rem; color: #64748b; margin-top: 24px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="top-bar">
      <strong>StreamTools Studio — OBS Creator Widgets</strong>
      <div>
        <a href="obs-setup-guide/index.html">📘 30-Second OBS Setup Guide</a>
        &nbsp;|&nbsp;
        <a href="https://github.com/studyhelperproject/obs-browser-source-widgets" target="_blank" rel="noopener noreferrer">🎁 Free Edition on GitHub</a>
        &nbsp;|&nbsp;
        <a href="../booth-demo/index.html">🇯🇵 日本語 (BOOTH)</a>
      </div>
    </div>

    <div class="hero">
      <span class="pill">{checkout_badge}</span>
      <h1>Drop-In Transparent OBS Widgets<br />for Twitch, YouTube &amp; VTuber Streams</h1>
      <p class="lead">Zero external servers, zero chroma-key headaches, zero monthly fees. Just add our single local HTML5 file as an OBS Browser Source and run interactive wheels, counters, queues, and live polls with 8 matching themes (Both EN + JP editions included in every PRO ZIP!).</p>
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
          <div class="price">$9 USD one-time (EN + JP PRO ZIP)</div>
        </div>
        <div>
          <a href="demo/wheel/index.html" class="btn demo">▶ Try Interactive English Demo</a>
          {buy_btn("wheel_usd", "wheel", "💳 Buy StreamWheel PRO ($9)", "🛒 Get Free / PRO on BOOTH")}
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
          <div class="price">$9 USD one-time (EN + JP PRO ZIP)</div>
        </div>
        <div>
          <a href="demo/counter/index.html" class="btn demo">▶ Try All 4 Modes Live (EN)</a>
          {buy_btn("counter_usd", "counter", "💳 Buy StreamCounter PRO ($9)", "🛒 Get Free / PRO on BOOTH")}
        </div>
      </div>

      <div class="card featured">
        <div>
          <img src="../booth-demo/assets/04_streamvote_demo.gif" alt="StreamVote & HypeGauge PRO Preview" class="demo-gif" loading="lazy" />
          <div class="tag">🔥 Live Chat Reactive Widget</div>
          <h2>StreamVote &amp; HypeGauge PRO</h2>
          <p>Turn live viewer chat into real-time polls, 100% FEVER hype gauges, and 2-team tug-of-war battles (OneComme OneSDK + manual simulator).</p>
          <ul class="spec">
            <li>Live 4-Option Poll with 1-vote-per-viewer lock &amp; timer</li>
            <li>Hype Gauge with SuperChat/Gift multiplier &amp; FEVER burst</li>
            <li>2-Team Chat Tug-of-War Battle + built-in simulator</li>
          </ul>
          <div class="price">$12 USD one-time (EN + JP PRO ZIP)</div>
        </div>
        <div>
          <a href="demo/vote/index.html" class="btn demo">▶ Simulate Live Chat Demo (EN)</a>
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
          <a href="demo/ticker/index.html" class="btn demo">▶ Try Bonus Ticker &amp; RuleBoard (EN)</a>
          {buy_btn("bundle_usd", "pack", "👑 Buy All-In-One Pack ($19)", "👑 Get Complete Pack on BOOTH")}
        </div>
      </div>
    </div>

    <div class="bundle">
      <h2>👑 Upgrade Your Entire OBS Scene in 30 Seconds</h2>
      <p>Every widget runs locally in OBS Studio (Windows &amp; macOS) with zero browser lag, zero subscriptions, and instant offline auto-save. Both English and Japanese versions are included in every download!</p>
      <div style="max-width:360px;margin:0 auto;">
        {buy_btn("bundle_usd", "pack", "💳 Get All-In-One OBS Pack ($19) »", "🛒 Open StreamTools Official Shop »")}
      </div>
    </div>

    <div class="guides-strip">
      <h3>📘 Free OBS Browser Source Guides &amp; Tutorials</h3>
      <div class="guides-links">
        <a href="obs-setup-guide/index.html">30-Second OBS Setup</a>
        <a href="obs-wheel-overlay/index.html">OBS Spinning Wheel Overlay</a>
        <a href="obs-death-counter/index.html">OBS Death &amp; Win Streak Counter</a>
        <a href="obs-viewer-queue/index.html">OBS Viewer Participation Queue</a>
        <a href="obs-live-poll-overlay/index.html">OBS Live Poll &amp; Hype Gauge</a>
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
      <li><em>Transparency Tip:</em> If neon glows look slightly darker in OBS, right-click the Browser Source → <strong>Blending Mode → SRGB Off</strong>.</li>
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

    seo_pages = [
        {
            "slug": "obs-wheel-overlay",
            "title": "Transparent OBS Spinning Wheel Overlay (No Chroma Key, Browser Source HTML5)",
            "desc": "Add a lag-free, transparent spinning wheel, slot machine, and gacha capsule overlay to OBS Studio for Twitch subathons, viewer challenges, and song requests.",
            "tag": "🎡 OBS Spinning Wheel Guide",
            "gif": "../../booth-demo/assets/01_streamwheel_demo.gif",
            "demo_href": "../demo/wheel/index.html",
            "buy_href": stripe_links.get("wheel_usd") or booth_urls["wheel"],
            "buy_label": "💳 Get StreamWheel PRO ($9 Instant ZIP)" if stripe_links.get("wheel_usd") else "🛒 View StreamWheel on Shop",
            "track": "en-seo-wheel",
            "body": """
            <h2>Why Use a Local HTML5 Spinning Wheel in OBS?</h2>
            <p>Screen-capturing a browser roulette website forces you to crop ads, manage open tabs, and struggle with green-screen chroma key edges. A <strong>local HTML5 Browser Source wheel</strong> runs offline inside OBS with crystal-clear alpha transparency, built-in WebAudio tick &amp; fanfare sounds, and confetti explosions.</p>
            <h2>Key Features Streamers Love</h2>
            <ul>
              <li><strong>3 Modes in 1 File (PRO)</strong>: Smooth Spinning Wheel, Drumroll Slot Machine, and Gacha Capsule opening.</li>
              <li><strong>Weighted Probabilities</strong>: Write <code>Jackpot,1</code> or <code>Common,5</code> to control slice odds effortlessly.</li>
              <li><strong>No-Repeat Winner Removal</strong>: Automatically exclude picked entries during giveaways or marathons.</li>
              <li><strong>1-Key Trigger</strong>: Open OBS <em>Interact</em> and press <code>Space</code> to spin anytime.</li>
            </ul>""",
            "faqs": [
                ("Does this wheel work offline without internet lag?", "Yes. Everything is bundled into a single local .html file with zero external CDN dependencies."),
                ("Can I use it on monetized Twitch, YouTube, or Kick streams?", "Yes, full commercial and monetized streaming rights are included in both Free and PRO editions."),
            ],
        },
        {
            "slug": "obs-death-counter",
            "title": "OBS Death Counter & Win Streak Overlay (Offline Auto-Save HTML5)",
            "desc": "Track Soulslike deaths, Boss attempts, Ranked Win/Loss percentage, and win streaks directly in OBS Studio with arrow-key shortcuts and automatic persistence.",
            "tag": "💀 OBS Death & Win Streak Counter",
            "gif": "../../booth-demo/assets/02_streamcounter_demo.gif",
            "demo_href": "../demo/counter/index.html",
            "buy_href": stripe_links.get("counter_usd") or booth_urls["counter"],
            "buy_label": "💳 Get StreamCounter PRO ($9 Instant ZIP)" if stripe_links.get("counter_usd") else "🛒 View StreamCounter on Shop",
            "track": "en-seo-counter",
            "body": """
            <h2>All-in-One HUD for Challenge Runs &amp; Ranked Grinds</h2>
            <p>Whether you're grinding Elden Ring, Valorant, Apex Legends, or Street Fighter, <strong>StreamCounter &amp; Board</strong> replaces clunky plain-text OBS sources with a crisp themed overlay that saves automatically between stream sessions.</p>
            <h2>4 Modes Ready Out of the Box</h2>
            <ul>
              <li><strong>Death &amp; Goal Progress Counter</strong>: Visual progress bar with milestone confetti and <code>↑</code> / <code>↓</code> hotkeys.</li>
              <li><strong>Win / Loss &amp; Streak Board</strong>: Auto-calculates Win Rate % and highlights active win streaks.</li>
              <li><strong>Viewer Participation Queue</strong>: Built-in rotating lobby list so everyone gets fair turns.</li>
              <li><strong>Pomodoro Focus Timer</strong>: 25/5 minute focus cycles for co-working &amp; study streams.</li>
            </ul>""",
            "faqs": [
                ("Will my death count reset if OBS crashes or restarts?", "No. Your counts, win streaks, and themes auto-save inside your OBS Browser Source localStorage."),
                ("Can I display Death Counter and Win Streak at the same time?", "Yes — duplicate the HTML file and add two local Browser Sources in OBS, each set to a different mode."),
            ],
        },
        {
            "slug": "obs-viewer-queue",
            "title": "OBS Viewer Participation Queue Overlay — 1-Click Turn Rotation",
            "desc": "Manage 'Playing With Viewers' streams cleanly in OBS Studio. Display Playing Now vs. Up Next lists, cap party size, and track turn counts fairly.",
            "tag": "🎮 OBS Viewer Queue Guide",
            "gif": "../../booth-demo/assets/02_streamcounter_demo.gif",
            "demo_href": "../demo/counter/index.html",
            "buy_href": stripe_links.get("counter_usd") or booth_urls["counter"],
            "buy_label": "💳 Get StreamCounter PRO ($9 Instant ZIP)" if stripe_links.get("counter_usd") else "🛒 View StreamCounter on Shop",
            "track": "en-seo-queue",
            "body": """
            <h2>Stop Editing OBS Text Sources Manually Between Matches</h2>
            <p>During viewer-game streams, manually deleting and re-typing Discord or IGN names slows down your stream pacing. Our integrated <strong>Viewer Queue Mode</strong> splits active players and standby viewers cleanly inside an OBS transparent card.</p>
            <h2>How 1-Click Rotation Works</h2>
            <ol>
              <li>Set your squad size (e.g., 2, 3, or 4 active players).</li>
              <li>Type viewer names and hit <code>Enter</code> to add them to Up Next.</li>
              <li>After each match, click <strong>Next Turn</strong> once — current players rotate cleanly and everyone's match count increments automatically!</li>
            </ol>""",
            "faqs": [
                ("Is there a free version to test first?", "You can test the full 4-mode interactive demo right now in your browser, or grab the $9 PRO pack (instant ZIP via Stripe)."),
                ("Does it match other StreamTools overlays?", "Yes! All StreamTools PRO widgets share the exact same 8 customizable visual themes."),
            ],
        },
        {
            "slug": "obs-live-poll-overlay",
            "title": "Interactive OBS Live Poll, Hype Gauge & Chat Tug-of-War Overlay",
            "desc": "Engage Twitch & YouTube chat with on-screen animated live polls, SuperChat-boosted Hype Gauges, and 2-Team Tug-of-War battles directly inside OBS.",
            "tag": "💬 OBS Live Poll & Hype Gauge",
            "gif": "../../booth-demo/assets/04_streamvote_demo.gif",
            "demo_href": "../demo/vote/index.html",
            "buy_href": stripe_links.get("vote_usd") or booth_urls["vote"],
            "buy_label": "💳 Get StreamVote PRO ($12 Instant ZIP)" if stripe_links.get("vote_usd") else "🛒 View StreamVote on Shop",
            "track": "en-seo-poll",
            "body": """
            <h2>Make Chat Part of the Show</h2>
            <p><strong>StreamVote &amp; HypeGauge PRO</strong> brings TV-broadcast energy directly onto your OBS canvas. Run instant 4-option votes, reward chat spam/gifts with a 100% FEVER celebration gauge, or settle chat debates with a live tug-of-war meter.</p>
            <h2>Included Modes &amp; Live Chat Support</h2>
            <ul>
              <li><strong>4-Option Live Poll</strong>: Click-to-vote, OneComme (OneSDK) auto-chat tally, duplicate-vote protection, and winner fanfare.</li>
              <li><strong>Hype Gauge</strong>: Boosts on hype keywords + 5x multiplier on gifts/SuperChats, triggering screen-wide confetti at 100%.</li>
              <li><strong>2-Team VS Battle</strong>: Real-time push-and-pull bar for community polls like Cats vs Dogs.</li>
            </ul>""",
            "faqs": [
                ("Can I test it even without connecting a chat viewer tool?", "Yes! Click 'Simulate Live Chat' or click any option manually inside the OBS Interact window."),
                ("Does it support transparent OBS backgrounds?", "Yes, transparent alpha background is enabled by default for OBS Studio."),
            ],
        },
    ]

    for root in target_roots:
        (root / "en").mkdir(parents=True, exist_ok=True)
        (root / "en" / "obs-setup-guide").mkdir(parents=True, exist_ok=True)
        (root / "en" / "index.html").write_text(store_html, encoding="utf-8", newline="\n")
        (root / "en" / "obs-setup-guide" / "index.html").write_text(guide_html, encoding="utf-8", newline="\n")

    all_urls = [
        f"{site_base_url}/en/",
        f"{site_base_url}/en/obs-setup-guide/",
    ]

    for p in seo_pages:
        faq_ld = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in p["faqs"]
            ],
        }
        faq_html = "".join(
            f'<div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:14px 16px;margin-bottom:10px;"><strong style="color:#38bdf8;">Q. {q}</strong><p style="margin:6px 0 0;color:#cbd5e1;">A. {a}</p></div>'
            for q, a in p["faqs"]
        )
        seo_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{p['title']} | StreamTools Studio</title>
  <meta name="description" content="{p['desc']}" />
  <link rel="canonical" href="{site_base_url}/en/{p['slug']}/" />
  <meta property="og:title" content="{p['title']}" />
  <meta property="og:description" content="{p['desc']}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{site_base_url}/en/{p['slug']}/" />
  <meta property="og:image" content="{site_base_url}/ogp/portal.png" />
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#070b14; color:#f1f5f9; line-height:1.75; margin:0; padding:26px 16px 72px; }}
    .wrap {{ max-width: 840px; margin: 0 auto; }}
    a {{ color: #38bdf8; }}
    .hero {{ background:linear-gradient(145deg,#0f172a,#27103d); border:2px solid #00f0ff; border-radius:20px; padding:26px 22px; margin-bottom:24px; }}
    .tag {{ display:inline-block; background:#ec4899; color:#fff; font-size:0.75rem; font-weight:900; padding:4px 12px; border-radius:999px; margin-bottom:10px; }}
    h1 {{ font-size: clamp(1.35rem, 3.4vw, 2rem); margin:0 0 10px; line-height:1.3; }}
    h2 {{ font-size: 1.22rem; color:#fde047; margin:26px 0 10px; border-left:4px solid #ec4899; padding-left:10px; }}
    code {{ background:#0f172a; border:1px solid #334155; color:#4ade80; padding:2px 7px; border-radius:6px; }}
    .cta-row {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:14px; }}
    .btn {{ display:inline-block; text-decoration:none; font-weight:900; padding:11px 18px; border-radius:12px; font-size:0.9rem; }}
    .btn.demo {{ background:linear-gradient(90deg,#0284c7,#38bdf8); color:#fff; }}
    .btn.buy {{ background:linear-gradient(90deg,#facc15,#f97316); color:#090d16; }}
    .gif-box {{ display:flex; justify-content:center; margin:22px 0; }}
    .gif-box img {{ width:min(420px, 100%); border-radius:18px; border:2px solid #38bdf8; box-shadow:0 12px 32px rgba(0,0,0,0.55); }}
    footer {{ margin-top:36px; padding-top:18px; border-top:1px solid #1e293b; text-align:center; font-size:0.8rem; color:#94a3b8; }}
  </style>
</head>
<body>
  <div class="wrap">
    <p style="font-size:0.84rem;margin-bottom:14px;"><a href="../index.html">← All OBS Widgets (EN)</a> &gt; Guide</p>
    <div class="hero">
      <span class="tag">{p['tag']}</span>
      <h1>{p['title']}</h1>
      <p style="color:#cbd5e1;">{p['desc']}</p>
      <div class="cta-row">
        <a href="{p['demo_href']}" class="btn demo">▶ Try Interactive Demo Live</a>
        <a href="{p['buy_href']}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('stripe-click','{p['track']}')" class="btn buy">{p['buy_label']} &raquo;</a>
      </div>
    </div>
    <div class="gif-box"><img src="{p['gif']}" alt="{p['title']} Preview" /></div>
    <article>{p['body']}</article>
    <h2>Frequently Asked Questions</h2>
    {faq_html}
    <footer>
      <p><a href="../index.html">← Back to StreamTools EN Storefront</a> | <a href="../obs-setup-guide/index.html">30-Second OBS Setup Guide</a></p>
    </footer>
  </div>
  {cf_demo_tracking_js(p['track'])}
</body>
</html>
"""
        for root in target_roots:
            out_dir = root / "en" / p["slug"]
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "index.html").write_text(seo_html, encoding="utf-8", newline="\n")
        all_urls.append(f"{site_base_url}/en/{p['slug']}/")

    return all_urls
