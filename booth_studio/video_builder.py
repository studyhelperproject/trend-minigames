# -*- coding: utf-8 -*-
"""
9:16 縦型ショート動画（YouTube Shorts / X / TikTok / Reels 用）自動ジェネレーター
- 解像度: 1080x1920, 30fps, 14秒 (420フレーム)
- 実AAAアセット (assets_rich/gothic_roulette & kawaii_crystal) + WebAudio風の44.1kHzクリック/ファンファーレSE合成
- QA用 4フレームコンタクトシート出力
"""

import math
import subprocess
import tempfile
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_RICH_DIR = ROOT_DIR / "assets_rich"
OUT_VIDEO_DIR = ROOT_DIR / "booth_release" / "videos"
QA_STRIP_PATH = Path(
    r"C:\Users\user\.gemini\antigravity\brain\3b195465-1a08-43a9-9327-1f56b3933094\scratch\shorts_qa_strip.png"
)

W, H = 1080, 1920
FPS = 30
DURATION_SEC = 14.0
TOTAL_FRAMES = int(FPS * DURATION_SEC)  # 420
SAMPLE_RATE = 44100


def _font(size: int) -> ImageFont.FreeTypeFont:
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


def _load_rgba(skin: str, filename: str) -> Image.Image:
    return Image.open(ASSETS_RICH_DIR / skin / filename).convert("RGBA")


def _fit_rgba(img: Image.Image, max_w: int, max_h: int) -> Image.Image:
    scale = min(max_w / img.width, max_h / img.height)
    nw = max(1, int(round(img.width * scale)))
    nh = max(1, int(round(img.height * scale)))
    return img.resize((nw, nh), Image.Resampling.LANCZOS)


def _paste_center(canvas: Image.Image, sprite: Image.Image, cx: int, cy: int) -> None:
    x = int(round(cx - sprite.width / 2))
    y = int(round(cy - sprite.height / 2))
    canvas.alpha_composite(sprite, dest=(x, y))


def _text_centered(
    d: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple,
    shadow: tuple = (0, 0, 0, 190),
) -> None:
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = int(round(cx - tw / 2 - bbox[0]))
    ty = int(round(cy - th / 2 - bbox[1]))
    if shadow is not None:
        d.text((tx + 3, ty + 3), text, font=font, fill=shadow)
    d.text((tx, ty), text, font=font, fill=fill)


def _make_checker_bg(c1: tuple, c2: tuple, cell: int = 54) -> Image.Image:
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    yy = np.arange(H)[:, None] // cell
    xx = np.arange(W)[None, :] // cell
    mask = ((yy + xx) % 2) == 0
    arr[:, :] = (*c2, 255)
    arr[mask] = (*c1, 255)
    # Subtle top-to-bottom vignette glow
    grad = np.linspace(0.85, 1.08, H, dtype=np.float32)[:, None, None]
    arr[:, :, :3] = np.clip(arr[:, :, :3].astype(np.float32) * grad, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def _build_wheel_disc(segments: list, radius: int, rim_col: tuple, font: ImageFont.FreeTypeFont) -> Image.Image:
    """静的ルーレット円盤を2xスーパーサンプリングで滑らかに事前レンダリング"""
    ss = 2
    size = radius * 2 * ss
    c = radius * ss
    r = radius * ss - 4
    disc = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)
    n = len(segments)
    seg_deg = 360.0 / n
    for i, (label, fill_col) in enumerate(segments):
        a0 = i * seg_deg
        a1 = a0 + seg_deg
        d.pieslice([c - r, c - r, c + r, c + r], start=a0, end=a1, fill=(*fill_col, 255), outline=(*rim_col, 230), width=5)

    disc = disc.resize((radius * 2, radius * 2), Image.Resampling.LANCZOS)

    # テキストは実寸でクリアに描画 (回転中に横文字/放射方向で見やすく)
    # NOTE: 回転はdisc+文字ごと回すため角度計算を合わせて描画
    txt_layer = Image.new("RGBA", (radius * 2, radius * 2), (0, 0, 0, 0))
    temp_draw = ImageDraw.Draw(txt_layer)
    for i, (label, _) in enumerate(segments):
        mid_deg = i * seg_deg + seg_deg / 2.0
        bbox = temp_draw.textbbox((0, 0), label, font=font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        slice_canvas = Image.new("RGBA", (radius * 2, radius * 2), (0, 0, 0, 0))
        sd = ImageDraw.Draw(slice_canvas)
        sx = int(round(radius + radius * 0.58 - lw / 2 - bbox[0]))
        sy = int(round(radius - lh / 2 - bbox[1]))
        sd.text((sx + 2, sy + 2), label, font=font, fill=(0, 0, 0, 220))
        sd.text((sx, sy), label, font=font, fill=(255, 255, 255, 255))
        slice_canvas = slice_canvas.rotate(-mid_deg, resample=Image.Resampling.BICUBIC)
        txt_layer.alpha_composite(slice_canvas)

    disc.alpha_composite(txt_layer)
    return disc


def _ease_out_quart(t: float) -> float:
    return 1.0 - (1.0 - t) ** 4


def _spin_angle_at(local_t: float, spin_dur: float, start_deg: float, delta_deg: float) -> float:
    if local_t <= 0.0:
        return start_deg
    if local_t >= spin_dur:
        return start_deg + delta_deg
    return start_deg + delta_deg * _ease_out_quart(local_t / spin_dur)


def _synthesize_audio(wav_path: Path, spin_specs: list) -> None:
    """
    44.1kHz ステレオWAV合成:
    - ルーレットの境界通過クリック音
    - 当選停止ファンファーレ和音
    """
    total_samples = int(DURATION_SEC * SAMPLE_RATE)
    buf = np.zeros(total_samples, dtype=np.float32)

    def add_tone(start_s: float, dur_s: float, freq: float, amp: float, decay: float, overtone: float = 0.25):
        i0 = int(start_s * SAMPLE_RATE)
        n = int(dur_s * SAMPLE_RATE)
        if i0 >= total_samples or n <= 0:
            return
        n = min(n, total_samples - i0)
        tt = np.arange(n, dtype=np.float32) / SAMPLE_RATE
        env = np.exp(-decay * tt) * np.minimum(1.0, tt / 0.003)
        sig = np.sin(2.0 * np.pi * freq * tt) + overtone * np.sin(4.0 * np.pi * freq * tt)
        buf[i0 : i0 + n] += amp * env * sig

    # 各フェーズでの境界クリック音を精密計算
    tick_times = []
    for phase_start_s, spin_dur, start_deg, delta_deg, n_segs in spin_specs:
        seg_deg = 360.0 / n_segs
        prev_idx = int(math.floor((start_deg + 90.0) / seg_deg))
        step_dt = 0.002
        t = step_dt
        while t <= spin_dur:
            ang = _spin_angle_at(t, spin_dur, start_deg, delta_deg)
            cur_idx = int(math.floor((ang + 90.0) / seg_deg))
            if cur_idx != prev_idx:
                tick_times.append((phase_start_s + t, t / spin_dur))
                prev_idx = cur_idx
            t += step_dt

    for t_abs, prog in tick_times:
        # 減速終盤ほど少し重みのあるクリック
        freq = 980.0 - 220.0 * prog
        add_tone(t_abs, 0.045, freq, 0.22, 85.0, overtone=0.35)

    # スキン切り替え時の軽快ポップ音 (t=7.0s)
    add_tone(6.98, 0.14, 587.33, 0.18, 22.0, overtone=0.2)
    add_tone(7.05, 0.18, 880.00, 0.20, 18.0, overtone=0.2)

    # 当選停止時のファンファーレ (各フェーズ spin終了時)
    fanfare_notes = [(0.00, 523.25), (0.08, 659.25), (0.16, 783.99), (0.24, 1046.50)]
    for phase_start_s, spin_dur, *_ in spin_specs:
        win_t = phase_start_s + spin_dur
        for offset, freq in fanfare_notes:
            add_tone(win_t + offset, 0.55, freq, 0.20, 6.5, overtone=0.3)

    # リミッター＋16bitステレオPCM
    peak = np.max(np.abs(buf))
    if peak > 0.92:
        buf = buf * (0.92 / peak)
    pcm = (np.clip(buf, -1.0, 1.0) * 32767.0).astype(np.int16)
    stereo = np.column_stack([pcm, pcm]).ravel()

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(stereo.tobytes())


def generate_short_video(lang: str, out_path: Path, capture_strip: bool = False) -> dict:
    is_jp = lang == "jp"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # テキスト設定（日・英）
    if is_jp:
        badge_txt = "OBS透過・ログイン不要・効果音内蔵"
        hook_1 = "OBSにドラッグするだけ！"
        hook_2 = "透過＆SE付き AAA配信ルーレット"
        skin_names = ("SKIN 1/2 : GOTHIC ROULETTE", "SKIN 2/2 : KAWAII CRYSTAL")
        win_prefix = "当選!"
        cta_1 = "無料版 0円 ／ PRO全10テーマ 980円"
        cta_2 = "ライブデモ＆DLは概要欄・プロフへ"
        gothic_segs = [
            ("デス数+1", (139, 30, 47)),
            ("武器縛り", (75, 29, 63)),
            ("セーフ!", (42, 67, 58)),
            ("語尾プレイ", (120, 53, 15)),
            ("倍プッシュ", (88, 28, 135)),
            ("神救済", (153, 27, 27)),
        ]
        kawaii_segs = [
            ("歌枠1曲!", (244, 114, 182)),
            ("語尾にゃん", (167, 139, 250)),
            ("スクショ枠", (56, 189, 248)),
            ("神引き!", (251, 146, 60)),
            ("セリフ枠", (232, 121, 249)),
            ("もう1回!", (52, 211, 153)),
        ]
    else:
        badge_txt = "OBS Transparent • Offline HTML + SFX"
        hook_1 = "Drop 1 HTML into OBS!"
        hook_2 = "Transparent AAA Stream Wheel + SFX"
        skin_names = ("SKIN 1/2 : GOTHIC ROULETTE", "SKIN 2/2 : KAWAII CRYSTAL")
        win_prefix = "WINNER:"
        cta_1 = "FREE Edition + PRO 10 Skins"
        cta_2 = "Try Live Demo — Link in Bio & Desc"
        gothic_segs = [
            ("Death +1", (139, 30, 47)),
            ("No Heal", (75, 29, 63)),
            ("SAFE!", (42, 67, 58)),
            ("Funny Voice", (120, 53, 15)),
            ("2x Stakes", (88, 28, 135)),
            ("Revive!", (153, 27, 27)),
        ]
        kawaii_segs = [
            ("Karaoke!", (244, 114, 182)),
            ("Nyaa~ Mode", (167, 139, 250)),
            ("Screenshot", (56, 189, 248)),
            ("JACKPOT!", (251, 146, 60)),
            ("Voice Line", (232, 121, 249)),
            ("Spin Again", (52, 211, 153)),
        ]

    # フォント読み込み
    f_badge = _font(32)
    f_hook1 = _font(62 if is_jp else 64)
    f_hook2 = _font(44 if is_jp else 42)
    f_skin = _font(30)
    f_slice = _font(28 if is_jp else 25)
    f_win = _font(44)
    f_cta1 = _font(40)
    f_cta2 = _font(31)

    # アセット事前準備
    gothic_rim = _fit_rgba(_load_rgba("gothic_roulette", "outer_rim.png"), 760, 760)
    gothic_cap = _fit_rgba(_load_rgba("gothic_roulette", "center_cap.png"), 160, 160)
    gothic_ptr = _fit_rgba(_load_rgba("gothic_roulette", "pointer.png"), 64, 168)
    gothic_spin = _fit_rgba(_load_rgba("gothic_roulette", "spin_btn.png"), 215, 215)
    gothic_banner = _fit_rgba(_load_rgba("gothic_roulette", "banner_jackpot.png"), 470, 210)
    gothic_tl = _fit_rgba(_load_rgba("gothic_roulette", "corner_tl.png"), 148, 148)
    gothic_tr = gothic_tl.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    gothic_bl = gothic_tl.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    gothic_br = gothic_tr.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    kawaii_rim = _fit_rgba(_load_rgba("kawaii_crystal", "outer_rim.png"), 724, 724)
    kawaii_cap = _fit_rgba(_load_rgba("kawaii_crystal", "center_cap.png"), 172, 172)
    kawaii_ptr = _fit_rgba(_load_rgba("kawaii_crystal", "pointer.png"), 92, 176)
    kawaii_spin = _fit_rgba(_load_rgba("kawaii_crystal", "spin_btn.png"), 380, 152)

    wheel_r = 278
    disc_gothic = _build_wheel_disc(gothic_segs, wheel_r, (230, 180, 110), f_slice)
    disc_kawaii = _build_wheel_disc(kawaii_segs, wheel_r, (255, 240, 248), f_slice)

    bg_gothic = _make_checker_bg((12, 14, 24), (19, 23, 38))
    bg_kawaii = _make_checker_bg((26, 20, 44), (36, 26, 58))

    # ホイール配置（上下セーフゾーン考慮: 下端400px y=1520..1920を完全クリアに保つ）
    wcx, wcy = 540, 785
    spin_btn_cy = 1215

    # スピンパラメータ（どちらのフェーズも index 0 の中心が上端 -90度 に綺麗に停止するよう設計）
    # start=-90度、seg_deg=60度 => index 0中心は rot + 30 = -90 => rot = -120 + 360*k
    # delta = 360*4 - 30 = 1410度 -> stop rot = -90 + 1410 = 1320 (mod 360 = 240 = -120度!)
    spin_dur = 3.8
    start_deg = -90.0
    delta_deg = 1410.0
    spin_specs = [
        (0.0, spin_dur, start_deg, delta_deg, len(gothic_segs)),
        (7.0, spin_dur, start_deg, delta_deg, len(kawaii_segs)),
    ]

    # 紙吹雪パーティクル種
    rng = np.random.default_rng(42)
    confetti_data = [
        (
            float(rng.integers(180, 900)),
            float(rng.integers(520, 820)),
            float(rng.integers(-180, 180)),
            float(rng.integers(120, 360)),
            int(rng.integers(12, 22)),
            tuple(int(c) for c in rng.choice([255, 250, 244, 167, 56], size=3)),
        )
        for _ in range(34)
    ]

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    strip_targets = {int(2.0 * FPS), int(5.5 * FPS), int(9.0 * FPS), int(12.5 * FPS)}
    strip_frames = {}

    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "audio.wav"
        _synthesize_audio(wav_path, spin_specs)

        cmd = [
            ffmpeg_exe,
            "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{W}x{H}",
            "-pix_fmt", "rgb24",
            "-r", str(FPS),
            "-i", "-",
            "-i", str(wav_path),
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "128k",
            "-movflags", "+faststart",
            "-shortest",
            str(out_path),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        prev_seg_g = None
        prev_seg_k = None

        for frame_idx in range(TOTAL_FRAMES):
            t_sec = frame_idx / FPS
            is_phase2 = t_sec >= 7.0
            local_t = t_sec - (7.0 if is_phase2 else 0.0)

            img = (bg_kawaii if is_phase2 else bg_gothic).copy()
            d = ImageDraw.Draw(img)

            # シーンカード枠（OBSキャンバス風）
            card_box = [48, 408, W - 48, 1290]
            card_outline = (244, 114, 182, 210) if is_phase2 else (180, 140, 80, 220)
            d.rounded_rectangle(card_box, radius=32, fill=(10, 12, 22, 165), outline=card_outline, width=5)

            if not is_phase2:
                img.alpha_composite(gothic_tl, (52, 412))
                img.alpha_composite(gothic_tr, (W - 52 - gothic_tr.width, 412))
                img.alpha_composite(gothic_bl, (52, 1290 - gothic_bl.height - 4))
                img.alpha_composite(gothic_br, (W - 52 - gothic_br.width, 1290 - gothic_br.height - 4))

            # 上部フック見出し (y=80..390)
            badge_bg = (236, 72, 153, 255) if is_phase2 else (185, 28, 28, 255)
            d.rounded_rectangle([180, 84, W - 180, 146], radius=31, fill=badge_bg)
            _text_centered(d, 540, 115, badge_txt, f_badge, (255, 255, 255, 255), shadow=None)

            _text_centered(d, 540, 205, hook_1, f_hook1, (253, 224, 71, 255))
            _text_centered(d, 540, 280, hook_2, f_hook2, (248, 250, 252, 255))

            skin_pill_fill = (244, 114, 182, 48) if is_phase2 else (250, 204, 21, 38)
            skin_pill_line = (249, 168, 212, 255) if is_phase2 else (251, 191, 36, 255)
            d.rounded_rectangle([240, 332, W - 240, 386], radius=24, fill=skin_pill_fill, outline=skin_pill_line, width=3)
            _text_centered(d, 540, 359, skin_names[1 if is_phase2 else 0], f_skin, skin_pill_line, shadow=(0, 0, 0, 200))

            # ホイール回転角 & 針キック計算
            rot_deg = _spin_angle_at(local_t, spin_dur, start_deg, delta_deg)
            seg_deg = 60.0
            cur_seg = int(math.floor((rot_deg + 90.0) / seg_deg))
            kick = 0.0
            if local_t < spin_dur:
                if not is_phase2 and prev_seg_g is not None and cur_seg != prev_seg_g:
                    kick = 14.0
                if is_phase2 and prev_seg_k is not None and cur_seg != prev_seg_k:
                    kick = 14.0
            if not is_phase2:
                prev_seg_g = cur_seg
            else:
                prev_seg_k = cur_seg

            disc = disc_kawaii if is_phase2 else disc_gothic
            # PIL Image.rotate は反時計回りが正なので -rot_deg
            rot_disc = disc.rotate(-rot_deg, resample=Image.Resampling.BICUBIC)
            _paste_center(img, rot_disc, wcx, wcy)

            rim = kawaii_rim if is_phase2 else gothic_rim
            cap = kawaii_cap if is_phase2 else gothic_cap
            ptr = kawaii_ptr if is_phase2 else gothic_ptr
            spin_sp = kawaii_spin if is_phase2 else gothic_spin

            _paste_center(img, rim, wcx, wcy)
            _paste_center(img, cap, wcx, wcy)

            if kick != 0.0:
                ptr_draw = ptr.rotate(-kick, resample=Image.Resampling.BICUBIC, expand=True)
            else:
                ptr_draw = ptr
            _paste_center(img, ptr_draw, wcx, wcy - wheel_r - 22)

            # SPIN ボタン (押し込みパルス)
            if 0.05 <= local_t <= 0.25:
                s_btn = spin_sp.resize((int(spin_sp.width * 0.92), int(spin_sp.height * 0.92)), Image.Resampling.LANCZOS)
            else:
                s_btn = spin_sp
            _paste_center(img, s_btn, wcx, spin_btn_cy)

            # 当選後オーバーレイ & 紙吹雪
            if local_t >= spin_dur:
                win_elapsed = local_t - spin_dur
                d = ImageDraw.Draw(img)
                for cx0, cy0, vx, vy, sz, ccol in confetti_data:
                    px = cx0 + vx * win_elapsed
                    py = cy0 + vy * win_elapsed - 160.0 * math.sin(min(math.pi, win_elapsed * 2.2))
                    if 65 < px < W - 65 and 425 < py < 1270:
                        d.rectangle([px, py, px + sz, py + sz], fill=(*ccol, 235))

                win_label = f"{win_prefix} {(kawaii_segs if is_phase2 else gothic_segs)[0][0]}"
                if not is_phase2:
                    # Gothic JACKPOTバナーをホイール上半分に表示、当選ピルは下半分
                    _paste_center(img, gothic_banner, wcx, 540)
                    d = ImageDraw.Draw(img)
                    d.rounded_rectangle([200, 965, W - 200, 1055], radius=24, fill=(18, 12, 20, 238), outline=(250, 204, 21, 255), width=5)
                    _text_centered(d, 540, 1010, win_label, f_win, (253, 224, 71, 255))
                else:
                    d.rounded_rectangle([180, 955, W - 180, 1055], radius=26, fill=(24, 16, 44, 238), outline=(244, 114, 182, 255), width=5)
                    _text_centered(d, 540, 1005, win_label, f_win, (253, 224, 71, 255))

            # 切り替えフラッシュ (6.88s..7.18s)
            if 6.88 <= t_sec <= 7.18:
                alpha = int(round(190 * (1.0 - abs(t_sec - 7.03) / 0.15)))
                alpha = max(0, min(200, alpha))
                flash = Image.new("RGBA", (W, H), (255, 240, 250, alpha))
                img.alpha_composite(flash)

            # 下部CTAカード (y=1315..1495 -> 下端425pxをYouTube Shorts UI用に空ける)
            d = ImageDraw.Draw(img)
            cta_outline = (244, 114, 182, 255) if is_phase2 else (56, 189, 248, 255)
            d.rounded_rectangle([72, 1315, W - 72, 1495], radius=28, fill=(15, 23, 42, 242), outline=cta_outline, width=4)
            _text_centered(d, 540, 1375, cta_1, f_cta1, (253, 224, 71, 255))
            _text_centered(d, 540, 1442, cta_2, f_cta2, (248, 250, 252, 255))

            rgb = img.convert("RGB")
            if capture_strip and frame_idx in strip_targets:
                strip_frames[frame_idx] = rgb.copy()

            proc.stdin.write(rgb.tobytes())

        proc.stdin.close()
        stderr_out = proc.stderr.read().decode("utf-8", errors="ignore")
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg failed ({ret}): {stderr_out[-600:]}")

    if capture_strip and len(strip_frames) == 4:
        QA_STRIP_PATH.parent.mkdir(parents=True, exist_ok=True)
        ordered = [strip_frames[k] for k in sorted(strip_frames)]
        thumb_w, thumb_h = 360, 640
        strip = Image.new("RGB", (thumb_w * 4, thumb_h), (10, 10, 16))
        for idx, fr in enumerate(ordered):
            strip.paste(fr.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS), (idx * thumb_w, 0))
        strip.save(QA_STRIP_PATH, "PNG")

    return {"file": str(out_path), "bytes": out_path.stat().st_size, "frames": TOTAL_FRAMES, "fps": FPS}


def _synthesize_event_audio(wav_path: Path, events: list) -> None:
    """events: list of (start_s, dur_s, freq, amp, decay, overtone)"""
    total_samples = int(DURATION_SEC * SAMPLE_RATE)
    buf = np.zeros(total_samples, dtype=np.float32)
    for start_s, dur_s, freq, amp, decay, overtone in events:
        i0 = int(start_s * SAMPLE_RATE)
        n = int(dur_s * SAMPLE_RATE)
        if i0 >= total_samples or n <= 0:
            continue
        n = min(n, total_samples - i0)
        tt = np.arange(n, dtype=np.float32) / SAMPLE_RATE
        env = np.exp(-decay * tt) * np.minimum(1.0, tt / 0.003)
        sig = np.sin(2.0 * np.pi * freq * tt) + overtone * np.sin(4.0 * np.pi * freq * tt)
        buf[i0 : i0 + n] += amp * env * sig
    peak = np.max(np.abs(buf))
    if peak > 0.92:
        buf = buf * (0.92 / peak)
    pcm = (np.clip(buf, -1.0, 1.0) * 32767.0).astype(np.int16)
    stereo = np.column_stack([pcm, pcm]).ravel()
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(stereo.tobytes())


def _save_qa_strip(strip_frames: dict, strip_path: Path) -> None:
    if len(strip_frames) != 4:
        return
    strip_path.parent.mkdir(parents=True, exist_ok=True)
    ordered = [strip_frames[k] for k in sorted(strip_frames)]
    thumb_w, thumb_h = 360, 640
    strip = Image.new("RGB", (thumb_w * 4, thumb_h), (10, 10, 16))
    for idx, fr in enumerate(ordered):
        strip.paste(fr.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS), (idx * thumb_w, 0))
    strip.save(strip_path, "PNG")


def _encode_frames(out_path: Path, wav_path: Path, frame_iter, strip_targets: set, strip_path: Path = None) -> dict:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
        "-i", "-", "-i", str(wav_path),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest",
        str(out_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    strip_frames = {}
    for frame_idx, rgb in enumerate(frame_iter):
        if strip_path is not None and frame_idx in strip_targets:
            strip_frames[frame_idx] = rgb.copy()
        proc.stdin.write(rgb.tobytes())
    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="ignore")
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed ({ret}): {stderr_out[-600:]}")
    if strip_path is not None:
        _save_qa_strip(strip_frames, strip_path)
    return {"file": str(out_path), "bytes": out_path.stat().st_size, "frames": TOTAL_FRAMES, "fps": FPS}


def _draw_common_chrome(img: Image.Image, badge_txt: str, badge_bg: tuple, hook_1: str, hook_2: str,
                        mode_pill: str, mode_col: tuple, cta_1: str, cta_2: str, cta_outline: tuple,
                        fonts: dict) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([140, 84, W - 140, 146], radius=31, fill=badge_bg)
    _text_centered(d, 540, 115, badge_txt, fonts["badge"], (255, 255, 255, 255), shadow=None)
    _text_centered(d, 540, 205, hook_1, fonts["hook1"], (253, 224, 71, 255))
    _text_centered(d, 540, 280, hook_2, fonts["hook2"], (248, 250, 252, 255))
    d.rounded_rectangle([190, 332, W - 190, 386], radius=24, fill=(15, 23, 42, 255), outline=mode_col, width=3)
    _text_centered(d, 540, 359, mode_pill, fonts["mode"], mode_col, shadow=(0, 0, 0, 200))
    d.rounded_rectangle([72, 1315, W - 72, 1495], radius=28, fill=(15, 23, 42, 242), outline=cta_outline, width=4)
    _text_centered(d, 540, 1375, cta_1, fonts["cta1"], (253, 224, 71, 255))
    _text_centered(d, 540, 1442, cta_2, fonts["cta2"], (248, 250, 252, 255))
    return d


def generate_counter_short_video(lang: str, out_path: Path, capture_strip: bool = False) -> dict:
    is_jp = lang == "jp"
    fonts = {
        "badge": _font(31), "hook1": _font(58 if is_jp else 56), "hook2": _font(42 if is_jp else 39),
        "mode": _font(29), "cta1": _font(39), "cta2": _font(31),
        "big": _font(118), "med": _font(44), "sub": _font(34), "tab": _font(26), "row": _font(36),
    }
    if is_jp:
        badge_txt = "OBS透過・自動保存・ショートカット対応"
        hook_1, hook_2 = "OBSにD&Dするだけ！", "4大配信カウンター統合ボード"
        tabs = ["デス数", "勝敗/連勝", "参加型キュー", "作業タイマー"]
        mode_pills = [
            "MODE 1/4 : DEATH & GOAL COUNTER",
            "MODE 2/4 : WIN / LOSS & STREAK",
            "MODE 3/4 : VIEWER QUEUE ROTATION",
            "MODE 4/4 : POMODORO STREAM TIMER",
        ]
        cta_1, cta_2 = "無料版 0円 ／ PRO 4-in-1 980円", "ライブデモ＆DLは概要欄・プロフへ"
        lbl_death, lbl_streak, lbl_now, lbl_wait, lbl_next, lbl_work = (
            "デス数カウンター", "連勝ストリーク達成！", "プレイ中 (NOW PLAYING)", "待機リスト (QUEUE)",
            "▶ 次の人に交代（1クリック）", "集中セッション（25分）",
        )
        players_init = ["さくら", "れん", "あおい", "かいと", "みお"]
    else:
        badge_txt = "OBS Transparent • Auto-Save • Hotkeys"
        hook_1, hook_2 = "4-in-1 OBS Stream Counter!", "Death, Wins, Queue & Timer"
        tabs = ["Deaths", "Win/Loss", "Queue", "Timer"]
        mode_pills = [
            "MODE 1/4 : DEATH & GOAL COUNTER",
            "MODE 2/4 : WIN / LOSS & STREAK",
            "MODE 3/4 : VIEWER QUEUE ROTATION",
            "MODE 4/4 : POMODORO STREAM TIMER",
        ]
        cta_1, cta_2 = "FREE Edition + PRO 4-in-1 ($9)", "Try Live Demo — Link in Bio & Desc"
        lbl_death, lbl_streak, lbl_now, lbl_wait, lbl_next, lbl_work = (
            "DEATH & GOAL COUNTER", "5 WIN STREAK!!", "NOW PLAYING", "WAITING QUEUE",
            "▶ Next Viewer (1-Click)", "FOCUS SESSION (25m)",
        )
        players_init = ["Sakura", "Ren", "Aoi", "Kaito", "Mio"]

    hud_panel = _fit_rgba(_load_rgba("gothic_roulette", "hud_panel.png"), 880, 270)
    divider = _fit_rgba(_load_rgba("gothic_roulette", "divider.png"), 840, 88)
    g_tl = _fit_rgba(_load_rgba("gothic_roulette", "corner_tl.png"), 128, 128)
    g_tr = g_tl.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    g_bl = g_tl.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    g_br = g_tr.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    bg = _make_checker_bg((10, 16, 28), (15, 24, 42))

    # Audio SE events (mode pop + death ticks + streak chime + queue swap + timer tick)
    events = [
        (0.7, 0.08, 520.0, 0.22, 42.0, 0.25), (1.4, 0.08, 560.0, 0.22, 42.0, 0.25), (2.2, 0.09, 610.0, 0.24, 38.0, 0.25),
        (3.5, 0.14, 700.0, 0.18, 22.0, 0.2),
        (4.3, 0.12, 587.3, 0.20, 18.0, 0.2), (5.0, 0.12, 659.3, 0.22, 18.0, 0.2),
        (5.6, 0.45, 784.0, 0.20, 6.0, 0.3), (5.68, 0.50, 1046.5, 0.22, 6.0, 0.3),
        (7.0, 0.14, 700.0, 0.18, 22.0, 0.2),
        (8.6, 0.12, 880.0, 0.20, 20.0, 0.2), (10.5, 0.14, 700.0, 0.18, 22.0, 0.2),
        (11.5, 0.04, 1200.0, 0.14, 90.0, 0.1), (12.5, 0.04, 1200.0, 0.14, 90.0, 0.1),
    ]

    mode_colors = [(248, 113, 113, 255), (250, 204, 21, 255), (56, 189, 248, 255), (74, 222, 128, 255)]
    strip_targets = {int(2.0 * FPS), int(5.5 * FPS), int(9.0 * FPS), int(12.5 * FPS)}
    strip_path = QA_STRIP_PATH.parent / "counter_qa_strip.png" if capture_strip else None

    def frames():
        for frame_idx in range(TOTAL_FRAMES):
            t_sec = frame_idx / FPS
            mode = min(3, int(t_sec // 3.5))
            lt = t_sec - mode * 3.5
            mcol = mode_colors[mode]
            img = bg.copy()
            d = _draw_common_chrome(
                img, badge_txt, (14, 165, 233, 255), hook_1, hook_2,
                mode_pills[mode], mcol, cta_1, cta_2, mcol, fonts,
            )

            # Card container (y=414..1286)
            d.rounded_rectangle([48, 414, W - 48, 1286], radius=32, fill=(10, 15, 28, 218), outline=mcol, width=5)
            img.alpha_composite(g_tl, (52, 418))
            img.alpha_composite(g_tr, (W - 52 - g_tr.width, 418))
            img.alpha_composite(g_bl, (52, 1286 - g_bl.height - 4))
            img.alpha_composite(g_br, (W - 52 - g_br.width, 1286 - g_br.height - 4))
            d = ImageDraw.Draw(img)

            # Top mode tabs inside card
            tx = 96
            for ti, tname in enumerate(tabs):
                active = ti == mode
                tb_bg = mcol if active else (24, 34, 54, 255)
                tb_fg = (15, 23, 42, 255) if active else (148, 163, 184, 255)
                d.rounded_rectangle([tx, 458, tx + 210, 520], radius=16, fill=tb_bg)
                _text_centered(d, tx + 105, 489, tname, fonts["tab"], tb_fg, shadow=None)
                tx += 226

            _paste_center(img, divider, 540, 565)
            d = ImageDraw.Draw(img)

            if mode == 0:
                deaths = 42 + (1 if lt >= 0.7 else 0) + (1 if lt >= 1.4 else 0) + (1 if lt >= 2.2 else 0)
                _text_centered(d, 540, 645, lbl_death, fonts["med"], (248, 113, 113, 255))
                _paste_center(img, hud_panel, 540, 815)
                d = ImageDraw.Draw(img)
                _text_centered(d, 540, 812, f"{deaths} / 50", fonts["big"], (255, 255, 255, 255))
                # Progress bar
                d.rounded_rectangle([120, 995, W - 120, 1060], radius=30, fill=(30, 41, 59, 255), outline=(248, 113, 113, 255), width=4)
                bw = int((W - 240) * (deaths / 50.0))
                d.rounded_rectangle([120, 995, 120 + bw, 1060], radius=30, fill=(239, 68, 68, 255))
                _text_centered(d, 540, 1140, f"{int(deaths / 50.0 * 100)}%  •  Hotkeys: [↑] +1 / [↓] -1", fonts["sub"], (226, 232, 240, 255))
            elif mode == 1:
                wins = 12 + (1 if lt >= 0.8 else 0) + (1 if lt >= 1.5 else 0) + (1 if lt >= 2.1 else 0)
                streak = 2 + (1 if lt >= 0.8 else 0) + (1 if lt >= 1.5 else 0) + (1 if lt >= 2.1 else 0)
                _text_centered(d, 540, 645, "RANKED MATCH SCORE", fonts["med"], (250, 204, 21, 255))
                _paste_center(img, hud_panel, 540, 815)
                d = ImageDraw.Draw(img)
                _text_centered(d, 540, 812, f"{wins}W  -  4L", fonts["big"], (255, 255, 255, 255))
                badge_outline = (250, 204, 21, 255) if streak >= 5 else (56, 189, 248, 255)
                badge_fill = (180, 83, 9, 235) if streak >= 5 else (30, 41, 59, 235)
                d.rounded_rectangle([180, 990, W - 180, 1086], radius=24, fill=badge_fill, outline=badge_outline, width=5)
                st_txt = lbl_streak if streak >= 5 else f"STREAK: {streak} WINS"
                _text_centered(d, 540, 1038, st_txt, fonts["med"], (253, 224, 71, 255))
                _text_centered(d, 540, 1155, f"WIN RATE: {int(wins / (wins + 4) * 100)}%", fonts["sub"], (226, 232, 240, 255))
            elif mode == 2:
                shifted = 1 if lt >= 1.6 else 0
                cur_p = players_init[shifted]
                wait_list = players_init[shifted + 1 : shifted + 4]
                _text_centered(d, 540, 635, lbl_now, fonts["sub"], (56, 189, 248, 255))
                d.rounded_rectangle([110, 680, W - 110, 785], radius=22, fill=(14, 165, 233, 62), outline=(56, 189, 248, 255), width=4)
                _text_centered(d, 540, 732, f"★  {cur_p}", fonts["med"], (255, 255, 255, 255))
                _text_centered(d, 540, 835, lbl_wait, fonts["sub"], (148, 163, 184, 255))
                for wi, pname in enumerate(wait_list):
                    ry = 875 + wi * 78
                    d.rounded_rectangle([140, ry, W - 140, ry + 64], radius=16, fill=(24, 34, 54, 240), outline=(71, 85, 105, 255), width=2)
                    _text_centered(d, 540, ry + 32, f"{wi + 1}.  {pname}", fonts["row"], (226, 232, 240, 255))
                btn_fill = (250, 204, 21, 255) if 1.45 <= lt <= 1.75 else (14, 165, 233, 255)
                btn_fg = (15, 23, 42, 255)
                d.rounded_rectangle([210, 1135, W - 210, 1212], radius=22, fill=btn_fill)
                _text_centered(d, 540, 1173, lbl_next, fonts["sub"], btn_fg, shadow=None)
            else:
                secs_left = max(0, 25 * 60 - int(lt))
                mm, ss = secs_left // 60, secs_left % 60
                _text_centered(d, 540, 645, lbl_work, fonts["med"], (74, 222, 128, 255))
                # Circular timer ring
                rcx, rcy, rr = 540, 900, 195
                d.ellipse([rcx - rr, rcy - rr, rcx + rr, rcy + rr], outline=(30, 41, 59, 255), width=22)
                frac = secs_left / (25 * 60)
                d.arc([rcx - rr, rcy - rr, rcx + rr, rcy + rr], start=-90, end=-90 + 360 * frac, fill=(74, 222, 128, 255), width=22)
                _text_centered(d, rcx, rcy, f"{mm:02d}:{ss:02d}", _font(96), (255, 255, 255, 255))
                _text_centered(d, 540, 1175, "LocalStorage Auto-Save • Zero Setup", fonts["sub"], (203, 213, 225, 255))

            yield img.convert("RGB")

    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "counter.wav"
        _synthesize_event_audio(wav_path, events)
        return _encode_frames(out_path, wav_path, frames(), strip_targets, strip_path)


def generate_vote_short_video(lang: str, out_path: Path, capture_strip: bool = False) -> dict:
    is_jp = lang == "jp"
    fonts = {
        "badge": _font(30), "hook1": _font(56 if is_jp else 54), "hook2": _font(42 if is_jp else 38),
        "mode": _font(29), "cta1": _font(39), "cta2": _font(31),
        "big": _font(104), "med": _font(42), "sub": _font(31), "tab": _font(26), "row": _font(34),
    }
    if is_jp:
        badge_txt = "わんコメ連携・単体シミュレーション対応"
        hook_1, hook_2 = "わんコメ連携＆単体OK！", "視聴者投票＆ハイプゲージ"
        tabs = ["① 視聴者投票", "② ハイプゲージ", "③ 2陣営VS綱引き"]
        mode_pills = [
            "MODE 1/3 : LIVE CHAT POLL (1-4)",
            "MODE 2/3 : GIFT HYPE GAUGE FEVER",
            "MODE 3/3 : 2-TEAM CHAT VS BATTLE",
        ]
        cta_1, cta_2 = "無料版 0円 ／ PRO 3-in-1 1,280円", "ライブデモ＆DLは概要欄・プロフへ"
        poll_q = "次の企画どれがいい？コメントで投票！"
        poll_rows = [("1", "ホラーゲーム実況", (244, 63, 94)), ("2", "視聴者参加型カスタム", (14, 165, 233)), ("3", "リクエスト歌枠", (168, 85, 247))]
        hype_q = "コメント＆スパチャでゲージを満タンに！"
        fever_txt = "100% 達成! FEVER 紙吹雪発動!!"
        vs_q = "究極の2択！コメント綱引きバトル"
        vs_l, vs_r = "きのこ派", "たけのこ派"
        chat_logs = ["れん: 1 ホラゲー見たい！", "あおい: 2 参加型希望!", "みお: 1 絶対ホラーｗ"]
        hype_log = "あおい (ギフト): ナイス! +5pt 加算！"
        vs_log = "かいと: きのこ派しか勝たん！ → 左+1"
    else:
        badge_txt = "OneComme OneSDK • Offline Simulator"
        hook_1, hook_2 = "Live Chat Poll & Hype Gauge!", "Offline OBS Browser Source"
        tabs = ["1. Live Poll", "2. Hype Gauge", "3. VS Battle"]
        mode_pills = [
            "MODE 1/3 : LIVE CHAT POLL (1-4)",
            "MODE 2/3 : GIFT HYPE GAUGE FEVER",
            "MODE 3/3 : 2-TEAM CHAT VS BATTLE",
        ]
        cta_1, cta_2 = "FREE Edition + PRO 3-in-1 ($12)", "Try Live Demo — Link in Bio & Desc"
        poll_q = "Vote next stream game in chat!"
        poll_rows = [("1", "Horror Game Night", (244, 63, 94)), ("2", "Viewer Customs", (14, 165, 233)), ("3", "Karaoke / Chill", (168, 85, 247))]
        hype_q = "Fill the Hype Gauge with Chat & Gifts!"
        fever_txt = "100% FEVER!! CONFETTI BURST!!"
        vs_q = "2-Team Live Chat Tug-of-War!"
        vs_l, vs_r = "TEAM FIRE", "TEAM ICE"
        chat_logs = ["Ren: 1 horror pls!", "Aoi: 2 customs!", "Mio: 1 let's go!"]
        hype_log = "Aoi (Gift): Let's go! +5pt HYPE!"
        vs_log = "Kaito: Team Fire!! -> Left +1"

    bg = _make_checker_bg((12, 16, 32), (18, 26, 48))
    rng = np.random.default_rng(77)
    confetti = [
        (float(rng.integers(140, 940)), float(rng.integers(560, 900)), float(rng.integers(-170, 170)),
         float(rng.integers(90, 290)), int(rng.integers(12, 22)), tuple(int(c) for c in rng.choice([255, 250, 244, 56, 167], size=3)))
        for _ in range(36)
    ]

    # Audio events (vote ticks + FEVER fanfare at 7.3s + tug hits)
    events = [
        (0.8, 0.06, 660.0, 0.16, 55.0, 0.2), (1.7, 0.06, 740.0, 0.16, 55.0, 0.2), (2.7, 0.06, 820.0, 0.16, 55.0, 0.2),
        (4.6, 0.12, 580.0, 0.18, 24.0, 0.2),
        (5.5, 0.08, 660.0, 0.18, 35.0, 0.2), (6.4, 0.08, 784.0, 0.20, 35.0, 0.2),
        (7.3, 0.50, 523.25, 0.22, 6.0, 0.3), (7.38, 0.50, 659.25, 0.22, 6.0, 0.3),
        (7.46, 0.55, 783.99, 0.22, 6.0, 0.3), (7.54, 0.65, 1046.50, 0.24, 5.5, 0.3),
        (9.3, 0.12, 580.0, 0.18, 24.0, 0.2),
        (10.3, 0.07, 500.0, 0.18, 40.0, 0.2), (11.5, 0.07, 560.0, 0.18, 40.0, 0.2),
    ]
    strip_targets = {int(2.0 * FPS), int(6.0 * FPS), int(8.2 * FPS), int(12.0 * FPS)}
    strip_path = QA_STRIP_PATH.parent / "vote_qa_strip.png" if capture_strip else None
    scene_cols = [(14, 165, 233, 255), (236, 72, 153, 255), (250, 204, 21, 255)]

    def frames():
        for frame_idx in range(TOTAL_FRAMES):
            t_sec = frame_idx / FPS
            scene = 0 if t_sec < 4.6 else (1 if t_sec < 9.3 else 2)
            lt = t_sec - (0.0 if scene == 0 else (4.6 if scene == 1 else 9.3))
            scol = scene_cols[scene]
            if scene == 1 and t_sec >= 7.3:
                scol = (250, 204, 21, 255)
            img = bg.copy()
            d = _draw_common_chrome(
                img, badge_txt, (236, 72, 153, 255), hook_1, hook_2,
                mode_pills[scene], scol, cta_1, cta_2, scol, fonts,
            )

            d.rounded_rectangle([48, 414, W - 48, 1286], radius=32, fill=(10, 15, 30, 224), outline=scol, width=5)

            # Tabs
            tx = 92
            for ti, tname in enumerate(tabs):
                active = ti == scene
                d.rounded_rectangle([tx, 456, tx + 286, 520], radius=16, fill=scol if active else (24, 34, 54, 255))
                _text_centered(d, tx + 143, 488, tname, fonts["tab"], (15, 23, 42, 255) if active else (148, 163, 184, 255), shadow=None)
                tx += 305

            if scene == 0:
                _text_centered(d, 540, 588, poll_q, fonts["med"], (253, 224, 71, 255))
                p = min(1.0, lt / 3.4)
                counts = [int(14 + p * 34), int(10 + p * 18), int(6 + p * 12)]
                tot = sum(counts)
                for idx, ((key, label, col), cnt) in enumerate(zip(poll_rows, counts)):
                    y0 = 665 + idx * 138
                    pct = int(round(cnt / tot * 100))
                    d.rounded_rectangle([96, y0, W - 96, y0 + 106], radius=22, fill=(24, 34, 58, 255), outline=(*col, 255), width=4)
                    bw = max(84, int((W - 192) * (pct / 100.0)))
                    d.rounded_rectangle([96, y0, 96 + bw, y0 + 106], radius=22, fill=(*col, 235))
                    d.text((130, y0 + 30), f"[{key}] {label}", font=fonts["row"], fill=(255, 255, 255, 255))
                    _text_centered(d, W - 210, y0 + 53, f"{pct}% ({cnt})", fonts["row"], (255, 255, 255, 255))
                log_i = min(2, int(lt / 1.2))
                d.rounded_rectangle([96, 1118, W - 96, 1206], radius=18, fill=(20, 30, 54, 240), outline=(56, 189, 248, 220), width=3)
                _text_centered(d, 540, 1162, f"▶ {chat_logs[log_i]}   (Total {tot})", fonts["sub"], (125, 211, 252, 255))
            elif scene == 1:
                _text_centered(d, 540, 588, hype_q, fonts["med"], (125, 211, 252, 255))
                pct = min(100, int(55 + (lt / 2.7) * 45))
                is_fever = pct >= 100
                _text_centered(d, 540, 725, f"{pct}%", fonts["big"], (253, 224, 71, 255) if is_fever else (244, 114, 182, 255))
                d.rounded_rectangle([96, 825, W - 96, 922], radius=46, fill=(30, 41, 59, 255), outline=scol, width=5)
                fw = max(60, int((W - 192) * (pct / 100.0)))
                d.rounded_rectangle([96, 825, 96 + fw, 922], radius=46, fill=(250, 204, 21, 255) if is_fever else (236, 72, 153, 255))
                if is_fever:
                    el = t_sec - 7.3
                    for cx0, cy0, vx, vy, sz, ccol in confetti:
                        px, py = cx0 + vx * el, cy0 + vy * el - 140 * math.sin(min(math.pi, el * 2.4))
                        if 65 < px < W - 65 and 530 < py < 1265:
                            d.rectangle([px, py, px + sz, py + sz], fill=(*ccol, 240))
                    d.rounded_rectangle([120, 968, W - 120, 1068], radius=24, fill=(190, 18, 60, 245), outline=(250, 204, 21, 255), width=5)
                    _text_centered(d, 540, 1018, fever_txt, fonts["med"], (253, 224, 71, 255))
                d.rounded_rectangle([96, 1122, W - 96, 1210], radius=18, fill=(20, 30, 54, 240), outline=(74, 222, 128, 220), width=3)
                _text_centered(d, 540, 1166, f"▶ {hype_log}", fonts["sub"], (134, 239, 172, 255))
            else:
                _text_centered(d, 540, 588, vs_q, fonts["med"], (253, 224, 71, 255))
                lpct = min(64, int(48 + lt * 4.5 + 3.0 * math.sin(lt * 5.0)))
                rpct = 100 - lpct
                _text_centered(d, 280, 745, f"{vs_l} {lpct}%", fonts["med"], (251, 113, 133, 255))
                _text_centered(d, 800, 745, f"{rpct}% {vs_r}", fonts["med"], (56, 189, 248, 255))
                d.rounded_rectangle([96, 815, W - 96, 935], radius=48, fill=(14, 165, 233, 255), outline=(255, 255, 255, 255), width=5)
                lw = int((W - 192) * (lpct / 100.0))
                d.rounded_rectangle([96, 815, 96 + lw, 935], radius=48, fill=(236, 72, 153, 255))
                d.rectangle([96 + lw - 6, 802, 96 + lw + 6, 948], fill=(250, 204, 21, 255))
                _text_centered(d, 540, 1020, "VS", _font(64), (253, 224, 71, 255))
                d.rounded_rectangle([96, 1122, W - 96, 1210], radius=18, fill=(20, 30, 54, 240), outline=(251, 113, 133, 220), width=3)
                _text_centered(d, 540, 1166, f"▶ {vs_log}", fonts["sub"], (253, 164, 175, 255))

            yield img.convert("RGB")

    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "vote.wav"
        _synthesize_event_audio(wav_path, events)
        return _encode_frames(out_path, wav_path, frames(), strip_targets, strip_path)


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Generate 9:16 OBS widget Shorts videos")
    parser.add_argument("--only", default="all", help="all または wheel,counter,vote のカンマ区切り")
    args = parser.parse_args()
    targets = {"wheel", "counter", "vote"} if args.only == "all" else {t.strip() for t in args.only.split(",")}

    if "wheel" in targets:
        print("WHEEL_JP:", generate_short_video("jp", OUT_VIDEO_DIR / "01_streamwheel_jp_short.mp4", capture_strip=True))
        print("WHEEL_EN:", generate_short_video("en", OUT_VIDEO_DIR / "02_streamwheel_en_short.mp4", capture_strip=False))
    if "counter" in targets:
        print("COUNTER_JP:", generate_counter_short_video("jp", OUT_VIDEO_DIR / "03_streamcounter_jp_short.mp4", capture_strip=True))
        print("COUNTER_EN:", generate_counter_short_video("en", OUT_VIDEO_DIR / "04_streamcounter_en_short.mp4", capture_strip=False))
    if "vote" in targets:
        print("VOTE_JP:", generate_vote_short_video("jp", OUT_VIDEO_DIR / "05_streamvote_jp_short.mp4", capture_strip=True))
        print("VOTE_EN:", generate_vote_short_video("en", OUT_VIDEO_DIR / "06_streamvote_en_short.mp4", capture_strip=False))


if __name__ == "__main__":
    main()
