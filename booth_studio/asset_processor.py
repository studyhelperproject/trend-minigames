#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automated UI Sprite-Sheet Slicing & Anti-Aliased Alpha Extraction Engine
- Extracts clean transparent RGBA sprites from Figma exports or Nano Banana white/light-gray sprite sheets.
- Supports hollow center extraction (e.g., roulette outer rims, open frames) and anti-aliased edge defringing
  to eliminate white halos over dark OBS Studio scenes.
"""

import base64
import io
import json
from collections import deque
from pathlib import Path
from PIL import Image


def _sample_corner_bg(px: list, w: int, h: int) -> tuple[int, int, int]:
    samples = []
    for y in (0, 1, max(0, h - 2), h - 1):
        for x in (0, 1, max(0, w - 2), w - 1):
            r, g, b, _ = px[y * w + x]
            samples.append((r, g, b))
    rs = sorted(c[0] for c in samples)
    gs = sorted(c[1] for c in samples)
    bs = sorted(c[2] for c in samples)
    mid = len(samples) // 2
    return (rs[mid], gs[mid], bs[mid])


def remove_bg_floodfill(
    img: Image.Image,
    tol: int = 38,
    chroma_max: int = 28,
    hollow_center: bool = False,
    crop_bbox: bool = True,
    pad: int = 2,
) -> Image.Image:
    rgba = img.convert("RGBA")
    w, h = rgba.size
    if w < 4 or h < 4:
        return rgba

    px = list(rgba.getdata())
    bg_r, bg_g, bg_b = _sample_corner_bg(px, w, h)
    tol_sq = tol * tol * 3

    def is_bg_candidate(i: int) -> bool:
        r, g, b, a = px[i]
        if a < 16:
            return True
        chroma = max(r, g, b) - min(r, g, b)
        if chroma > chroma_max:
            return False
        dr = r - bg_r
        dg = g - bg_g
        db = b - bg_b
        return (dr * dr + dg * dg + db * db) <= tol_sq

    visited = bytearray(w * h)
    bg_mask = bytearray(w * h)
    q = deque()

    # Seed from all 4 outer edges
    for x in range(w):
        for y in (0, h - 1):
            idx = y * w + x
            if not visited[idx] and is_bg_candidate(idx):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append(idx)
    for y in range(1, h - 1):
        for x in (0, w - 1):
            idx = y * w + x
            if not visited[idx] and is_bg_candidate(idx):
                visited[idx] = 1
                bg_mask[idx] = 1
                q.append(idx)

    # Seed center for hollow rings / open frames
    if hollow_center:
        cx, cy = w // 2, h // 2
        for dy in range(-6, 7, 3):
            for dx in range(-6, 7, 3):
                sx, sy = cx + dx, cy + dy
                if 0 <= sx < w and 0 <= sy < h:
                    cidx = sy * w + sx
                    if not visited[cidx] and is_bg_candidate(cidx):
                        visited[cidx] = 1
                        bg_mask[cidx] = 1
                        q.append(cidx)

    # 4-connected BFS flood fill
    while q:
        idx = q.popleft()
        x = idx % w
        y = idx // w
        if x > 0:
            n = idx - 1
            if not visited[n] and is_bg_candidate(n):
                visited[n] = 1
                bg_mask[n] = 1
                q.append(n)
        if x + 1 < w:
            n = idx + 1
            if not visited[n] and is_bg_candidate(n):
                visited[n] = 1
                bg_mask[n] = 1
                q.append(n)
        if y > 0:
            n = idx - w
            if not visited[n] and is_bg_candidate(n):
                visited[n] = 1
                bg_mask[n] = 1
                q.append(n)
        if y + 1 < h:
            n = idx + w
            if not visited[n] and is_bg_candidate(n):
                visited[n] = 1
                bg_mask[n] = 1
                q.append(n)

    # Anti-alias 2-ring defringe pass to eliminate light halos over dark OBS scenes
    ring1 = bytearray(w * h)
    for idx in range(w * h):
        if bg_mask[idx]:
            continue
        x = idx % w
        y = idx // w
        if (
            (x > 0 and bg_mask[idx - 1])
            or (x + 1 < w and bg_mask[idx + 1])
            or (y > 0 and bg_mask[idx - w])
            or (y + 1 < h and bg_mask[idx + w])
        ):
            ring1[idx] = 1

    ring2 = bytearray(w * h)
    for idx in range(w * h):
        if bg_mask[idx] or ring1[idx]:
            continue
        x = idx % w
        y = idx // w
        if (
            (x > 0 and ring1[idx - 1])
            or (x + 1 < w and ring1[idx + 1])
            or (y > 0 and ring1[idx - w])
            or (y + 1 < h and ring1[idx + w])
        ):
            ring2[idx] = 1

    out_px = list(px)
    max_edge_dist = (tol * 1.45) * 1.732
    for idx in range(w * h):
        if bg_mask[idx]:
            out_px[idx] = (0, 0, 0, 0)
        elif ring1[idx] or ring2[idx]:
            r, g, b, a = px[idx]
            if a == 0:
                continue
            chroma = max(r, g, b) - min(r, g, b)
            dist = ((r - bg_r) ** 2 + (g - bg_g) ** 2 + (b - bg_b) ** 2) ** 0.5
            # Soften neutral bright edge fringe and un-premultiply bg color spill
            if chroma <= chroma_max + 20 and dist < max_edge_dist:
                frac = min(1.0, max(0.08, dist / max(1.0, max_edge_dist)))
                if ring1[idx]:
                    frac = min(0.82, frac * 0.78)
                new_a = int(round(a * frac))
                alpha_f = max(0.18, new_a / 255.0)
                nr = max(0, min(255, int(round((r - (1.0 - alpha_f) * bg_r) / alpha_f))))
                ng = max(0, min(255, int(round((g - (1.0 - alpha_f) * bg_g) / alpha_f))))
                nb = max(0, min(255, int(round((b - (1.0 - alpha_f) * bg_b) / alpha_f))))
                out_px[idx] = (nr, ng, nb, new_a)

    res = Image.new("RGBA", (w, h))
    res.putdata(out_px)

    if crop_bbox:
        bbox = res.getbbox()
        if bbox:
            x0, y0, x1, y1 = bbox
            x0 = max(0, x0 - pad)
            y0 = max(0, y0 - pad)
            x1 = min(w, x1 + pad)
            y1 = min(h, y1 + pad)
            res = res.crop((x0, y0, x1, y1))
    return res


def keep_largest_island(img: Image.Image, min_pixels: int = 80) -> Image.Image:
    """Keep the largest non-transparent connected component (plus nearby big components) to remove tiny specks."""
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = list(rgba.getdata())
    comp_id = [-1] * (w * h)
    comps = []
    q = deque()

    for start in range(w * h):
        if comp_id[start] != -1 or px[start][3] <= 12:
            continue
        cid = len(comps)
        comp_id[start] = cid
        q.append(start)
        cnt = 0
        while q:
            idx = q.popleft()
            cnt += 1
            x = idx % w
            y = idx // w
            for dy in (-1, 0, 1):
                ny = y + dy
                if not (0 <= ny < h):
                    continue
                for dx in (-1, 0, 1):
                    nx = x + dx
                    if 0 <= nx < w:
                        nidx = ny * w + nx
                        if comp_id[nidx] == -1 and px[nidx][3] > 12:
                            comp_id[nidx] = cid
                            q.append(nidx)
        comps.append(cnt)

    if not comps:
        return rgba
    max_cnt = max(comps)
    # Keep components >= 12% of largest component (keeps subtle sparkles/ribbons while pruning dust)
    thresh = max(min_pixels, int(max_cnt * 0.08))
    out_px = [
        px[i] if (comp_id[i] != -1 and comps[comp_id[i]] >= thresh) else (0, 0, 0, 0)
        for i in range(w * h)
    ]
    res = Image.new("RGBA", (w, h))
    res.putdata(out_px)
    bbox = res.getbbox()
    return res.crop(bbox) if bbox else res


def encode_webp_data_uri(img: Image.Image, max_dim: int = 440, quality: int = 84) -> str:
    w, h = img.size
    scale = min(1.0, max_dim / max(1, w, h))
    if scale < 1.0:
        img = img.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="WEBP", lossless=False, quality=quality, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/webp;base64,{b64}"


def slice_grid_sheet(
    sheet_path: Path,
    grid_specs: list[dict],
    out_dir: Path,
    tol: int = 38,
    chroma_max: int = 28,
) -> dict:
    """
    Slice a clean grid sprite sheet into transparent PNGs + WebP data URIs.
    Each grid_spec: { "name": str, "box_frac": (x0, y0, x1, y1), "hollow": bool, "max_dim": int }
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    sheet = Image.open(sheet_path).convert("RGBA")
    sw, sh = sheet.size
    results = {}
    for spec in grid_specs:
        name = spec["name"]
        fx0, fy0, fx1, fy1 = spec["box_frac"]
        crop = sheet.crop((int(sw * fx0), int(sh * fy0), int(sw * fx1), int(sh * fy1)))
        cleaned = remove_bg_floodfill(
            crop,
            tol=spec.get("tol", tol),
            chroma_max=spec.get("chroma_max", chroma_max),
            hollow_center=bool(spec.get("hollow", False)),
            crop_bbox=True,
        )
        cleaned = keep_largest_island(cleaned)
        png_path = out_dir / f"{name}.png"
        cleaned.save(png_path, format="PNG", optimize=True)
        results[name] = encode_webp_data_uri(cleaned, max_dim=spec.get("max_dim", 420), quality=spec.get("quality", 84))
    return results
