#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BOOTH デジタル商品ビルド＆ライブデモ生成スクリプト
- booth_release/*.zip (無料版・PRO版・コンプリートパック 全5ZIP)
- booth_release/thumbnails/*.png (BOOTH用 1200x1200 正方形サムネイル 4枚)
- booth_release/BOOTH_LISTING_GUIDE.md (出品コピペ完全ガイド)
- docs/booth-demo/ & dist/booth-demo/ (GitHub Pages公開ライブデモ＋Cloudflare計測)
"""

import json
import math
import shutil
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from booth_studio.common import (
    THEMES,
    build_offline_guide_html,
    build_offline_guide_html_en,
    cf_demo_tracking_js,
)
from booth_studio.counter_builder import build_stream_counter_html
from booth_studio.en_store_builder import build_english_storefront, load_stripe_links
from booth_studio.en_widgets_builder import (
    build_stream_counter_en_html,
    build_stream_ticker_en_html,
    build_stream_vote_en_html,
    build_stream_wheel_en_html,
)
from booth_studio.gif_builder import (
    make_counter_demo_gif,
    make_pack_demo_gif,
    make_vote_demo_gif,
    make_wheel_demo_gif,
)
from booth_studio.obs_guides_builder import build_obs_guides
from booth_studio.ticker_builder import build_stream_ticker_html
from booth_studio.vote_builder import build_stream_vote_html
from booth_studio.wheel_builder import build_stream_wheel_html

BASE_DIR = Path(__file__).resolve().parent
RELEASE_DIR = BASE_DIR / "booth_release"
THUMB_DIR = RELEASE_DIR / "thumbnails"
DIST_DEMO_DIR = BASE_DIR / "dist" / "booth-demo"
DOCS_DEMO_DIR = BASE_DIR / "docs" / "booth-demo"

SITE_BASE_URL = "https://studyhelperproject.github.io/trend-minigames"
DEMO_BASE_URL = f"{SITE_BASE_URL}/booth-demo"
# 公開済み BOOTH 公式ショップ＆各商品ページURL
DEFAULT_BOOTH_URL = "https://studyhelper.booth.pm/"
BOOTH_ITEM_URLS = {
    "shop": "https://studyhelper.booth.pm/",
    "wheel": "https://studyhelper.booth.pm/items/9336255",
    "counter": "https://studyhelper.booth.pm/items/9336317",
    "pack": "https://studyhelper.booth.pm/items/9336376",
    "vote": "https://studyhelper.booth.pm/items/9355375",
}


def _font(size: int):
    for fp in (
        "C:/Windows/Fonts/meiryob.ttc",
        "C:/Windows/Fonts/YuGothB.ttc",
        "C:/Windows/Fonts/msgothic.ttc",
    ):
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _hex(h: str, fb=(15, 23, 42)):
    s = h.strip().lstrip("#")
    if len(s) == 6:
        try:
            return tuple(int(s[i : i + 2], 16) for i in (0, 2, 4))
        except ValueError:
            pass
    return fb


def _grad_bg(size: tuple, c1: tuple, c2: tuple) -> Image.Image:
    w, h = size
    img = Image.new("RGB", (w, h), c1)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        col = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
        draw.line([(0, y), (w, y)], fill=col)
    return img


def make_shop_icon(out_path: Path) -> None:
    """BOOTH ショップアイコン用 500x500 PNG"""
    W = 500
    img = _grad_bg((W, W), (10, 14, 34), (48, 16, 68))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([18, 18, W - 18, W - 18], radius=64, fill=(11, 16, 30), outline=(0, 240, 255), width=8)
    # Central stylized OBS lens / studio wheel emblem
    cx, cy, r = 250, 198, 118
    d.ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=(15, 23, 42), outline=(250, 204, 21), width=6)
    cols = [(255, 42, 133), (0, 194, 255), (139, 92, 246), (16, 185, 129), (245, 158, 11), (236, 72, 153)]
    for i, col in enumerate(cols):
        d.pieslice([cx - r, cy - r, cx + r, cy + r], start=i * 60 - 90, end=(i + 1) * 60 - 90, fill=col, outline=(255, 255, 255), width=3)
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=(11, 16, 30), outline=(0, 240, 255), width=6)
    d.text((cx - 32, cy - 22), "OBS", font=_font(30), fill=(253, 224, 71))
    # Studio brand text
    d.text((54, 344), "StreamTools", font=_font(54), fill=(255, 255, 255))
    d.rounded_rectangle([88, 416, 412, 458], radius=20, fill=(255, 42, 133))
    d.text((120, 424), "OBS 配信ツール工房", font=_font(24), fill=(255, 255, 255))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG", optimize=True)


def make_wheel_thumbnail(out_path: Path) -> None:
    img = _grad_bg((1200, 1200), (10, 14, 34), (48, 16, 68))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([34, 34, 1166, 1166], radius=36, fill=(11, 16, 30), outline=(0, 240, 255), width=7)

    # Top badges
    d.rounded_rectangle([72, 72, 560, 144], radius=32, fill=(255, 42, 133))
    d.text((104, 88), "OBS透過・インストール不要", font=_font(32), fill=(255, 255, 255))
    d.rounded_rectangle([760, 72, 1128, 144], radius=32, fill=(250, 204, 21))
    d.text((792, 88), "無料お試し版あり！", font=_font(32), fill=(15, 23, 42))

    # Title
    d.text((76, 178), "StreamWheel PRO", font=_font(68), fill=(255, 255, 255))
    d.text((76, 262), "配信用カスタム抽選ルーレット＆スロット・ガチャ", font=_font(38), fill=(0, 240, 255))

    # Draw crisp colorful wheel graphic on left + composite sculpted AAA rim if available
    cx, cy, r = 360, 625, 200
    colors = [(255, 42, 133), (0, 194, 255), (139, 92, 246), (16, 185, 129), (245, 158, 11), (236, 72, 153)]
    for i, col in enumerate(colors):
        a0 = i * 60 - 90
        a1 = (i + 1) * 60 - 90
        d.pieslice([cx - r, cy - r, cx + r, cy + r], start=a0, end=a1, fill=col, outline=(255, 255, 255), width=3)

    rich_dir = BASE_DIR / "assets_rich" / "gothic_roulette"
    if (rich_dir / "outer_rim.png").exists():
        img_rgba = img.convert("RGBA")
        box_sz = 520
        rim = Image.open(rich_dir / "outer_rim.png").convert("RGBA").resize((box_sz, box_sz), Image.Resampling.LANCZOS)
        img_rgba.alpha_composite(rim, (cx - box_sz // 2, cy - box_sz // 2))
        if (rich_dir / "center_cap.png").exists():
            cap = Image.open(rich_dir / "center_cap.png").convert("RGBA")
            cw = 116
            ch = int(cap.height * (cw / cap.width))
            img_rgba.alpha_composite(cap.resize((cw, ch), Image.Resampling.LANCZOS), (cx - cw // 2, cy - ch // 2))
        if (rich_dir / "pointer.png").exists():
            ptr = Image.open(rich_dir / "pointer.png").convert("RGBA")
            ph = 96
            pw = max(24, int(ptr.width * (ph / ptr.height)))
            img_rgba.alpha_composite(ptr.resize((pw, ph), Image.Resampling.LANCZOS), (cx - pw // 2, cy - box_sz // 2 - 14))
        img = img_rgba.convert("RGB")
        d = ImageDraw.Draw(img)
    else:
        d.ellipse([cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18], outline=(0, 240, 255), width=8)
        d.ellipse([cx - 52, cy - 52, cx + 52, cy + 52], fill=(15, 23, 42), outline=(253, 224, 71), width=6)
        d.text((cx - 28, cy - 22), "GO", font=_font(34), fill=(253, 224, 71))
        d.polygon([(cx - 24, cy - r - 28), (cx + 24, cy - r - 28), (cx, cy - r + 24)], fill=(255, 42, 133))

    # Feature list on right
    features = [
        "3種類の抽選演出を搭載",
        "・ホイール / スロット / ガチャ",
        "リッチ装飾2種＋全8テーマ",
        "・ゴシック＋ゆめかわクリスタル",
        "重み付け確率＆重複なし除外",
        "・罰ゲーム / 歌枠プリセット付",
        "WebAudio効果音＋紙吹雪演出",
        "商用配信・収益化VTuber OK",
    ]
    y = 395
    for idx, line in enumerate(features):
        is_head = not line.startswith("・")
        col = (253, 224, 71) if is_head else (226, 232, 240)
        fnt = _font(32 if is_head else 27)
        d.text((665, y), line, font=fnt, fill=col)
        y += 56 if is_head else 50

    # Bottom bar
    d.rounded_rectangle([72, 955, 1128, 1120], radius=24, fill=(22, 32, 58), outline=(250, 204, 21), width=4)
    d.text((108, 982), "FREE版 0円 ／ PRO完全版 980円", font=_font(44), fill=(253, 224, 71))
    d.text((108, 1048), "HTMLをOBSブラウザソースに選ぶだけ！購入前にWebデモ体験OK", font=_font(28), fill=(203, 213, 225))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG", optimize=True)


def make_counter_thumbnail(out_path: Path) -> None:
    img = _grad_bg((1200, 1200), (10, 24, 48), (12, 68, 74))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([34, 34, 1166, 1166], radius=36, fill=(10, 18, 32), outline=(56, 189, 248), width=7)

    d.rounded_rectangle([72, 72, 590, 144], radius=32, fill=(14, 165, 233))
    d.text((102, 88), "配信4大機能を1ファイル統合", font=_font(32), fill=(255, 255, 255))
    d.rounded_rectangle([760, 72, 1128, 144], radius=32, fill=(250, 204, 21))
    d.text((792, 88), "無料お試し版あり！", font=_font(32), fill=(15, 23, 42))

    d.text((76, 178), "StreamCounter & Board", font=_font(62), fill=(255, 255, 255))
    d.text((76, 260), "デス数・対戦勝敗・参加型順番待ち・ポモドーロ時計", font=_font(36), fill=(74, 222, 128))

    # 4 mini UI preview tiles (2x2)
    tiles = [
        ("01. デス＆目標カウンター", "DEATH: 42 / 100", "進捗ゲージ＋達成紙吹雪", (239, 68, 68)),
        ("02. 対戦スコア＆連勝", "WIN 12 - LOSE 3", "勝率80% / 5連勝自動表示", (74, 222, 128)),
        ("03. 参加型順番待ちキュー", "プレイ中2名 / 待機4名", "1クリック交代＆回数管理", (168, 85, 247)),
        ("04. ポモドーロ＆時計", "FOCUS 25:00", "作業配信・開始前タイマー", (56, 189, 248)),
    ]
    positions = [(76, 355), (618, 355), (76, 650), (618, 650)]
    for (title, big, sub, col), (x, y) in zip(tiles, positions):
        d.rounded_rectangle([x, y, x + 506, y + 265], radius=24, fill=(18, 28, 48), outline=col, width=5)
        d.text((x + 28, y + 26), title, font=_font(30), fill=col)
        d.text((x + 28, y + 102), big, font=_font(42), fill=(255, 255, 255))
        d.text((x + 28, y + 190), sub, font=_font(26), fill=(203, 213, 225))

    d.rounded_rectangle([72, 955, 1128, 1120], radius=24, fill=(22, 32, 58), outline=(250, 204, 21), width=4)
    d.text((108, 982), "FREE版 0円 ／ PRO完全版 980円（全8テーマ）", font=_font(42), fill=(253, 224, 71))
    d.text((108, 1048), "OBS再起動しても数値が消えない自動保存＋ショートカットキー対応", font=_font(28), fill=(203, 213, 225))
    img.save(out_path, format="PNG", optimize=True)


def make_pack_thumbnail(out_path: Path) -> None:
    img = _grad_bg((1200, 1200), (42, 14, 22), (112, 66, 14))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([34, 34, 1166, 1166], radius=36, fill=(14, 14, 24), outline=(250, 204, 21), width=9)

    d.rounded_rectangle([72, 72, 680, 148], radius=32, fill=(225, 29, 72))
    d.text((104, 88), "単品購入よりお得＋限定特典付き！", font=_font(32), fill=(255, 255, 255))
    d.rounded_rectangle([830, 72, 1128, 148], radius=32, fill=(250, 204, 21))
    d.text((870, 88), "ALL-IN-ONE", font=_font(34), fill=(15, 23, 42))

    d.text((76, 184), "OBS配信者コンプリートパック", font=_font(60), fill=(253, 224, 71))
    d.text((76, 268), "全3種PROウィジェット × 統一8デザインテーマ完全収録", font=_font(34), fill=(255, 255, 255))

    cards = [
        ("収録① StreamWheel PRO（単体 ¥980）", "ホイール・スロット・ガチャ3演出 / 確率重み / 重複なし抽選", (255, 42, 133)),
        ("収録② StreamCounter & Board PRO（単体 ¥980）", "デス数・対戦勝敗＆連勝・参加型キュー・ポモドーロ時計 4-in-1", (56, 189, 248)),
        ("パック限定特典③ StreamTicker & RuleBoard PRO", "初見案内＆ルール自動スライドボード＋ニュース速報風テロップ", (250, 204, 21)),
    ]
    y = 365
    for head, desc, col in cards:
        d.rounded_rectangle([76, y, 1124, y + 168], radius=22, fill=(24, 28, 46), outline=col, width=5)
        d.text((110, y + 26), head, font=_font(35), fill=col)
        d.text((110, y + 92), desc, font=_font(28), fill=(241, 245, 249))
        y += 192

    d.rounded_rectangle([72, 955, 1128, 1120], radius=24, fill=(127, 29, 29), outline=(250, 204, 21), width=5)
    d.text((108, 980), "セット特別価格 1,680円（商用・収益化OK）", font=_font(44), fill=(253, 224, 71))
    d.text((108, 1048), "全ツール同じ8テーマで画面に統一感！インストール不要・完全オフライン", font=_font(27), fill=(255, 255, 255))
    img.save(out_path, format="PNG", optimize=True)


def make_themes_gallery_image(out_path: Path) -> None:
    img = _grad_bg((1200, 1200), (9, 13, 22), (24, 34, 58))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([34, 34, 1166, 1166], radius=36, fill=(10, 15, 28), outline=(56, 189, 248), width=6)
    d.text((84, 76), "全ツール共通・切り替え可能な全8デザインテーマ", font=_font(44), fill=(253, 224, 71))
    d.text((84, 138), "ワンクリックで配信の世界観（サイバー・パステル・和風・レトロ等）を統一！", font=_font(28), fill=(203, 213, 225))

    items = [(k, t) for k, t in THEMES.items() if not t.get("richSkin")]
    for idx, (k, t) in enumerate(items):
        col_i = idx % 2
        row_i = idx // 2
        x = 76 + col_i * 536
        y = 210 + row_i * 228
        border_rgb = _hex(t["border"], (56, 189, 248))
        acc_rgb = _hex(t["accent"], (255, 42, 133))
        acc2_rgb = _hex(t["accent2"], (0, 240, 255))
        card_fill = (250, 244, 248) if k in ("pastel_girly", "cafe_wood", "pop_comic") else (20, 26, 42)
        txt_fill = (40, 26, 36) if k in ("pastel_girly", "cafe_wood", "pop_comic") else (248, 250, 252)

        d.rounded_rectangle([x, y, x + 510, y + 202], radius=22, fill=card_fill, outline=border_rgb, width=6)
        badge_txt = "FREE & PRO" if not t["pro"] else "PRO限定"
        badge_bg = (16, 185, 129) if not t["pro"] else (225, 29, 72)
        d.rounded_rectangle([x + 24, y + 22, x + 190, y + 60], radius=16, fill=badge_bg)
        d.text((x + 40, y + 28), badge_txt, font=_font(22), fill=(255, 255, 255))
        d.text((x + 24, y + 74), t["name"], font=_font(36), fill=txt_fill)

        # Color swatches
        sx = x + 24
        for wc in t["wheel"][:6]:
            d.ellipse([sx, y + 136, sx + 44, y + 180], fill=_hex(wc), outline=border_rgb, width=2)
            sx += 58
        d.rounded_rectangle([x + 390, y + 138, x + 486, y + 178], radius=12, fill=acc_rgb)
        d.rounded_rectangle([x + 390, y + 22, x + 486, y + 60], radius=12, fill=acc2_rgb)

    img.save(out_path, format="PNG", optimize=True)


def make_vote_thumbnail(out_path: Path) -> None:
    """商品④ StreamVote & HypeGauge 1200x1200 BOOTHサムネイル"""
    img = _grad_bg((1200, 1200), (14, 16, 44), (58, 16, 62))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([34, 34, 1166, 1166], radius=36, fill=(10, 15, 30), outline=(236, 72, 153), width=8)

    d.rounded_rectangle([72, 72, 650, 146], radius=32, fill=(236, 72, 153))
    d.text((102, 88), "わんコメ(OneSDK)連携・単体もOK", font=_font(31), fill=(255, 255, 255))
    d.rounded_rectangle([760, 72, 1128, 146], radius=32, fill=(250, 204, 21))
    d.text((792, 88), "無料お試し版あり！", font=_font(32), fill=(15, 23, 42))

    d.text((76, 178), "StreamVote & HypeGauge", font=_font(62), fill=(255, 255, 255))
    d.text((76, 260), "視聴者コメント連動アンケート・応援ゲージ・2陣営VS綱引き", font=_font(34), fill=(0, 240, 255))

    # Visual mock of live poll + hype gauge + VS bar
    # Card 1: Poll
    d.rounded_rectangle([76, 344, 1124, 574], radius=24, fill=(18, 26, 48), outline=(0, 240, 255), width=5)
    d.text((108, 366), "01. 視聴者リアルタイム投票（一人1票制限＆自動締切タイマー）", font=_font(31), fill=(253, 224, 71))
    d.rounded_rectangle([108, 422, 1088, 476], radius=14, fill=(30, 41, 59))
    d.rounded_rectangle([108, 422, 740, 476], radius=14, fill=(236, 72, 153))
    d.text((130, 434), "[1] ホラーゲーム実況", font=_font(28), fill=(255, 255, 255))
    d.text((920, 434), "64% (32票)", font=_font(28), fill=(255, 255, 255))
    d.rounded_rectangle([108, 492, 1088, 546], radius=14, fill=(30, 41, 59))
    d.rounded_rectangle([108, 492, 490, 546], radius=14, fill=(14, 165, 233))
    d.text((130, 504), "[2] 視聴者参加型カスタム", font=_font(28), fill=(255, 255, 255))
    d.text((920, 504), "36% (18票)", font=_font(28), fill=(255, 255, 255))

    # Card 2 & 3 side-by-side
    d.rounded_rectangle([76, 606, 584, 922], radius=24, fill=(18, 26, 48), outline=(250, 204, 21), width=5)
    d.text((104, 632), "02. 応援ハイプゲージ", font=_font(32), fill=(253, 224, 71))
    d.text((104, 690), "100% FEVER!!", font=_font(44), fill=(255, 255, 255))
    d.rounded_rectangle([104, 764, 554, 808], radius=18, fill=(250, 204, 21))
    d.text((104, 830), "「草」「888」やスパチャで上昇！", font=_font(25), fill=(226, 232, 240))
    d.text((104, 868), "満タンで紙吹雪＆ファンファーレ", font=_font(25), fill=(74, 222, 128))

    d.rounded_rectangle([616, 606, 1124, 922], radius=24, fill=(18, 26, 48), outline=(56, 189, 248), width=5)
    d.text((644, 632), "03. 2陣営コメントVS", font=_font(32), fill=(56, 189, 248))
    d.text((644, 694), "58%  VS  42%", font=_font(44), fill=(255, 255, 255))
    d.rounded_rectangle([644, 764, 1094, 808], radius=18, fill=(14, 165, 233))
    d.rounded_rectangle([644, 764, 905, 808], radius=18, fill=(236, 72, 153))
    d.text((644, 830), "きのこvsたけのこ等の綱引き企画", font=_font(25), fill=(226, 232, 240))
    d.text((644, 868), "全8統一テーマ・商用配信OK", font=_font(25), fill=(253, 224, 71))

    d.rounded_rectangle([72, 955, 1128, 1120], radius=24, fill=(22, 32, 58), outline=(250, 204, 21), width=4)
    d.text((108, 982), "FREE版 0円 ／ PRO完全版 1,280円（全3モード）", font=_font(41), fill=(253, 224, 71))
    d.text((108, 1048), "YouTube / Twitch / ツイキャス対応（わんコメ経由）＋単体テスト機能付", font=_font(26), fill=(203, 213, 225))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG", optimize=True)


def build_demo_portal_html(booth_urls: dict) -> str:
    shop_url = booth_urls.get("shop", DEFAULT_BOOTH_URL)
    wheel_url = booth_urls.get("wheel", shop_url)
    counter_url = booth_urls.get("counter", shop_url)
    pack_url = booth_urls.get("pack", shop_url)
    vote_url = booth_urls.get("vote", shop_url)
    tracking = cf_demo_tracking_js("booth-demo-home")
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="google-site-verification" content="4_yP3JlDnuzzBHtKTU6FqpebQdQdnSecojAa_VNk_QQ" />
  <title>OBS配信者向け透過HTML5ウィジェット ライブ体験デモ | StreamTools Studio (BOOTH公式)</title>
  <meta name="description" content="BOOTH配布中のOBSブラウザソース対応・インストール不要ウィジェット（抽選ルーレット・4-in-1デスカウンター＆順番待ち・配信ルールボード）を購入前にブラウザで体験できます。" />
  <link rel="canonical" href="{DEMO_BASE_URL}/" />
  <meta property="og:title" content="OBS配信者向け 透過HTML5ウィジェット ライブ体験デモ" />
  <meta property="og:description" content="ルーレット・スロット・ガチャ・デスカウンター・勝敗・参加型キュー・ポモドーロ時計をブラウザで今すぐ体験！" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{DEMO_BASE_URL}/" />
  <meta property="og:image" content="{SITE_BASE_URL}/ogp/portal.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Hiragino Kaku Gothic ProN', 'Meiryo', sans-serif;
      background: radial-gradient(circle at 20% 10%, #1e293b 0%, #060911 68%);
      color: #f8fafc; line-height: 1.65; min-height: 100vh;
    }}
    .wrap {{ max-width: 1040px; margin: 0 auto; padding: 28px 16px 64px; }}
    .hero {{
      background: linear-gradient(145deg, rgba(15,23,42,0.96), rgba(49,16,74,0.8));
      border: 2px solid #00f0ff; border-radius: 22px; padding: 28px 22px; text-align: center;
      margin-bottom: 26px; box-shadow: 0 14px 36px rgba(0,0,0,0.6);
    }}
    .pill {{
      display: inline-block; background: linear-gradient(90deg, #ff2a85, #f97316);
      color: #fff; font-size: 0.78rem; font-weight: 900; padding: 4px 14px; border-radius: 999px; margin-bottom: 10px;
    }}
    h1 {{ font-size: clamp(1.45rem, 3.6vw, 2.2rem); margin-bottom: 10px; }}
    .lead {{ font-size: 0.92rem; color: #cbd5e1; max-width: 740px; margin: 0 auto 16px; }}
    .grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; margin-bottom: 28px; }}
    @media (max-width: 720px) {{ .grid {{ grid-template-columns: 1fr; }} }}
    .card {{
      background: rgba(15, 23, 42, 0.95); border: 2px solid rgba(56, 189, 248, 0.45);
      border-radius: 18px; padding: 20px; display: flex; flex-direction: column; justify-content: space-between;
    }}
    .card.featured {{ border-color: #fde047; background: linear-gradient(160deg, rgba(42,14,22,0.92), rgba(15,23,42,0.96)); }}
    .demo-gif {{
      width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 12px;
      border: 1.5px solid rgba(56, 189, 248, 0.4); margin-bottom: 12px; display: block;
    }}
    .tag {{ font-size: 0.72rem; font-weight: 900; color: #fde047; margin-bottom: 6px; }}
    .card h2 {{ font-size: 1.15rem; margin-bottom: 8px; color: #fff; }}
    .card p {{ font-size: 0.84rem; color: #cbd5e1; margin-bottom: 12px; }}
    .spec {{ font-size: 0.78rem; color: #94a3b8; margin-bottom: 14px; padding-left: 18px; }}
    .spec li {{ margin-bottom: 4px; }}
    .price {{ font-size: 1.02rem; font-weight: 900; color: #4ade80; margin-bottom: 12px; }}
    .btn {{
      display: block; text-align: center; text-decoration: none; font-weight: 900;
      padding: 11px 14px; border-radius: 12px; font-size: 0.9rem; margin-bottom: 8px;
    }}
    .btn.demo {{ background: linear-gradient(90deg, #00c2ff, #3b82f6); color: #fff; }}
    .btn.buy {{ background: linear-gradient(90deg, #facc15, #f97316); color: #090d16; }}
    .pack-banner {{
      background: linear-gradient(135deg, rgba(127,29,29,0.72), rgba(15,23,42,0.96));
      border: 2.5px solid #fde047; border-radius: 20px; padding: 24px; text-align: center; margin-bottom: 24px;
    }}
    footer {{ text-align: center; font-size: 0.78rem; color: #64748b; margin-top: 28px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hero">
      <span class="pill">🎥 OBS Studio / VTuber・ゲーム実況・雑談配信向け</span>
      <h1>OBS透過 HTML5 配信演出ウィジェット ライブデモ</h1>
      <p class="lead">インストール不要・完全オフライン対応！OBS のブラウザソースに HTML を選ぶだけで即使える配信ツールを、購入前にブラウザ上で全機能お試しいただけます。</p>
      <div style="display:flex;justify-content:center;gap:14px;flex-wrap:wrap;align-items:center;">
        <a href="{shop_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','portal-hero-shop')" style="display:inline-block;background:linear-gradient(90deg,#facc15,#f97316);color:#090d16;font-size:0.86rem;font-weight:900;padding:8px 18px;border-radius:999px;text-decoration:none;">🛒 BOOTH公式ショップを見る &raquo;</a>
        <a href="../index.html" style="color:#38bdf8;font-size:0.82rem;font-weight:800;text-decoration:none;">← 無料Webツール＆ミニゲーム総合ポータルへ</a>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <div>
          <img src="assets/01_streamwheel_demo.gif" alt="StreamWheel PRO 動作プレビューGIF" class="demo-gif" loading="lazy" />
          <div class="tag">🎡 第1弾・人気企画ツール</div>
          <h2>StreamWheel（カスタム抽選ルーレット）</h2>
          <p>罰ゲーム・雑談お題・歌枠・参加型抽選に！滑らかな物理回転＋効果音＆紙吹雪。</p>
          <ul class="spec">
            <li>3演出切替：ホイール / スロット / カプセルガチャ</li>
            <li>統一デザイン全8テーマ（FREE版は2テーマ）</li>
            <li>確率重み付け・当選項目自動除外・企画プリセット</li>
          </ul>
          <div class="price">FREEお試し版 ¥0 ／ PRO完全版 ¥980</div>
        </div>
        <div>
          <a href="wheel/index.html" class="btn demo">▶ ブラウザでライブデモを回す</a>
          <a href="{wheel_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','portal-wheel')" class="btn buy">🛒 BOOTH 商品ページ（無料版あり）</a>
        </div>
      </div>

      <div class="card">
        <div>
          <img src="assets/02_streamcounter_demo.gif" alt="StreamCounter & Board PRO 動作プレビューGIF" class="demo-gif" loading="lazy" />
          <div class="tag">📊 第2弾・毎日使える4-in-1</div>
          <h2>StreamCounter &amp; Board（統合ボード）</h2>
          <p>デスカウンター・対戦勝敗・参加型順番待ち・ポモドーロ時計をこれ1つに統合！</p>
          <ul class="spec">
            <li>デス数／目標進捗ゲージ＋達成時紙吹雪演出</li>
            <li>WIN/LOSE/勝率/連勝スコアボード（FPS・格ゲー）</li>
            <li>参加型順番待ち自動交代キュー＆回数公平管理</li>
          </ul>
          <div class="price">FREEお試し版 ¥0 ／ PRO完全版 ¥980</div>
        </div>
        <div>
          <a href="counter/index.html" class="btn demo">▶ ブラウザで4モードを体験</a>
          <a href="{counter_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','portal-counter')" class="btn buy">🛒 BOOTH 商品ページ（無料版あり）</a>
        </div>
      </div>

      <div class="card featured">
        <div>
          <img src="assets/04_streamvote_demo.gif" alt="StreamVote & HypeGauge PRO 動作プレビューGIF" class="demo-gif" loading="lazy" />
          <div class="tag">🔥 NEW 第4弾・わんコメ連携コメント参加型</div>
          <h2>StreamVote &amp; HypeGauge PRO</h2>
          <p>視聴者コメントでリアルタイム投票・応援ハイプゲージ・2陣営綱引きバトルが動く！</p>
          <ul class="spec">
            <li>わんコメ(OneSDK)公式連携でYouTube/Twitch全対応</li>
            <li>3モード統合：投票 / 応援ハイプゲージ / 2陣営VS</li>
            <li>一人1票制限・スパチャ倍率・満タンFEVER紙吹雪演出</li>
          </ul>
          <div class="price">FREEお試し版 ¥0 ／ PRO完全版 ¥1,280</div>
        </div>
        <div>
          <a href="vote/index.html" class="btn demo">▶ 模擬コメントで今すぐ体験する</a>
          <a href="{vote_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','portal-vote')" class="btn buy">🛒 BOOTH 商品ページを見る</a>
        </div>
      </div>

      <div class="card featured">
        <div>
          <img src="assets/03_completepack_demo.gif" alt="OBS配信者コンプリートパック 動作プレビューGIF" class="demo-gif" loading="lazy" />
          <div class="tag">👑 パック限定特典ウィジェット</div>
          <h2>StreamTicker &amp; RuleBoard PRO</h2>
          <p>初見さん向けルール案内を自動スライド表示＋画面下部ニュース速報風テロップ！</p>
          <ul class="spec">
            <li>複数ルール・告知カードを自動でフェード切替</li>
            <li>スクロール速度・表示レイアウト自由カスタマイズ</li>
            <li>全ツール共通の8デザインテーマで統一感抜群</li>
          </ul>
          <div class="price">コンプリートパック限定収録（¥1,680）</div>
        </div>
        <div>
          <a href="ticker/index.html" class="btn demo">▶ ルールボード＆テロップを体験</a>
          <a href="{pack_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','portal-pack')" class="btn buy">👑 お得なコンプリートパックを見る</a>
        </div>
      </div>
    </div>

    <div class="pack-banner">
      <h2 style="color:#fde047;margin-bottom:8px;">👑 全部入り！OBS配信者コンプリートパック（¥1,680）</h2>
      <p style="font-size:0.88rem;color:#e2e8f0;margin-bottom:14px;">StreamWheel PRO（¥980）＋ StreamCounter &amp; Board PRO（¥980）＋ 限定特典 RuleBoard &amp; Ticker PRO がすべてセット。全ツール8テーマ統一・商用収益化配信OK！</p>
      <a href="{pack_url}" target="_blank" rel="noopener noreferrer" onclick="if(window.boothTrack)window.boothTrack('booth-click','portal-pack-banner')" class="btn buy" style="max-width:360px;margin:0 auto;">🛒 BOOTHでコンプリートパックを入手 &raquo;</a>
    </div>

    <footer>
      <p style="margin-bottom:10px;"><a href="../obs-guides/index.html" style="color:#38bdf8;font-weight:800;text-decoration:none;">📘 OBS配信ツール導入ガイド一覧（ルーレット・参加型・わんコメ連携）を見る &raquo;</a></p>
      <p>StreamTools Studio / OBS Browser Source HTML5 Widgets (商用・収益化VTuber配信利用OK)</p>
    </footer>
  </div>
{tracking}
</body>
</html>
"""


def write_zip(zip_path: Path, files: dict[str, str]) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arcname, content in files.items():
            zf.writestr(arcname, content.encode("utf-8"))


def build_listing_guide() -> str:
    return f"""# BOOTH 出品コピペ完全ガイド（StreamTools Studio 第1弾）

## 0. ショップ基本設定（初期費用 ¥0・月額 ¥0）
- **BOOTH 管理画面**: https://manage.booth.pm/
- **おすすめショップ名**: `StreamTools Studio｜OBS配信ツール工房`
- **ショップ説明文**:
  > インストール不要・OBSのブラウザソースに選ぶだけですぐ使える、背景透過HTML5配信演出ウィジェットを制作しています。商用配信・収益化VTuber様・企業勢様も追加料金なしでご利用いただけます。まずは無料お試し版やWebライブデモからどうぞ！
- **収益試算（BOOTH手数料: `価格 × 5.6% + 45円`）**:
  - `StreamWheel PRO`（¥980）→ 純利益 **¥880 / 本**
  - `StreamCounter & Board PRO`（¥980）→ 純利益 **¥880 / 本**
  - `コンプリートパック`（¥1,680）→ 純利益 **¥1,540 / 本**（月65本で純利益 ¥100,100 達成！）

---

## 商品①：StreamWheel（無料版＋PRO版を1商品ページのバリエーションで登録！）
※無料版（¥0）とPRO版（¥980）を同じ商品ページにバリエーション登録すると、無料DLによる「スキ！」増加でBOOTH検索順位が上がり、PRO版の成約率が大幅に高まります。

- **カテゴリ**: ソフトウェア・ハードウェア（または 素材データ ＞ その他）
- **商品名**:
  `【OBS透過・無料版あり】配信用カスタム抽選ルーレット＆スロット・ガチャ「StreamWheel PRO」全8テーマ・効果音・重み付け対応`
- **サムネイル画像（BOOTHは動くGIF登録対応！）**:
  1枚目: `booth_release/thumbnails/01_streamwheel_thumb.png`
  2枚目（動くプレビューGIF）: `booth_release/thumbnails/01_streamwheel_demo.gif`
  3枚目: `booth_release/thumbnails/04_themes_preview.png`
- **バリエーション設定**:
  1. `FREEお試し版（2テーマ・最大6項目）` — 価格: **`0円`** — ファイル: `booth_release/01_StreamWheel_FREE.zip`
  2. `PRO完全版（全8テーマ・3演出・項目無制限・確率重み＆重複なし）` — 価格: **`980円`** — ファイル: `booth_release/01_StreamWheel_PRO.zip`
- **BOOTH タグ（必ず登録）**:
  `OBS` `OBS素材` `VTuber` `配信素材` `配信ツール` `ルーレット` `抽選` `ブラウザソース` `オーバーレイ` `無料`
- **商品説明文（コピペ用）**:
```text
インストール不要！OBS Studioの「ブラウザソース」にHTMLファイルを選ぶだけで、背景透過の豪華な抽選ルーレットがすぐ使える配信演出ウィジェットです。

▶ 購入前にブラウザで全機能をお試しいただけます（ライブデモ）：
{DEMO_BASE_URL}/wheel/

■ こんな配信企画におすすめ
・罰ゲーム企画 / 雑談トークのお題決め
・歌枠のジャンル・リクエスト抽選
・ゲーム実況の縛りプレイ抽選 / 参加型当選発表

■ FREEお試し版（0円）とPRO完全版（980円）の違い
【FREEお試し版（0円）】
・ホイールルーレット演出＋紙吹雪＆WebAudio効果音
・デザインテーマ2種（ネオンサイバー / パステルガーリー）
・抽選項目 最大6件 / 配信モード（UI自動非表示）

【PRO完全版（980円）】
・3種類の抽選演出をワンクリック切替（ホイール / ドラムロール・スロット / カプセルガチャ）
・世界観に合わせて選べる全8デザインテーマ（ネオン / パステル / レトロ / 和風モダン / カフェ / ダークラグジュアリー / ポップアメコミ / 透過ミニマル）
・項目数無制限 ＆ 確率重み付け（「項目名,重み」で当選確率を自在に調整）
・当たった項目を自動で外す「重複なし抽選」＆ワンクリック復帰
・罰ゲーム / 雑談 / ゲーム縛り / 歌枠の企画プリセット内蔵＋自動保存

■ 動作環境・導入方法
・Windows / Mac の OBS Studio（ブラウザソース・ローカルファイル）対応
・外部サーバーや専用ソフトのインストール不要・完全オフライン動作
・図解入り「README_使い方.html」同梱（OBSの「対話」機能で配信中も簡単操作、Spaceキーで即抽選！）

■ 利用規約（商用・収益化OK）
・YouTube / Twitch / ツイキャス等の収益化配信・動画投稿・企業所属VTuber様も追加料金なしでご利用いただけます。
・クレジット表記は任意です（記載いただける場合は大変励みになります）。
・本データの再配布・転売・自作発言は禁止です。
```

---

## 商品②：StreamCounter & Board（無料版＋PRO版をバリエーション登録！）
- **商品名**:
  `【OBS透過・無料版あり】デスカウンター・対戦勝敗・参加型順番待ち・ポモドーロ時計 4-in-1統合ボード「StreamCounter & Board PRO」全8テーマ`
- **サムネイル画像（BOOTHは動くGIF登録対応！）**:
  1枚目: `booth_release/thumbnails/02_streamcounter_thumb.png`
  2枚目（動くプレビューGIF）: `booth_release/thumbnails/02_streamcounter_demo.gif`
  3枚目: `booth_release/thumbnails/04_themes_preview.png`
- **バリエーション設定**:
  1. `FREEお試し版（デスカウンター＆リアルタイム時計・2テーマ）` — 価格: **`0円`** — ファイル: `booth_release/02_StreamCounterBoard_FREE.zip`
  2. `PRO完全版（全4モード統合・全8テーマ・自動保存）` — 価格: **`980円`** — ファイル: `booth_release/02_StreamCounterBoard_PRO.zip`
- **BOOTH タグ**:
  `OBS` `OBS素材` `VTuber` `配信素材` `デスカウンター` `参加型` `順番待ち` `タイマー` `ポモドーロ` `無料`
- **商品説明文（コピペ用）**:
```text
ゲーム実況・参加型配信・作業配信で毎日使える4つの必須ボードを、インストール不要の1ファイルに統合したOBS透過ウィジェットです。

▶ 購入前にブラウザで全4モードを体験できます（ライブデモ）：
{DEMO_BASE_URL}/counter/

■ PRO完全版で使える4つのモード（1クリック切替）
1. デス＆目標進捗カウンター（進捗ゲージ＋目標達成時の紙吹雪＆ファンファーレ演出）
2. 対戦スコア＆連勝ボード（WIN / LOSE / 勝率％ / 現在連勝＆最高連勝を自動計算）
3. 参加型 順番待ちキュー管理ボード（プレイ定員設定・1クリック交代・参加回数の公平自動カウント）
4. 作業ポモドーロ＆カウントダウン時計（25分作業/5分休憩の自動切替＆チャイムSE）

■ うれしい配信者向け仕様
・OBSを再起動してもカウントや参加リストが消えない自動保存機能
・全8種類の統一デザインテーマ（StreamWheelと並べて画面に統一感！）
・配信モード（操作ボタン自動フェード）＆矢印キーによる爆速カウント操作
・商用利用・収益化配信・企業勢VTuber様もOK！
```

---

## 商品③：OBS配信者コンプリートパック（主力高単価商品！）
- **商品名**:
  `【お得セット＋限定特典】OBS配信者スターター＆企画演出コンプリートパック（ルーレット＋4-in-1カウンター＋自動ルールボード＆テロップ）全8テーマ`
- **サムネイル画像（BOOTHは動くGIF登録対応！）**:
  1枚目: `booth_release/thumbnails/03_completepack_thumb.png`
  2枚目（動くプレビューGIF）: `booth_release/thumbnails/03_completepack_demo.gif`
  3枚目: `booth_release/thumbnails/04_themes_preview.png`
  4枚目: `booth_release/thumbnails/01_streamwheel_thumb.png`
  5枚目: `booth_release/thumbnails/02_streamcounter_thumb.png`
- **価格**: **`1,680円`**（ファイル: `booth_release/03_OBS_Streamer_CompletePack_PRO.zip`）
- **BOOTH タグ**:
  `OBS` `OBS素材` `VTuber` `配信素材` `配信画面` `ルーレット` `デスカウンター` `参加型` `オーバーレイ` `セット`
- **商品説明文（コピペ用）**:
```text
配信の企画・進行・画面演出に必要なOBS透過ウィジェット全3種（PRO完全版）を、すべて統一された全8デザインテーマで収録したお得なコンプリートパックです！

▶ 購入前に全3ツールをブラウザで体験できます（ライブデモ一覧）：
{DEMO_BASE_URL}/

■ パック収録内容（単品合計1,960円＋限定特典 → 特別価格1,680円！）
1. StreamWheel PRO（単体980円）：ホイール・スロット・ガチャ3演出／確率重み／重複なし抽選
2. StreamCounter & Board PRO（単体980円）：デス数・対戦勝敗＆連勝・参加型順番待ちキュー・ポモドーロ時計
3. 【パック限定特典】StreamTicker & RuleBoard PRO：初見さん向け案内・配信ルールを自動スライド切替するボード＆画面下部ニュース速報風スクロールテロップ

■ 全ツール共通の安心設計
・インストール不要・完全オフライン対応（Windows / Mac の OBS Studio ブラウザソース対応）
・全ツールが同じ8テーマ（ネオン/パステル/レトロ/和風/カフェ/ラグジュアリー/ポップ/透過ミニマル）に対応し、配信画面がプロ品質に統一できます
・図解入り導入マニュアル同梱／商用利用・収益化配信OK！
```

---

## 商品④：StreamVote & HypeGauge（NEW! 高単価主力・わんコメ連携コメント参加型！）
※無料版（¥0）とPRO版（¥1,280・純利益 ¥1,163/本）を同じ商品ページのバリエーションで登録してください！

- **カテゴリ**: `素材データ ＞ 素材（その他）`（または `ソフトウェア・ハードウェア`）
- **商品名**:
  `【わんコメ連携・OBS透過・無料版あり】視聴者コメント連動アンケート＆応援ハイプゲージ＆2陣営VS綱引き「StreamVote & HypeGauge PRO」全8テーマ`
- **サムネイル画像**:
  1枚目: `booth_release/thumbnails/05_streamvote_thumb.png`
  2枚目: `booth_release/thumbnails/04_streamvote_demo.gif`
  3枚目: `booth_release/thumbnails/04_themes_preview.png`
- **バリエーション設定**:
  1. `FREEお試し版（わんコメ連携2択アンケート・2テーマ）` — 価格: **`0円`** — ファイル: `booth_release/04_StreamVoteHype_FREE.zip`
  2. `PRO完全版（全3モード統合・4択・応援ゲージ・2陣営VS・全8テーマ）` — 価格: **`1,280円`** — ファイル: `booth_release/04_StreamVoteHype_PRO.zip`
- **BOOTH タグ（必ず登録）**:
  `OBS` `OBS素材` `わんコメ` `OneComme` `VTuber` `配信素材` `コメント連動` `アンケート` `参加型` `無料`
- **商品説明文（コピペ用）**:
```text
コメントビューア「わんコメ（OneComme）」と連携し、YouTube・Twitch・ツイキャス等の視聴者コメントにリアルタイム反応するOBS透過インタラクティブ・ウィジェットです！
※わんコメ未導入でも単体クリック操作や「模擬コメント体験」ですぐ動作確認できます。

▶ 購入前にブラウザで模擬コメント連動を体験できます（ライブデモ）：
{DEMO_BASE_URL}/vote/

■ PRO完全版で使える3大コメント連動モード（1クリック切替）
1. 視聴者リアルタイム投票（最大4択）：チャットで「1」「2」「3」「4」や好きなキーワードを打つだけで棒グラフ＆得票率％が即時更新！一人1票の重複連投防止・締切カウントダウンタイマー・1位表彰の紙吹雪＆ファンファーレ演出付き。
2. 応援ハイプゲージ：「がんばれ」「草」「888」「GG」等の応援コメントやスパチャ／ギフト（倍率設定OK！）でゲージが上昇！100%到達で画面全体紙吹雪＋FEVER TIME発動！
3. 2陣営コメントVS綱引きバトル：「きのこ派 vs たけのこ派」「賛成 vs 反対」など視聴者コメントでゲージを押し合う参加型企画が1分で開始できます。

■ 安心の最新わんコメ仕様対応
・わんコメ公式「OneSDK」（ポート11180）自動接続＋旧WebSocket自動フォールバック搭載
・全8種類の統一デザインテーマ（StreamWheel・StreamCounterと完全にデザイン統一！）
・商用利用・収益化配信・企業勢VTuber様も追加料金なしでご利用いただけます。
```
"""


def build_all_booth_deliverables(booth_urls: dict | None = None) -> dict:
    urls = dict(BOOTH_ITEM_URLS)
    if isinstance(booth_urls, str):
        urls = {k: booth_urls for k in urls}
    elif isinstance(booth_urls, dict):
        urls.update(booth_urls)

    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Build HTML payloads for FREE, PRO, and DEMO (pointing to exact live BOOTH item URLs!)
    wheel_free = build_stream_wheel_html("free", urls["wheel"])
    wheel_pro = build_stream_wheel_html("pro", urls["wheel"])
    wheel_demo = build_stream_wheel_html("demo", urls["wheel"])

    counter_free = build_stream_counter_html("free", urls["counter"])
    counter_pro = build_stream_counter_html("pro", urls["counter"])
    counter_demo = build_stream_counter_html("demo", urls["counter"])

    ticker_pro = build_stream_ticker_html("pro", urls["pack"])
    ticker_demo = build_stream_ticker_html("demo", urls["pack"])

    vote_free = build_stream_vote_html("free", urls["vote"])
    vote_pro = build_stream_vote_html("pro", urls["vote"])
    vote_demo = build_stream_vote_html("demo", urls["vote"])

    # 2. Build offline user guides & 5 BOOTH ZIP packages
    guide_wheel_free = build_offline_guide_html(
        "StreamWheel",
        "FREEお試し版",
        "StreamWheel_FREE.html",
        [
            "OBSの「対話」ウィンドウを開いた状態で <code>Space</code> キーを押すと即座に抽選がスタートします。",
            "<code>H</code> キーまたは右上の「配信モード」ボタンで操作ボタンを半透明化できます。",
            "PRO完全版では全8テーマ・スロット＆ガチャ演出・確率重み付け・重複なし自動除外が解放されます。",
        ],
    )
    guide_wheel_pro = build_offline_guide_html(
        "StreamWheel",
        "PRO完全版",
        "StreamWheel_PRO.html",
        [
            "項目の末尾に <code>,2</code> のようにカンマ＋数字を付けると当選確率の重みを自在に調整できます（例: <code>激レア当たり,1</code> / <code>通常,5</code>）。",
            "「当たった項目を自動で除外」にチェックを入れると重複なし抽選になり、「除外項目を復帰」でいつでも元に戻せます。",
            "OBSの「対話」ウィンドウで <code>Space</code> キーで抽選、<code>H</code> キーでUI表示切替ができます。",
        ],
    )
    guide_counter_free = build_offline_guide_html(
        "StreamCounter & Board",
        "FREEお試し版",
        "StreamCounterBoard_FREE.html",
        [
            "OBSの「対話」ウィンドウで <code>↑</code> キー（+1）/ <code>↓</code> キー（-1）を使って素早くカウント操作できます。",
            "カウント値は自動保存されるため、OBSを再起動しても前回の数値から再開できます。",
        ],
    )
    guide_counter_pro = build_offline_guide_html(
        "StreamCounter & Board",
        "PRO完全版",
        "StreamCounterBoard_PRO.html",
        [
            "設定パネルから4モード（デスカウンター / 対戦勝敗 / 参加型順番待ち / ポモドーロ時計）を切り替えられます。",
            "複数のモードを同時表示したい場合は、このHTMLファイルを別名コピーしてOBSのブラウザソースを2つ追加してください。",
            "参加型キューでは、リスナー名を入力してEnterで追加し、「次の人に交代」ボタン1つでプレイ中と待機列を自動ローテーションできます。",
        ],
    )
    guide_pack = build_offline_guide_html(
        "OBS配信者コンプリートパック（全3種PRO収録）",
        "PRO完全版",
        "StreamWheel_PRO.html / StreamCounterBoard_PRO.html / StreamTickerRuleBoard_PRO.html",
        [
            "3つのHTMLファイル（ルーレット / 4-in-1カウンター / ルールボード＆テロップ）をそれぞれOBSのブラウザソースに追加してください。",
            "全ツール共通の8デザインテーマを同じものに設定するだけで、プロ配信者のような統一感ある画面が完成します。",
            "StreamTickerRuleBoard_PRO.html の設定で「ルールボードのみ」「下部テロップのみ」「両方表示」を自由に選べます。",
        ],
    )
    guide_vote_free = build_offline_guide_html(
        "StreamVote & HypeGauge（わんコメ連携）",
        "FREEお試し版",
        "StreamVoteHype_FREE.html",
        [
            "わんコメ（OneComme）を起動した状態で、OBSの「対話」ウィンドウから右上の「わんコメ未接続」ボタンを押すと OneSDK（ポート11180）へ自動接続されます。",
            "わんコメ無しでも「模擬コメント体験」ボタンや各選択肢クリックで動作確認・手動集計が可能です。",
            "PRO完全版では4択投票・応援ハイプゲージ（スパチャ倍率＆FEVER演出）・2陣営コメントVS綱引き・全8テーマが解放されます。",
        ],
    )
    guide_vote_pro = build_offline_guide_html(
        "StreamVote & HypeGauge（わんコメ連携）",
        "PRO完全版",
        "StreamVoteHype_PRO.html",
        [
            "わんコメ（OneComme）を起動した状態で「わんコメ未接続」ボタン（または設定内の「起動時自動接続」ON）にすると、YouTube / Twitch / ツイキャス等のコメントをリアルタイム集計します。",
            "設定パネルから3モード（リアルタイム投票 / 応援ハイプゲージ / 2陣営コメントVS綱引き）をいつでも切り替えられます。",
            "応援ハイプゲージでは反応ワードに <code>*</code> のみを入力すると全コメント反応モードになり、スパチャ／ギフト受信時は指定倍率で一気にゲージが上昇します。",
        ],
    )

    zips = {
        "01_StreamWheel_FREE.zip": {
            "StreamWheel_FREE.html": wheel_free,
            "README_使い方.html": guide_wheel_free,
        },
        "01_StreamWheel_PRO.zip": {
            "StreamWheel_PRO.html": wheel_pro,
            "README_使い方.html": guide_wheel_pro,
        },
        "02_StreamCounterBoard_FREE.zip": {
            "StreamCounterBoard_FREE.html": counter_free,
            "README_使い方.html": guide_counter_free,
        },
        "02_StreamCounterBoard_PRO.zip": {
            "StreamCounterBoard_PRO.html": counter_pro,
            "README_使い方.html": guide_counter_pro,
        },
        "03_OBS_Streamer_CompletePack_PRO.zip": {
            "StreamWheel_PRO.html": wheel_pro,
            "StreamCounterBoard_PRO.html": counter_pro,
            "StreamTickerRuleBoard_PRO.html": ticker_pro,
            "README_使い方.html": guide_pack,
        },
        "04_StreamVoteHype_FREE.zip": {
            "StreamVoteHype_FREE.html": vote_free,
            "README_使い方.html": guide_vote_free,
        },
        "04_StreamVoteHype_PRO.zip": {
            "StreamVoteHype_PRO.html": vote_pro,
            "README_使い方.html": guide_vote_pro,
        },
    }
    zip_sizes = {}
    for zname, contents in zips.items():
        zp = RELEASE_DIR / zname
        write_zip(zp, contents)
        zip_sizes[zname] = zp.stat().st_size

    # 3. Generate 500x500 shop icon, 1200x1200 BOOTH thumbnails & 720x720 animated promo GIFs
    make_shop_icon(THUMB_DIR / "00_shop_icon.png")
    make_wheel_thumbnail(THUMB_DIR / "01_streamwheel_thumb.png")
    (BASE_DIR / "docs" / "ogp").mkdir(parents=True, exist_ok=True)
    shutil.copy2(THUMB_DIR / "01_streamwheel_thumb.png", BASE_DIR / "docs" / "ogp" / "streamwheel-aaa.png")
    make_counter_thumbnail(THUMB_DIR / "02_streamcounter_thumb.png")
    make_pack_thumbnail(THUMB_DIR / "03_completepack_thumb.png")
    make_themes_gallery_image(THUMB_DIR / "04_themes_preview.png")
    make_vote_thumbnail(THUMB_DIR / "05_streamvote_thumb.png")
    gifs = [
        make_wheel_demo_gif(THUMB_DIR / "01_streamwheel_demo.gif"),
        make_counter_demo_gif(THUMB_DIR / "02_streamcounter_demo.gif"),
        make_pack_demo_gif(THUMB_DIR / "03_completepack_demo.gif"),
        make_vote_demo_gif(THUMB_DIR / "04_streamvote_demo.gif"),
    ]

    # 4. Write listing guide
    guide_md = build_listing_guide()
    (RELEASE_DIR / "BOOTH_LISTING_GUIDE.md").write_text(guide_md, encoding="utf-8", newline="\n")

    # 5. Deploy interactive live demo + GIF previews to both dist/booth-demo and docs/booth-demo
    demo_portal = build_demo_portal_html(urls)
    for target_root in (DIST_DEMO_DIR, DOCS_DEMO_DIR):
        (target_root / "wheel").mkdir(parents=True, exist_ok=True)
        (target_root / "counter").mkdir(parents=True, exist_ok=True)
        (target_root / "ticker").mkdir(parents=True, exist_ok=True)
        (target_root / "vote").mkdir(parents=True, exist_ok=True)
        (target_root / "assets").mkdir(parents=True, exist_ok=True)
        for g in gifs:
            shutil.copy2(THUMB_DIR / g["file"], target_root / "assets" / g["file"])
        (target_root / "index.html").write_text(demo_portal, encoding="utf-8", newline="\n")
        (target_root / "wheel" / "index.html").write_text(wheel_demo, encoding="utf-8", newline="\n")
        (target_root / "counter" / "index.html").write_text(counter_demo, encoding="utf-8", newline="\n")
        (target_root / "ticker" / "index.html").write_text(ticker_demo, encoding="utf-8", newline="\n")
        (target_root / "vote" / "index.html").write_text(vote_demo, encoding="utf-8", newline="\n")

    # 6. Build SEO OBS Guides linking directly to demos and BOOTH items
    guide_urls = build_obs_guides(SITE_BASE_URL, urls, [BASE_DIR / "dist", BASE_DIR / "docs"])

    # 7. Build Global English Storefront, English Live Demos & Bilingual Stripe PRO ZIPs
    stripe_links = load_stripe_links(BASE_DIR / "config" / "stripe_links.json")
    en_urls = build_english_storefront(SITE_BASE_URL, urls, stripe_links, [BASE_DIR / "dist", BASE_DIR / "docs"])

    buy_wheel = stripe_links.get("wheel_usd") or urls["wheel"]
    buy_counter = stripe_links.get("counter_usd") or urls["counter"]
    buy_vote = stripe_links.get("vote_usd") or urls["vote"]
    buy_bundle = stripe_links.get("bundle_usd") or urls["pack"]

    wheel_en_free = build_stream_wheel_en_html("free", buy_wheel)
    wheel_en_pro = build_stream_wheel_en_html("pro", buy_wheel)
    wheel_en_demo = build_stream_wheel_en_html("demo", buy_wheel)

    counter_en_free = build_stream_counter_en_html("free", buy_counter)
    counter_en_pro = build_stream_counter_en_html("pro", buy_counter)
    counter_en_demo = build_stream_counter_en_html("demo", buy_counter)

    vote_en_free = build_stream_vote_en_html("free", buy_vote)
    vote_en_pro = build_stream_vote_en_html("pro", buy_vote)
    vote_en_demo = build_stream_vote_en_html("demo", buy_vote)

    ticker_en_pro = build_stream_ticker_en_html("pro", buy_bundle)
    ticker_en_demo = build_stream_ticker_en_html("demo", buy_bundle)

    en_demo_urls = []
    for target_root in (BASE_DIR / "dist" / "en" / "demo", BASE_DIR / "docs" / "en" / "demo"):
        for slug, payload in (
            ("wheel", wheel_en_demo),
            ("counter", counter_en_demo),
            ("vote", vote_en_demo),
            ("ticker", ticker_en_demo),
        ):
            d = target_root / slug
            d.mkdir(parents=True, exist_ok=True)
            (d / "index.html").write_text(payload, encoding="utf-8", newline="\n")
    for slug in ("wheel", "counter", "vote", "ticker"):
        en_demo_urls.append(f"{SITE_BASE_URL}/en/demo/{slug}/")

    guide_en_wheel = build_offline_guide_html_en(
        "StreamWheel PRO",
        "PRO Edition",
        "StreamWheel_PRO_EN.html",
        [
            "Open OBS <strong>Interact</strong> and press <code>Space</code> anytime to spin.",
            "Add <code>,weight</code> at the end of a line for weighted odds (e.g. <code>Jackpot,1</code> / <code>Common,5</code>).",
            "Enable <em>Auto-remove winner</em> for no-repeat giveaways or marathon subathons.",
        ],
    )
    guide_en_counter = build_offline_guide_html_en(
        "StreamCounter & Board PRO",
        "PRO Edition",
        "StreamCounterBoard_PRO_EN.html",
        [
            "Press <code>↑</code> / <code>↓</code> in OBS Interact to adjust Death Counter rapidly.",
            "Counts, Win/Loss streaks, and Viewer Queue lists auto-save locally even if OBS restarts.",
            "Want two boards on screen at once? Duplicate the HTML file and add a second Browser Source!",
        ],
    )
    guide_en_vote = build_offline_guide_html_en(
        "StreamVote & HypeGauge PRO",
        "PRO Edition",
        "StreamVoteHype_PRO_EN.html",
        [
            "Switch between 4-Option Live Poll, Hype Gauge (FEVER at 100%), and 2-Team VS Battle anytime.",
            "Supports OneComme (OneSDK port 11180) plus 1-click manual testing &amp; built-in live chat simulator.",
        ],
    )
    guide_en_pack = build_offline_guide_html_en(
        "All-In-One OBS Creator Pack PRO",
        "Complete Bundle",
        "StreamWheel_PRO_EN.html / StreamCounterBoard_PRO_EN.html / StreamTickerRuleBoard_PRO_EN.html",
        [
            "Add each HTML file as its own local Browser Source in OBS Studio.",
            "Select the exact same theme across all 3 widgets for a cohesive pro broadcast layout.",
            "Press <code>H</code> to toggle clean Stream Mode.",
        ],
    )

    stripe_pro_dir = RELEASE_DIR / "stripe_pro"
    stripe_pro_dir.mkdir(parents=True, exist_ok=True)
    stripe_zips = {
        "01_StreamWheel_PRO.zip": {
            "StreamWheel_PRO_EN.html": wheel_en_pro,
            "README_HowToUse_EN.html": guide_en_wheel,
            "StreamWheel_PRO_JP.html": wheel_pro,
            "README_使い方_JP.html": guide_wheel_pro,
        },
        "02_StreamCounterBoard_PRO.zip": {
            "StreamCounterBoard_PRO_EN.html": counter_en_pro,
            "README_HowToUse_EN.html": guide_en_counter,
            "StreamCounterBoard_PRO_JP.html": counter_pro,
            "README_使い方_JP.html": guide_counter_pro,
        },
        "04_StreamVoteHype_PRO.zip": {
            "StreamVoteHype_PRO_EN.html": vote_en_pro,
            "README_HowToUse_EN.html": guide_en_vote,
            "StreamVoteHype_PRO_JP.html": vote_pro,
            "README_使い方_JP.html": guide_vote_pro,
        },
        "03_OBS_Streamer_CompletePack_PRO.zip": {
            "StreamWheel_PRO_EN.html": wheel_en_pro,
            "StreamCounterBoard_PRO_EN.html": counter_en_pro,
            "StreamTickerRuleBoard_PRO_EN.html": ticker_en_pro,
            "README_HowToUse_EN.html": guide_en_pack,
            "StreamWheel_PRO_JP.html": wheel_pro,
            "StreamCounterBoard_PRO_JP.html": counter_pro,
            "StreamTickerRuleBoard_PRO_JP.html": ticker_pro,
            "README_使い方_JP.html": guide_pack,
        },
    }
    stripe_zip_sizes = {}
    for zname, contents in stripe_zips.items():
        zp = stripe_pro_dir / zname
        write_zip(zp, contents)
        stripe_zip_sizes[zname] = zp.stat().st_size

    # Also export ONLY FREE editions to booth_release/free_open/ for public GitHub SEO repo
    free_open_dir = RELEASE_DIR / "free_open"
    (free_open_dir / "en").mkdir(parents=True, exist_ok=True)
    (free_open_dir / "jp").mkdir(parents=True, exist_ok=True)
    for fname, txt in (
        ("StreamWheel_FREE_EN.html", wheel_en_free),
        ("StreamCounterBoard_FREE_EN.html", counter_en_free),
        ("StreamVoteHype_FREE_EN.html", vote_en_free),
    ):
        (free_open_dir / "en" / fname).write_text(txt, encoding="utf-8", newline="\n")
    for fname, txt in (
        ("StreamWheel_FREE_JP.html", wheel_free),
        ("StreamCounterBoard_FREE_JP.html", counter_free),
        ("StreamVoteHype_FREE_JP.html", vote_free),
    ):
        (free_open_dir / "jp" / fname).write_text(txt, encoding="utf-8", newline="\n")

    return {
        "zips": zip_sizes,
        "stripe_bilingual_zips": stripe_zip_sizes,
        "thumbnails": sorted(p.name for p in THUMB_DIR.glob("*.png")),
        "gifs": gifs,
        "listing_guide": str(RELEASE_DIR / "BOOTH_LISTING_GUIDE.md"),
        "demo_urls": [
            f"{DEMO_BASE_URL}/",
            f"{DEMO_BASE_URL}/wheel/",
            f"{DEMO_BASE_URL}/counter/",
            f"{DEMO_BASE_URL}/ticker/",
            f"{DEMO_BASE_URL}/vote/",
        ],
        "obs_guide_urls": guide_urls,
        "en_store_urls": en_urls,
        "en_demo_urls": en_demo_urls,
    }


if __name__ == "__main__":
    result = build_all_booth_deliverables()
    print(json.dumps(result, ensure_ascii=False, indent=2))
