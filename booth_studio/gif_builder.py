# -*- coding: utf-8 -*-
"""
BOOTH商品ギャラリー＆SNS投稿用 アニメーションGIFジェネレーター
- 01_streamwheel_demo.gif (720x720): ルーレット回転→減速→当選＋紙吹雪
- 02_streamcounter_demo.gif (720x720): 4-in-1モード切替＆カウント・交代アニメ
- 03_completepack_demo.gif (720x720): OBS配信画面上での全3種同時動作＋テーマ切替
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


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


def _obs_checker_bg(size: int = 720, c1=(12, 17, 30), c2=(17, 24, 42)) -> Image.Image:
    """OBS透過イメージを想起させるダークチェッカー背景"""
    img = Image.new("RGB", (size, size), c1)
    d = ImageDraw.Draw(img)
    cell = 36
    for y in range(0, size, cell):
        for x in range(0, size, cell):
            if ((x // cell) + (y // cell)) % 2 == 0:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=c2)
    return img


def _save_gif(frames: list, out_path: Path, durations: list) -> dict:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Use adaptive palette quantization per frame for crisp gradients and small file size
    pal_frames = [f.convert("P", palette=Image.Palette.ADAPTIVE, colors=128) for f in frames]
    pal_frames[0].save(
        out_path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    return {"file": out_path.name, "frames": len(frames), "bytes": out_path.stat().st_size}


def make_wheel_demo_gif(out_path: Path) -> dict:
    from booth_studio.video_builder import (
        _build_wheel_disc,
        _fit_rgba,
        _load_rgba,
        _paste_center,
        _text_centered,
    )

    W = 720
    base_g = _obs_checker_bg(W, (12, 14, 24), (19, 23, 38)).convert("RGBA")
    base_k = _obs_checker_bg(W, (26, 20, 44), (36, 26, 58)).convert("RGBA")
    f_badge = _font(19)
    f_title = _font(28)
    f_sub = _font(18)
    f_slice = _font(17)
    f_win = _font(24)

    g_segs = [
        ("デス数+1", (139, 30, 47)),
        ("武器縛り", (75, 29, 63)),
        ("セーフ!", (42, 67, 58)),
        ("語尾プレイ", (120, 53, 15)),
        ("倍プッシュ", (88, 28, 135)),
        ("神救済", (153, 27, 27)),
    ]
    k_segs = [
        ("歌枠1曲!", (244, 114, 182)),
        ("語尾にゃん", (167, 139, 250)),
        ("スクショ枠", (56, 189, 248)),
        ("神引き!", (251, 146, 60)),
        ("セリフ枠", (232, 121, 249)),
        ("もう1回!", (52, 211, 153)),
    ]

    r = 165
    disc_g = _build_wheel_disc(g_segs, r, (230, 180, 110), f_slice)
    disc_k = _build_wheel_disc(k_segs, r, (255, 240, 248), f_slice)

    g_rim = _fit_rgba(_load_rgba("gothic_roulette", "outer_rim.png"), 450, 450)
    g_cap = _fit_rgba(_load_rgba("gothic_roulette", "center_cap.png"), 96, 96)
    g_ptr = _fit_rgba(_load_rgba("gothic_roulette", "pointer.png"), 40, 102)
    g_banner = _fit_rgba(_load_rgba("gothic_roulette", "banner_jackpot.png"), 290, 130)
    g_tl = _fit_rgba(_load_rgba("gothic_roulette", "corner_tl.png"), 88, 88)
    g_tr = g_tl.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    g_bl = g_tl.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    g_br = g_tr.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    k_rim = _fit_rgba(_load_rgba("kawaii_crystal", "outer_rim.png"), 428, 428)
    k_cap = _fit_rgba(_load_rgba("kawaii_crystal", "center_cap.png"), 102, 102)
    k_ptr = _fit_rgba(_load_rgba("kawaii_crystal", "pointer.png"), 56, 108)

    confetti_seeds = [
        (i * 47 % 560 + 80, (i * 29) % 140 + 180, ((i % 7) - 3) * 10, 16 + (i % 5) * 6, k_segs[i % 6][1])
        for i in range(24)
    ]

    frames = []
    durations = []
    spin_steps = 11
    win_steps = 5
    start_angle = -90.0
    target_delta = 690.0  # -90 + 690 = 600 = -120deg -> segment 0 centered at top
    cx, cy = 360, 368

    for phase in range(2):
        is_kawaii = phase == 1
        segs = k_segs if is_kawaii else g_segs
        disc = disc_k if is_kawaii else disc_g
        rim = k_rim if is_kawaii else g_rim
        cap = k_cap if is_kawaii else g_cap
        ptr = k_ptr if is_kawaii else g_ptr
        skin_tag = "SKIN: KAWAII CRYSTAL" if is_kawaii else "SKIN: GOTHIC ROULETTE"

        for idx in range(spin_steps + win_steps):
            img = (base_k if is_kawaii else base_g).copy()
            d = ImageDraw.Draw(img)
            border_col = (244, 114, 182, 235) if is_kawaii else (217, 170, 90, 235)
            d.rounded_rectangle([16, 16, W - 16, W - 16], radius=24, outline=border_col, width=4)

            if not is_kawaii:
                img.alpha_composite(g_tl, (20, 20))
                img.alpha_composite(g_tr, (W - 20 - g_tr.width, 20))
                img.alpha_composite(g_bl, (20, W - 20 - g_bl.height))
                img.alpha_composite(g_br, (W - 20 - g_br.width, W - 20 - g_br.height))

            d = ImageDraw.Draw(img)
            pill_col = (236, 72, 153, 255) if is_kawaii else (185, 28, 28, 255)
            d.rounded_rectangle([40, 32, 336, 70], radius=18, fill=pill_col)
            d.text((54, 41), "OBS透過・WebAudio SE付", font=f_badge, fill=(255, 255, 255, 255))
            d.rounded_rectangle([410, 32, 680, 70], radius=18, fill=(250, 204, 21, 255))
            _text_centered(d, 545, 51, skin_tag, f_badge, (15, 23, 42, 255), shadow=None)

            d.text((40, 80), "StreamWheel PRO", font=f_title, fill=(255, 255, 255, 255))
            d.text((344, 88), "AAA透過スキン＋3演出内蔵", font=f_sub, fill=(249, 168, 212, 255) if is_kawaii else (253, 224, 71, 255))

            celebrating = idx >= spin_steps
            if not celebrating:
                t = idx / (spin_steps - 1)
                rot = start_angle + target_delta * (1.0 - (1.0 - t) ** 3)
            else:
                rot = start_angle + target_delta

            rot_disc = disc.rotate(-rot, resample=Image.Resampling.BICUBIC)
            _paste_center(img, rot_disc, cx, cy)
            _paste_center(img, rim, cx, cy)
            _paste_center(img, cap, cx, cy)
            kick = 10 if (not celebrating and idx % 2 == 1 and idx < spin_steps - 2) else 0
            ptr_draw = ptr.rotate(-kick, resample=Image.Resampling.BICUBIC, expand=True) if kick else ptr
            _paste_center(img, ptr_draw, cx, cy - r - 14)

            if celebrating:
                step = idx - spin_steps
                d = ImageDraw.Draw(img)
                for sx, sy, vx, vy, ccol in confetti_seeds:
                    px, py = sx + vx * step, sy + vy * step
                    if 60 < px < W - 60 and 120 < py < 590:
                        d.rectangle([px, py, px + 9, py + 9], fill=(*ccol, 235))
                if not is_kawaii:
                    _paste_center(img, g_banner, cx, 232)
                d = ImageDraw.Draw(img)
                d.rounded_rectangle([126, 466, W - 126, 530], radius=18, fill=(15, 23, 42, 240), outline=border_col, width=4)
                _text_centered(d, cx, 498, f"当選! {segs[0][0]}", f_win, (253, 224, 71, 255))

            d = ImageDraw.Draw(img)
            d.rounded_rectangle([32, 622, W - 32, 686], radius=16, fill=(20, 30, 54, 242), outline=(56, 189, 248, 255), width=3)
            _text_centered(d, cx, 654, "FREE版 0円 ／ PRO全10テーマ 980円（AAAリッチスキン対応）", f_sub, (253, 224, 71, 255))

            frames.append(img.convert("RGB"))
            durations.append(95 if not celebrating else 240)

    return _save_gif(frames, out_path, durations)


def make_counter_demo_gif(out_path: Path) -> dict:
    W = 720
    base = _obs_checker_bg(W, (10, 20, 36), (14, 28, 48))
    f_badge = _font(20)
    f_title = _font(30)
    f_mode = _font(24)
    f_big = _font(64)
    f_med = _font(32)
    f_sub = _font(21)

    frames = []
    durations = []

    # 4 scenes x 8 frames = 32 frames
    for scene in range(4):
        for step in range(8):
            img = base.copy()
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([18, 18, W - 18, W - 18], radius=24, outline=(56, 189, 248), width=4)

            d.rounded_rectangle([38, 36, 338, 76], radius=18, fill=(14, 165, 233))
            d.text((54, 44), "4大機能を1ファイルに統合", font=f_badge, fill=(255, 255, 255))
            d.rounded_rectangle([476, 36, 682, 76], radius=18, fill=(250, 204, 21))
            d.text((496, 44), f"MODE {scene + 1} / 4", font=f_badge, fill=(15, 23, 42))
            d.text((38, 88), "StreamCounter & Board PRO", font=f_title, fill=(255, 255, 255))

            # Mode tabs
            tabs = ["デス数", "勝敗/連勝", "参加型キュー", "ポモドーロ"]
            tx = 38
            for ti, tname in enumerate(tabs):
                active = ti == scene
                bg = (56, 189, 248) if active else (24, 36, 58)
                fg = (15, 23, 42) if active else (148, 163, 184)
                d.rounded_rectangle([tx, 140, tx + 154, 182], radius=12, fill=bg)
                d.text((tx + 18, 149), tname, font=f_badge, fill=fg)
                tx += 164

            # Main widget card
            d.rounded_rectangle([48, 206, W - 48, 594], radius=24, fill=(15, 23, 42), outline=(74, 222, 128), width=5)

            if scene == 0:
                val = 40 + min(step, 5)
                d.text((84, 234), "DEATH & GOAL COUNTER", font=f_mode, fill=(248, 113, 113))
                d.text((84, 290), f"DEATH : {val} / 50", font=f_big, fill=(255, 255, 255))
                # Progress bar
                d.rounded_rectangle([84, 405, W - 84, 448], radius=16, fill=(30, 41, 59))
                fill_w = int((W - 168) * (val / 50.0))
                d.rounded_rectangle([84, 405, 84 + fill_w, 448], radius=16, fill=(239, 68, 68))
                d.text((84, 476), "↑ / ↓ キーで爆速カウント・OBS再起動でも自動保存", font=f_sub, fill=(203, 213, 225))
                if step >= 5:
                    d.rounded_rectangle([84, 520, 420, 566], radius=14, fill=(22, 163, 74))
                    d.text((104, 530), "+1 カウントアップ演出!", font=f_badge, fill=(255, 255, 255))
            elif scene == 1:
                wins = 11 + (1 if step >= 3 else 0)
                streak = 4 + (1 if step >= 3 else 0)
                rate = int(round(wins / (wins + 3) * 100))
                d.text((84, 234), "WIN / LOSE & STREAK BOARD", font=f_mode, fill=(74, 222, 128))
                d.text((84, 292), f"WIN {wins}  -  LOSE 3", font=f_big, fill=(255, 255, 255))
                d.rounded_rectangle([84, 404, 344, 474], radius=16, fill=(22, 101, 52), outline=(74, 222, 128), width=3)
                d.text((106, 422), f"勝率 {rate}%", font=f_med, fill=(255, 255, 255))
                d.rounded_rectangle([368, 404, W - 84, 474], radius=16, fill=(133, 77, 14), outline=(250, 204, 21), width=3)
                d.text((390, 422), f"現在 {streak} 連勝!", font=f_med, fill=(253, 224, 71))
                d.text((84, 512), "Apex / Valorant / スト6 / ポケモンランクマに最適", font=f_sub, fill=(203, 213, 225))
            elif scene == 2:
                rotated = step >= 4
                playing = ["あおい (1戦目)", "れん (1戦目)"] if not rotated else ["れん (2戦目)", "みく (1戦目)"]
                waiting = ["みく", "たくみ", "ゆい"] if not rotated else ["たくみ", "ゆい", "あおい(済)"]
                d.text((84, 234), "参加型 順番待ちキューボード", font=f_mode, fill=(192, 132, 252))
                d.text((84, 286), "▶ プレイ中 (定員2名)", font=f_sub, fill=(74, 222, 128))
                for idx_p, name in enumerate(playing):
                    y0 = 324 + idx_p * 52
                    d.rounded_rectangle([84, y0, 390, y0 + 42], radius=10, fill=(30, 58, 138))
                    d.text((100, y0 + 8), name, font=f_sub, fill=(255, 255, 255))
                d.text((420, 286), "待機列 (自動ローテ)", font=f_sub, fill=(253, 224, 71))
                for idx_w, name in enumerate(waiting):
                    y0 = 324 + idx_w * 48
                    d.rounded_rectangle([420, y0, W - 84, y0 + 38], radius=10, fill=(30, 41, 59))
                    d.text((436, y0 + 6), f"{idx_w + 1}. {name}", font=f_badge, fill=(226, 232, 240))
                btn_col = (236, 72, 153) if rotated else (124, 58, 237)
                d.rounded_rectangle([84, 502, 410, 558], radius=14, fill=btn_col)
                d.text((108, 516), "1クリックで次の人に交代!" if not rotated else "交代完了! 公平カウント済", font=f_sub, fill=(255, 255, 255))
            else:
                sec = 59 - step
                d.text((84, 234), "POMODORO & STREAM CLOCK", font=f_mode, fill=(56, 189, 248))
                d.text((84, 294), f"FOCUS  24:{sec:02d}", font=f_big, fill=(255, 255, 255))
                d.rounded_rectangle([84, 412, W - 84, 452], radius=16, fill=(30, 41, 59))
                d.rounded_rectangle([84, 412, 84 + int((W - 168) * (0.35 + step * 0.06)), 452], radius=16, fill=(56, 189, 248))
                d.text((84, 488), "作業配信・勉強枠・配信開始前カウントダウンに大活躍", font=f_sub, fill=(203, 213, 225))
                d.text((84, 528), "作業25分 ↔ 休憩5分の自動サイクル＆チャイムSE搭載", font=f_sub, fill=(253, 224, 71))

            d.rounded_rectangle([38, 618, W - 38, 682], radius=16, fill=(20, 30, 54), outline=(250, 204, 21), width=3)
            d.text((64, 636), "FREE版 0円 ／ PRO完全版 980円（全4モード＋全8テーマ）", font=f_sub, fill=(253, 224, 71))

            frames.append(img)
            durations.append(220)

    return _save_gif(frames, out_path, durations)


def make_pack_demo_gif(out_path: Path) -> dict:
    W = 720
    f_badge = _font(19)
    f_title = _font(28)
    f_sub = _font(19)
    f_ticker = _font(22)

    # Cycle 3 distinct unified themes across frames so buyers immediately see theme unity!
    theme_palette = [
        ("テーマ① サイバーネオン", (10, 15, 30), (0, 240, 255), (255, 42, 133), (255, 255, 255)),
        ("テーマ② パステルガーリー", (52, 24, 54), (244, 114, 182), (251, 191, 36), (255, 245, 250)),
        ("テーマ③ 和風モダン", (28, 16, 18), (245, 158, 11), (225, 29, 72), (254, 243, 199)),
    ]

    frames = []
    durations = []
    marquee = "★初見さん歓迎！高評価・チャンネル登録お願いします！ ★参加型は「参加希望」とコメントしてね！ ★配信ルール：ネタバレ・指示コメ禁止   "

    for idx in range(30):
        t_idx = idx // 10
        t_name, bg, border, accent, fg = theme_palette[t_idx]
        img = Image.new("RGB", (W, W), bg)
        d = ImageDraw.Draw(img)

        # Simulated OBS 16:9 Stream Preview Frame
        d.rounded_rectangle([18, 18, W - 18, W - 18], radius=24, outline=border, width=5)
        d.rounded_rectangle([38, 36, 392, 74], radius=16, fill=(225, 29, 72))
        d.text((54, 44), "全3種PRO × 統一8デザインテーマ", font=_font(18), fill=(255, 255, 255))
        d.rounded_rectangle([408, 36, 682, 74], radius=16, fill=(250, 204, 21))
        d.text((424, 44), t_name, font=_font(18), fill=(15, 23, 42))

        d.text((38, 86), "OBS配信者コンプリートパック", font=f_title, fill=(253, 224, 71))

        # OBS Stage mock (x=36..684, y=134..588)
        d.rounded_rectangle([36, 134, 684, 588], radius=20, fill=(16, 22, 36), outline=border, width=3)
        d.text((54, 146), "OBS STUDIO PREVIEW (1920x1080 透過重ね表示イメージ)", font=f_badge, fill=(148, 163, 184))

        # Left widget: mini spinning StreamWheel
        cx, cy, r = 188, 336, 108
        rot = idx * 24
        cols = [accent, border, (139, 92, 246), (16, 185, 129), (245, 158, 11), (236, 72, 153)]
        for si, c in enumerate(cols):
            d.pieslice([cx - r, cy - r, cx + r, cy + r], start=rot + si * 60, end=rot + (si + 1) * 60, fill=c, outline=(255, 255, 255), width=2)
        d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], fill=bg, outline=(253, 224, 71), width=3)
        d.text((104, 456), "① StreamWheel PRO", font=f_badge, fill=fg)

        # Right-top widget: StreamCounter & Queue
        d.rounded_rectangle([332, 188, 662, 324], radius=16, fill=bg, outline=border, width=3)
        d.text((350, 200), "② StreamCounter PRO", font=f_badge, fill=border)
        d.text((350, 236), f"WIN {12 + (idx // 8)} - LOSE 3", font=f_title, fill=fg)
        d.text((350, 282), "参加型待機: 4名 / 自動保存ON", font=f_badge, fill=(74, 222, 128))

        # Right-bottom widget: RuleBoard slide
        slides = [
            ("初見さん大歓迎!", "コメント気軽にどうぞ"),
            ("配信ルール案内", "ネタバレ・鳩行為NG"),
            ("告知・スケジュール", "毎日21時〜ゲーム配信!"),
        ]
        stitle, sdesc = slides[t_idx]
        d.rounded_rectangle([332, 344, 662, 480], radius=16, fill=bg, outline=accent, width=3)
        d.text((350, 356), "③ パック限定 RuleBoard", font=f_badge, fill=(253, 224, 71))
        d.text((350, 392), stitle, font=f_title, fill=fg)
        d.text((350, 438), sdesc, font=f_badge, fill=(203, 213, 225))

        # Bottom scrolling ticker bar inside OBS stage
        d.rounded_rectangle([48, 514, 672, 568], radius=12, fill=bg, outline=border, width=3)
        d.rounded_rectangle([54, 520, 146, 562], radius=8, fill=(225, 29, 72))
        d.text((68, 530), "INFO", font=f_badge, fill=(255, 255, 255))
        # Simulate scrolling text by rotating characters smoothly
        shift = (idx * 2) % len(marquee)
        vis = (marquee[shift:] + marquee[:shift])[:20]
        d.text((160, 528), vis, font=f_ticker, fill=fg)

        # Footer price bar
        d.rounded_rectangle([38, 616, W - 38, 682], radius=16, fill=(127, 29, 29), outline=(250, 204, 21), width=4)
        d.text((62, 634), "パック特別価格 1,680円（全3種PRO収録・商用配信OK）", font=f_sub, fill=(253, 224, 71))

        frames.append(img)
        durations.append(160)

    return _save_gif(frames, out_path, durations)


def make_vote_demo_gif(out_path: Path) -> dict:
    """商品④ StreamVote & HypeGauge（わんコメ連携）720x720 動作プレビューGIF"""
    W = 720
    base = _obs_checker_bg(W, (11, 16, 32), (17, 25, 46))
    f_badge = _font(19)
    f_title = _font(28)
    f_sub = _font(20)
    f_mode = _font(23)
    f_big = _font(46)

    frames = []
    durations = []

    # 3 scenes x 9 frames = 27 frames
    for scene in range(3):
        for step in range(9):
            img = base.copy()
            d = ImageDraw.Draw(img)
            border = (250, 204, 21) if (scene == 1 and step >= 6) else (0, 240, 255)
            d.rounded_rectangle([18, 18, W - 18, W - 18], radius=24, outline=border, width=5)

            d.rounded_rectangle([38, 36, 408, 76], radius=18, fill=(236, 72, 153))
            d.text((54, 45), "わんコメ(OneSDK)連携・単体もOK", font=f_badge, fill=(255, 255, 255))
            d.rounded_rectangle([460, 36, 682, 76], radius=18, fill=(250, 204, 21))
            d.text((482, 45), f"3-IN-1 MODE {scene + 1}/3", font=f_badge, fill=(15, 23, 42))

            d.text((38, 86), "StreamVote & HypeGauge PRO", font=f_title, fill=(255, 255, 255))

            tabs = ["① 視聴者投票", "② 応援ハイプゲージ", "③ 2陣営VS綱引き"]
            tx = 38
            for ti, tname in enumerate(tabs):
                active = ti == scene
                bg = (0, 194, 255) if active else (24, 36, 58)
                fg = (15, 23, 42) if active else (148, 163, 184)
                d.rounded_rectangle([tx, 136, tx + 206, 176], radius=12, fill=bg)
                d.text((tx + 14, 145), tname, font=f_badge, fill=fg)
                tx += 218

            d.rounded_rectangle([42, 198, W - 42, 594], radius=22, fill=(14, 21, 38), outline=border, width=4)

            if scene == 0:
                d.text((70, 222), "次の企画どれがいい？数字コメントで投票！", font=f_mode, fill=(253, 224, 71))
                v1 = 12 + step * 3
                v2 = 10 + step * 2
                v3 = 6 + step
                tot = v1 + v2 + v3
                rows = [
                    ("1", "ホラーゲーム実況", v1, (255, 42, 133)),
                    ("2", "視聴者参加型カスタム", v2, (0, 194, 255)),
                    ("3", "リクエスト歌枠", v3, (139, 92, 246)),
                ]
                y0 = 278
                for key, label, cnt, col in rows:
                    pct = int(round(cnt / tot * 100))
                    d.rounded_rectangle([70, y0, W - 70, y0 + 70], radius=14, fill=(24, 34, 58), outline=col, width=3)
                    bw = max(56, int((W - 140) * (pct / 100.0)))
                    d.rounded_rectangle([70, y0, 70 + bw, y0 + 70], radius=14, fill=col)
                    d.text((92, y0 + 18), f"[{key}] {label}", font=f_sub, fill=(255, 255, 255))
                    d.text((W - 210, y0 + 18), f"{pct}% ({cnt}票)", font=f_sub, fill=(255, 255, 255))
                    y0 += 86
                d.text((70, 546), f"▶ 視聴者コメント自動集計中… 合計 {tot} 票（一人1票制限ON）", font=f_badge, fill=(148, 163, 184))
            elif scene == 1:
                pct = min(100, 40 + step * 10)
                is_fever = pct >= 100
                d.text((70, 222), "コメント＆スパチャで応援ハイプゲージを満タンに！", font=f_mode, fill=(56, 189, 248))
                d.text((70, 272), f"{pct}%", font=f_big, fill=(253, 224, 71) if is_fever else (0, 240, 255))
                d.text((240, 290), f"{int(pct * 0.3)} / 30 pt（ギフトは5倍加算!）", font=f_sub, fill=(226, 232, 240))
                d.rounded_rectangle([70, 354, W - 70, 412], radius=24, fill=(30, 41, 59), outline=border, width=3)
                fw = max(24, int((W - 140) * (pct / 100.0)))
                d.rounded_rectangle([70, 354, 70 + fw, 412], radius=24, fill=(250, 204, 21) if is_fever else (236, 72, 153))
                if is_fever:
                    d.rounded_rectangle([70, 438, W - 70, 514], radius=16, fill=(225, 29, 72), outline=(250, 204, 21), width=4)
                    d.text((130, 460), "100% 達成! FEVER TIME 紙吹雪発動!", font=f_mode, fill=(253, 224, 71))
                else:
                    d.text((70, 452), "反応ワード: 「がんばれ」「草」「888」「GG」「神」", font=f_sub, fill=(203, 213, 225))
                d.text((70, 546), "▶ あおい(ギフト): ナイスプレイ！ +5pt 加算！", font=f_badge, fill=(74, 222, 128))
            else:
                lpct = 46 + (step * 2 if step < 6 else 12)
                rpct = 100 - lpct
                d.text((70, 222), "究極の2択！コメント綱引きリアルタイムバトル", font=f_mode, fill=(253, 224, 71))
                d.text((70, 280), f"きのこ派 {lpct}%", font=_font(31), fill=(251, 113, 133))
                d.text((386, 280), f"{rpct}% たけのこ派", font=_font(31), fill=(56, 189, 248))
                d.rounded_rectangle([70, 352, W - 70, 424], radius=24, fill=(14, 165, 233), outline=(255, 255, 255), width=3)
                lw = int((W - 140) * (lpct / 100.0))
                d.rounded_rectangle([70, 352, 70 + lw, 424], radius=24, fill=(236, 72, 153))
                d.rectangle([70 + lw - 4, 344, 70 + lw + 4, 432], fill=(250, 204, 21))
                d.text((70, 466), "コメントに「きのこ」「たけのこ」と書くだけでゲージが動く！", font=f_sub, fill=(226, 232, 240))
                d.text((70, 546), "▶ れん: きのこ派しか勝たん！ → 左チーム +1票！", font=f_badge, fill=(251, 113, 133))

            d.rounded_rectangle([38, 616, W - 38, 682], radius=16, fill=(20, 30, 54), outline=(250, 204, 21), width=3)
            d.text((54, 635), "FREE版 0円 ／ PRO完全版 1,280円（全3モード＋全8テーマ）", font=f_sub, fill=(253, 224, 71))

            frames.append(img)
            durations.append(220)

    return _save_gif(frames, out_path, durations)
