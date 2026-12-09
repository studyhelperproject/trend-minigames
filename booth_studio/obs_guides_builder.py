#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ゼロ手動SEO集客パイプライン：OBS配信者向け導入ガイド記事ジェネレーター
- dist/obs-guides/ & docs/obs-guides/ へ4ページ（一覧＋3大検索意図記事）を出力
- FAQPage JSON-LD・動くデモGIF・ブラウザ体験デモ・BOOTH実商品URL直リンク・Cloudflare RUM計測を標準搭載
"""

import json
from pathlib import Path
from .common import cf_demo_tracking_js


def _guide_css() -> str:
    return """
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif;
      background: #070b14; color: #f1f5f9; line-height: 1.78;
    }
    a { color: #38bdf8; }
    .wrap { max-width: 860px; margin: 0 auto; padding: 24px 16px 72px; }
    .crumb { font-size: 0.8rem; color: #94a3b8; margin-bottom: 16px; }
    .crumb a { text-decoration: none; font-weight: 700; }
    .hero {
      background: linear-gradient(145deg, #0f172a, #27103d);
      border: 2px solid #00f0ff; border-radius: 20px; padding: 26px 22px; margin-bottom: 24px;
    }
    .tag {
      display: inline-block; background: #ec4899; color: #fff; font-size: 0.74rem;
      font-weight: 900; padding: 3px 12px; border-radius: 999px; margin-bottom: 10px;
    }
    h1 { font-size: clamp(1.35rem, 3.4vw, 2rem); line-height: 1.35; margin-bottom: 10px; color: #fff; }
    .lead { font-size: 0.94rem; color: #cbd5e1; margin-bottom: 16px; }
    .cta-row { display: flex; flex-wrap: wrap; gap: 10px; }
    .btn {
      display: inline-block; text-decoration: none; font-weight: 900; font-size: 0.9rem;
      padding: 11px 18px; border-radius: 12px;
    }
    .btn.primary { background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; }
    .btn.demo { background: linear-gradient(90deg, #0284c7, #38bdf8); color: #fff; }
    .preview-box {
      display: flex; justify-content: center; margin: 20px 0 26px;
    }
    .preview-box img {
      width: min(440px, 100%); border-radius: 18px; border: 2px solid #38bdf8;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
    }
    article h2 {
      font-size: 1.24rem; color: #fde047; margin: 28px 0 12px;
      border-left: 5px solid #ec4899; padding-left: 12px;
    }
    article p { margin-bottom: 14px; color: #e2e8f0; font-size: 0.96rem; }
    article ol, article ul { padding-left: 22px; margin-bottom: 16px; }
    article li { margin-bottom: 8px; color: #e2e8f0; font-size: 0.95rem; }
    code {
      background: #0f172a; border: 1px solid #334155; color: #4ade80;
      padding: 2px 7px; border-radius: 6px; font-weight: 700; font-size: 0.9em;
    }
    .callout {
      background: rgba(15, 23, 42, 0.92); border: 1.5px solid #fde047;
      border-radius: 14px; padding: 16px 18px; margin: 20px 0;
    }
    .faq-item {
      background: rgba(15, 23, 42, 0.9); border: 1px solid #334155;
      border-radius: 12px; padding: 14px 16px; margin-bottom: 10px;
    }
    .faq-q { font-weight: 900; color: #38bdf8; margin-bottom: 6px; }
    .card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px; margin-top: 18px; }
    .g-card {
      background: #0f172a; border: 1.5px solid #334155; border-radius: 16px; padding: 18px;
      display: flex; flex-direction: column; justify-content: space-between;
    }
    .g-card h3 { font-size: 1.05rem; color: #fff; margin-bottom: 8px; }
    .g-card p { font-size: 0.86rem; color: #cbd5e1; margin-bottom: 14px; }
    footer {
      margin-top: 42px; padding-top: 20px; border-top: 1px solid #1e293b;
      text-align: center; font-size: 0.8rem; color: #94a3b8;
    }
    """


def build_obs_guides(site_base_url: str, booth_urls: dict, target_roots: list) -> list:
    guides = [
        {
            "slug": "obs-roulette-free",
            "title": "【無料・インストール不要】OBSに背景透過ルーレットを入れる方法｜ブラウザソース設定手順",
            "meta_desc": "OBS Studioにインストール不要・背景透過で抽選ルーレットやスロット・ガチャを表示する方法を解説。無料版HTMLのダウンロードから対話操作・Spaceキー抽選まで30秒で導入できます。",
            "tag": "🎡 OBS 企画・抽選ツール導入ガイド",
            "gif": "../../booth-demo/assets/01_streamwheel_demo.gif",
            "demo_href": "../../booth-demo/wheel/index.html",
            "booth_url": booth_urls["wheel"],
            "track_key": "guide-wheel",
            "lead": "罰ゲーム企画・歌枠リクエスト抽選・雑談お題決めに欠かせない「OBS透過ルーレット」。外部Webサイトを開いてクロマキー合成する手間を省き、完全オフラインのローカルHTMLをOBSブラウザソースへ30秒で組み込む手順を解説します。",
            "sections_html": """
            <h2>1. クロマキー不要！ローカルHTMLブラウザソースを使うメリット</h2>
            <p>Web上の無料ルーレットをウィンドウキャプチャ＋クロマキーで抜く方法は、緑色が文字に被って消えたり、配信中にブラウザの広告やタブが誤爆するリスクがあります。OBS対応の<strong>背景透過HTML5ウィジェット</strong>なら、背景が最初から完全透過されており、広告ゼロ・ネット遅延ゼロで滑らかに60fps回転します。</p>
            <h2>2. OBS Studioへの導入手順（30秒）</h2>
            <ol>
              <li>BOOTHから無料版（<code>01_StreamWheel_FREE.zip</code>）またはPRO完全版をダウンロードして解凍します。</li>
              <li>OBS Studioの「ソース」欄で <strong>「＋」→「ブラウザ」</strong> を追加します。</li>
              <li><strong>「ローカルファイル」にチェック</strong>を入れ、解凍した <code>StreamWheel_FREE.html</code>（またはPRO版）を選択します。</li>
              <li>幅 <code>1280</code>・高さ <code>720</code> で OK を押すと、配信画面に透過ルーレットが表示されます。</li>
            </ol>
            <h2>3. 配信中のスマートな操作方法（対話＆Spaceキー）</h2>
            <p>OBSのソース一覧でルーレットを右クリックし<strong>「対話（Interact）」</strong>を開きます。対話ウィンドウ上で <code>Space</code> キーを押すだけで即抽選スタート、<code>H</code> キーで操作ボタンを隠す「配信モード」に切り替えられます。</p>
            """,
            "faqs": [
                ("無料版でも商用配信・収益化YouTubeで使えますか？", "はい。StreamWheel FREE版・PRO版ともにYouTube / Twitch等の収益化配信や企業勢VTuber様でも追加料金なしでご利用いただけます。"),
                ("当選確率の重み付けや重複なし抽選はできますか？", "PRO完全版（¥980）では、項目末尾に「,2」のように重みを付ける確率調整、当たった項目の自動除外、スロット＆ガチャ演出、全8デザインテーマが利用可能です。"),
            ],
        },
        {
            "slug": "obs-participation-queue",
            "title": "【OBS参加型配信】視聴者の順番待ちリスト＆デスカウンターを無料透過表示する方法",
            "meta_desc": "OBSのゲーム実況・参加型配信で必須の「順番待ちキュー」「デスカウンター」「対戦勝敗・連勝数」「ポモドーロ時計」を1つの透過HTMLウィジェットで管理する手順を解説します。",
            "tag": "📊 OBS 参加型・ゲーム実況ボード導入ガイド",
            "gif": "../../booth-demo/assets/02_streamcounter_demo.gif",
            "demo_href": "../../booth-demo/counter/index.html",
            "booth_url": booth_urls["counter"],
            "track_key": "guide-counter",
            "lead": "スプラ・Apex・モンハン・スト6などの参加型配信で「次誰の番だっけ？」を防ぐ順番待ちボードや、高難度ゲームのデスカウンター、ランクマの勝敗・連勝表をOBS画面にスッキリ透過表示する手順を紹介します。",
            "sections_html": """
            <h2>1. テキストソース手打ち管理の限界を1ファイルで解決</h2>
            <p>OBSのテキストソースを毎回手動で書き換える運用は、試合間のテンポが落ちるうえ、参加回数の不公平や打ち間違いの原因になります。<strong>StreamCounter &amp; Board</strong> を使えば、1つのブラウザソースで「デスカウンター」「対戦勝敗＆連勝」「参加型順番待ちキュー」「ポモドーロ時計」の4大ボードを切り替えられます。</p>
            <h2>2. 参加型順番待ちキューの使い方</h2>
            <ol>
              <li>OBSブラウザソースにローカルHTMLを読み込み、右クリック→「対話」を開きます。</li>
              <li>設定パネルからモードを<strong>「参加型順番待ちキュー」</strong>に切り替え、同時プレイ定員（例：2名・3名）を設定します。</li>
              <li>参加希望リスナー名を入力して追加。試合が終わったら<strong>「次の人に交代」ボタンを1回押すだけ</strong>で、プレイ中と待機列が自動ローテーションし、参加回数も公平カウントされます。</li>
            </ol>
            <h2>3. OBSを再起動しても数値が消えない自動保存対応</h2>
            <p>耐久配信のデスカウンターやランクマ戦績はブラウザソース内に自動保存されるため、OBSを再起動しても前回のカウントから即再開できます。矢印キー（<code>↑</code>/<code>↓</code>）での爆速カウントにも対応しています。</p>
            """,
            "faqs": [
                ("デスカウンターと順番待ちを同時に2つ表示できますか？", "はい。HTMLファイルを別名コピーしてOBSのブラウザソースを2つ追加すれば、画面の左右に別々のモードを同時表示できます。"),
                ("無料版とPRO版の違いは何ですか？", "無料版（¥0）ではデスカウンター＆時計・2テーマが試せます。PRO完全版（¥980）では全4モード（対戦勝敗・参加型キュー・ポモドーロ含む）と全8統一テーマが解放されます。"),
            ],
        },
        {
            "slug": "onecomme-obs-poll",
            "title": "【わんコメ×OBS】視聴者コメント連動アンケート＆応援ゲージを配信画面に出す方法",
            "meta_desc": "コメントビューア「わんコメ（OneComme）」の公式OneSDKと連携し、YouTube・Twitchの視聴者コメントで動くリアルタイム投票・応援ハイプゲージ・2陣営綱引きバトルをOBSに表示する完全ガイド。",
            "tag": "🔥 わんコメ(OneComme) 連携ガイド",
            "gif": "../../booth-demo/assets/04_streamvote_demo.gif",
            "demo_href": "../../booth-demo/vote/index.html",
            "booth_url": booth_urls["vote"],
            "track_key": "guide-vote",
            "lead": "YouTubeの標準アンケートでは画面にオシャレに載せられない、Twitchと同時配信のコメントをまとめて集計したい——そんな配信者向けに、わんコメ（OneComme）最新OneSDK連携で視聴者コメントにリアルタイム反応するOBS透過ウィジェットの導入手順を解説します。",
            "sections_html": """
            <h2>1. 最新わんコメ（v8以降）でも動く「OneSDK」自動接続</h2>
            <p>わんコメの最新バージョンでは従来の直接WebSocket接続が制限され、公式SDK（<code>OneSDK</code>）経由での権限指定（<code>permissions: ['comments']</code>）が推奨されています。<strong>StreamVote &amp; HypeGauge</strong> はわんコメ内蔵のOneSDK（ポート <code>11180</code>）へ自動接続し、旧WebSocketへの自動フォールバックも備えています。</p>
            <h2>2. 3ステップでコメント参加型配信をスタート</h2>
            <ol>
              <li>コメントビューア<strong>「わんコメ（OneComme）」</strong>を起動し、YouTubeやTwitchの配信枠を接続します。</li>
              <li>OBS StudioのブラウザソースにローカルHTML（<code>StreamVoteHype_FREE.html</code> / <code>PRO.html</code>）を追加します。</li>
              <li>OBSの「対話」ウィンドウから右上の<strong>「わんコメ未接続」ボタンを1クリック</strong>するだけで連携完了！視聴者がチャットに「1」「2」や「がんばれ」「草」と打つと、リアルタイムに棒グラフやハイプゲージが動き出します。</li>
            </ol>
            <h2>3. 配信が盛り上がる3つのコメント連動企画</h2>
            <ul>
              <li><strong>リアルタイム視聴者投票（最大4択）</strong>：一人1票の重複連投防止・カウントダウン自動締切・1位紙吹雪表彰付き。</li>
              <li><strong>応援ハイプゲージ</strong>：「がんばれ」「888」「GG」等の応援コメントやスパチャ／ギフト（倍率加算OK）でゲージが貯まり、100%でFEVER演出が発動！</li>
              <li><strong>2陣営コメントVS綱引き</strong>：「きのこ派 vs たけのこ派」など2陣営のコメント勢力をリアルタイム可視化。</li>
            </ul>
            """,
            "faqs": [
                ("わんコメをまだ入れていなくても動作確認できますか？", "はい。画面右上の「模擬コメント体験」ボタンを押すだけで架空の視聴者コメントが流れ、投票やFEVER演出をブラウザ上でもOBS上でも即テストできます。"),
                ("YouTubeとTwitchの同時配信コメントを合算集計できますか？", "はい。わんコメ側で複数プラットフォームの配信枠を同時に接続していれば、すべてのプラットフォームのコメントを1つのアンケート・ゲージに合算集計します。"),
            ],
        },
    ]

    sitemap_urls = [f"{site_base_url}/obs-guides/"]

    # Build hub index page
    cards_html = ""
    for g in guides:
        sitemap_urls.append(f"{site_base_url}/obs-guides/{g['slug']}/")
        cards_html += f"""
      <div class="g-card">
        <div>
          <span class="tag">{g['tag']}</span>
          <h3>{g['title']}</h3>
          <p>{g['meta_desc']}</p>
        </div>
        <a href="{g['slug']}/index.html" class="btn demo" style="text-align:center;">📘 導入ガイドを読む &raquo;</a>
      </div>"""

    hub_html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>OBS配信ツール導入ガイド一覧（ルーレット・参加型・わんコメ連携）| StreamTools Studio</title>
  <meta name="description" content="OBS Studioにインストール不要・背景透過でルーレット、参加型順番待ちキュー、デスカウンター、わんコメ連携アンケートを導入する手順をわかりやすく解説。" />
  <link rel="canonical" href="{site_base_url}/obs-guides/" />
  <style>{_guide_css()}</style>
</head>
<body>
  <div class="wrap">
    <div class="crumb"><a href="../index.html">トップ</a> &gt; <a href="../booth-demo/index.html">OBS配信ツールデモ</a> &gt; OBS導入ガイド</div>
    <div class="hero">
      <span class="tag">📘 OBS Studio / VTuber・ゲーム実況者向け</span>
      <h1>OBS配信演出ウィジェット 導入＆活用ガイド一覧</h1>
      <p class="lead">クロマキー不要・インストール不要でOBSのブラウザソースに30秒で組み込める透過HTML5ツールの導入手順と、視聴者参加型企画のコツをまとめました。</p>
      <div class="cta-row">
        <a href="../booth-demo/index.html" class="btn demo">▶ 全4ツールのライブデモを体験</a>
        <a href="{booth_urls['shop']}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','guides-hub-shop')" class="btn primary">🛒 BOOTH公式ショップを見る &raquo;</a>
      </div>
    </div>
    <div class="card-grid">{cards_html}
    </div>
    <footer>
      <p>StreamTools Studio｜OBS配信ツール工房（<a href="{booth_urls['shop']}" target="_blank" rel="noopener noreferrer">studyhelper.booth.pm</a>）</p>
    </footer>
  </div>
  {cf_demo_tracking_js('obs-guides-hub')}
</body>
</html>
"""

    for root in target_roots:
        (root / "obs-guides").mkdir(parents=True, exist_ok=True)
        (root / "obs-guides" / "index.html").write_text(hub_html, encoding="utf-8", newline="\n")

    # Build each individual SEO guide page with FAQPage JSON-LD
    for g in guides:
        faq_ld = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in g["faqs"]
            ],
        }
        faq_html = "".join(
            f'<div class="faq-item"><div class="faq-q">Q. {q}</div><div>A. {a}</div></div>'
            for q, a in g["faqs"]
        )
        page_html = f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{g['title']} | StreamTools Studio</title>
  <meta name="description" content="{g['meta_desc']}" />
  <link rel="canonical" href="{site_base_url}/obs-guides/{g['slug']}/" />
  <meta property="og:title" content="{g['title']}" />
  <meta property="og:description" content="{g['meta_desc']}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{site_base_url}/obs-guides/{g['slug']}/" />
  <meta property="og:image" content="{site_base_url}/ogp/portal.png" />
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <style>{_guide_css()}</style>
</head>
<body>
  <div class="wrap">
    <div class="crumb"><a href="../../index.html">トップ</a> &gt; <a href="../index.html">OBS導入ガイド</a> &gt; 解説記事</div>
    <div class="hero">
      <span class="tag">{g['tag']}</span>
      <h1>{g['title']}</h1>
      <p class="lead">{g['lead']}</p>
      <div class="cta-row">
        <a href="{g['demo_href']}" class="btn demo">▶ ブラウザで無料ライブデモを体験</a>
        <a href="{g['booth_url']}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','{g['track_key']}-top')" class="btn primary">🛒 BOOTHで無料版／PRO版を入手 &raquo;</a>
      </div>
    </div>

    <div class="preview-box">
      <img src="{g['gif']}" alt="{g['title']} 動作プレビューGIF" />
    </div>

    <article>
      {g['sections_html']}

      <div class="callout">
        <strong>🎁 まずは無料お試し版（¥0）＆ライブデモからどうぞ！</strong><br />
        ブラウザ上で全機能を事前テストしてから、BOOTHにて無料版（¥0）またはPRO完全版をダウンロードできます。<br />
        <div class="cta-row" style="margin-top:12px;">
          <a href="{g['demo_href']}" class="btn demo">▶ ライブデモを開く</a>
          <a href="{g['booth_url']}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','{g['track_key']}-mid')" class="btn primary">🛒 BOOTH商品ページへ &raquo;</a>
        </div>
      </div>

      <h2>よくある質問（FAQ）</h2>
      {faq_html}
    </article>

    <footer>
      <p style="margin-bottom:8px;"><a href="../index.html">← OBS導入ガイド一覧へ戻る</a> ｜ <a href="../../booth-demo/index.html">OBSライブデモ一覧</a></p>
      <p>StreamTools Studio｜OBS配信ツール工房（<a href="{booth_urls['shop']}" target="_blank" rel="noopener noreferrer">studyhelper.booth.pm</a>）</p>
    </footer>
  </div>
  {cf_demo_tracking_js(g['track_key'])}
</body>
</html>
"""
        for root in target_roots:
            out_dir = root / "obs-guides" / g["slug"]
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "index.html").write_text(page_html, encoding="utf-8", newline="\n")

    return sitemap_urls
