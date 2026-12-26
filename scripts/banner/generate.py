#!/usr/bin/env python3
"""
Generate the animated GitHub profile banner.

Layout : info LEFT  |  dithered portrait RIGHT
Palette: GitHub dark base  +  purple accents  +  green status
         No blue. Purple only on decorative details.

Run from the repo root:
    python scripts/banner/generate.py
"""
from __future__ import annotations

import html
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

ROOT   = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets/source/avatar.png"
ASSETS = ROOT / "assets"
LOGOS  = Path(__file__).resolve().parent / "logos"
DATA   = Path(__file__).resolve().parent / "data"

W, H            = 1180, 500
LOOP_SECONDS    = 14.2
INTRO_SECONDS   = 3.2
TRAVELLER_COUNT = 900
SEED            = 271828

# ── content ───────────────────────────────────────────────────────────────────
NAME    = "Angel Jeremias"
SURNAME = "Avellaneda"
TAGLINE = "Software Dev  ·  XR  ·  Game Dev  ·  AI"
HANDLE  = "AngelJeremiasAvellaneda"
USER    = "avellaneda@uc"          # fake shell user@host shown in prompt

INFO_ROWS = [
    ("university", "Universidad Continental"),
    ("location",   "Huancayo, Junin · Peru"),
    ("status",     "Learning + Building + Exploring"),
    ("web",        "React · Next.js · Node.js"),
    ("mobile",     "Android · Kotlin"),
    ("xr",         "Unity · OpenXR · Meta Quest"),
    ("ai",         "TensorFlow · PyTorch"),
    ("infra",      "Docker · AWS · Linux · Git"),
    ("open",       "Practicas · Junior · Hackathons"),
]

# ── palette ───────────────────────────────────────────────────────────────────
# GitHub dark base, purple accents, green status. No blue.
THEMES = {
    "dark": {
        "bg":       "#0d1117",   # GitHub canvas default
        "panel":    "#161b22",   # GitHub canvas overlay
        "panel2":   "#1c2128",   # slightly lighter panel
        "border":   "#30363d",   # GitHub border default
        "muted":    "#6e7681",   # GitHub fg muted
        "text":     "#c9d1d9",   # GitHub fg default
        "bright":   "#e6edf3",   # GitHub fg emphasis
        "purple":   "#a78bfa",   # purple accent (keys, brackets, prompt)
        "purple2":  "#7c5cbf",   # darker purple for dots / subtle
        "green":    "#3fb950",   # GitHub success green
        "red":      "#ff4d5a",   # LIVE dot
        "shadow":   "#010409",
    },
    "light": {
        "bg":       "#ffffff",
        "panel":    "#f6f8fa",
        "panel2":   "#eaeef2",
        "border":   "#d0d7de",
        "muted":    "#57606a",
        "text":     "#24292f",
        "bright":   "#1f2328",
        "purple":   "#6d28d9",
        "purple2":  "#8b5cf6",
        "green":    "#1a7f37",
        "red":      "#cf222e",
        "shadow":   "#c8d1da",
    },
}

FONT_MONO = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',monospace"
FONT_SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


# ── silhouettes ───────────────────────────────────────────────────────────────

def make_logos() -> dict[str, Image.Image]:
    LOGOS.mkdir(parents=True, exist_ok=True)
    size = 400
    logos: dict[str, Image.Image] = {}

    # </> code
    code = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(code)
    sw = 42
    d.line([(154,  95), ( 66, 200), (154, 305)], fill="black", width=sw, joint="curve")
    d.line([(246,  95), (334, 200), (246, 305)], fill="black", width=sw, joint="curve")
    d.line([(225,  72), (174, 328)],             fill="black", width=sw)
    logos["code"] = code

    # Unity hexagon ring with spokes
    unity = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(unity)
    outer = [(200 + 155*math.cos(math.radians(i*60-30)),
              200 + 155*math.sin(math.radians(i*60-30))) for i in range(6)]
    inner = [(200 +  95*math.cos(math.radians(i*60-30)),
              200 +  95*math.sin(math.radians(i*60-30))) for i in range(6)]
    d.polygon(outer, fill="black")
    d.polygon(inner, fill=(0, 0, 0, 0))
    for i in range(3):
        a = math.radians(i*120 - 90)
        d.line([(200, 200), (int(200+93*math.cos(a)), int(200+93*math.sin(a)))],
               fill="black", width=14)
    d.ellipse((180, 180, 220, 220), fill="black")
    logos["unity"] = unity

    # XR visor
    xr = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(xr)
    d.rounded_rectangle([ 50, 140, 350, 260], radius=40, fill="black")
    d.ellipse([70, 155, 185, 245],  fill=(0, 0, 0, 0))
    d.ellipse([215, 155, 330, 245], fill=(0, 0, 0, 0))
    d.rectangle([185, 185, 215, 215], fill="black")
    d.rounded_rectangle([160, 95, 240, 145], radius=12, fill="black")
    logos["xr"] = xr

    for name, img in logos.items():
        img.save(LOGOS / f"{name}.png", optimize=True)
    return logos


# ── dithering ─────────────────────────────────────────────────────────────────

def floyd_steinberg(gray: np.ndarray) -> np.ndarray:
    work = gray.astype(np.float32) / 255.0
    out  = np.zeros_like(work, dtype=bool)
    h_, w_ = work.shape
    for y in range(h_):
        ltr = y % 2 == 0
        xs  = range(w_) if ltr else range(w_ - 1, -1, -1)
        d_  = 1 if ltr else -1
        for x in xs:
            old = work[y, x]
            new = 1.0 if old >= 0.5 else 0.0
            out[y, x] = bool(new)
            err = old - new
            nx = x + d_
            if 0 <= nx < w_:
                work[y, nx] += err * 7 / 16
            if y + 1 < h_:
                if 0 <= x - d_ < w_:
                    work[y+1, x-d_] += err * 3 / 16
                work[y+1, x] += err * 5 / 16
                if 0 <= nx < w_:
                    work[y+1, nx] += err * 1 / 16
    return out


def portrait_points(theme: str, rng: np.random.Generator) -> np.ndarray:
    source = Image.open(SOURCE).convert("RGBA")
    w_, h_ = source.size
    crop   = source.crop((int(w_*0.07), 0, int(w_*0.93), int(h_*0.90)))
    crop   = crop.resize((300, 340), Image.Resampling.LANCZOS)

    mask_img = Image.new("L", crop.size, 0)
    md = ImageDraw.Draw(mask_img)
    md.ellipse([10, 5, 290, 335], fill=255)
    mask_img = mask_img.filter(ImageFilter.GaussianBlur(14))
    alpha    = np.asarray(mask_img, dtype=np.float32) / 255.0

    rgb = crop.convert("RGB")
    if theme == "dark":
        lum  = np.asarray(ImageOps.grayscale(rgb), dtype=np.float32)
        prep = Image.fromarray(np.uint8(np.clip(lum * alpha, 0, 255)), "L")
        prep = ImageOps.equalize(prep, mask=mask_img)
        select_lit = True
    else:
        prep = ImageOps.autocontrast(ImageOps.grayscale(rgb), cutoff=1)
        select_lit = False

    prep   = ImageEnhance.Contrast(prep).enhance(1.4)
    prep   = prep.filter(ImageFilter.UnsharpMask(radius=2, percent=180, threshold=1))
    bits   = floyd_steinberg(np.asarray(prep))
    active = bits if select_lit else ~bits
    if theme == "dark":
        active &= alpha > 0.08

    ys, xs = np.where(active)
    if not len(xs):
        return np.zeros((0, 2), dtype=np.float32)
    pts = np.column_stack((760 + xs, 80 + ys)).astype(np.float32)
    if len(pts) > 18000:
        pts = pts[rng.choice(len(pts), 18000, replace=False)]
    return pts


def sample_logo_points(image: Image.Image, rng: np.random.Generator, count: int) -> np.ndarray:
    alpha  = np.asarray(image.getchannel("A"))
    ys, xs = np.where(alpha > 127)
    chosen = rng.choice(len(xs), count, replace=len(xs) < count)
    return np.column_stack((775 + xs[chosen]*0.675, 110 + ys[chosen]*0.675)).astype(np.float32)


def transport(src: np.ndarray, tgt: np.ndarray) -> np.ndarray:
    rows, cols = linear_sum_assignment(cdist(src, tgt, metric="sqeuclidean"))
    ordered = np.empty_like(tgt)
    ordered[rows] = tgt[cols]
    return ordered


def num(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


def point_path(pts: np.ndarray) -> str:
    if not len(pts):
        return ""
    integer = np.rint(pts).astype(int)
    unique  = sorted({(int(x), int(y)) for x, y in integer}, key=lambda p: (p[1], p[0]))
    out = []
    i = 0
    while i < len(unique):
        x0, y = unique[i]; x1 = x0; i += 1
        while i < len(unique) and unique[i][1] == y and unique[i][0] <= x1 + 1:
            x1 = unique[i][0]; i += 1
        out.append(f"M{x0} {y}h{x1-x0+1}")
    return "".join(out)


def dotted_leader(x1: float, x2: float, y: float) -> str:
    if x2 <= x1:
        return ""
    return "".join(f"M{x} {num(y)}h1" for x in np.arange(x1, x2, 5.0))


def tw(text: str, fs: float) -> float:
    return len(text) * fs * 0.605


def animate_values(frames: list[np.ndarray], idx: int) -> str:
    return ";".join(f"{num(f[idx,0])} {num(f[idx,1])}" for f in frames)


# ── renderer ──────────────────────────────────────────────────────────────────

def render_svg(
    theme_name: str,
    portrait: np.ndarray,
    logo_pts: dict[str, np.ndarray],
    rng: np.random.Generator,
) -> str:
    t  = THEMES[theme_name]
    n  = min(TRAVELLER_COUNT, len(portrait))
    src = portrait[rng.choice(len(portrait), n, replace=False)]
    c0  = transport(src, logo_pts["code"][:n])
    c1  = transport(c0,  logo_pts["unity"][:n])
    c2  = transport(c1,  logo_pts["xr"][:n])

    times     = [0, 3.0, 4.3, 6.3, 7.6, 9.6, 10.9, 12.9, 14.2]
    key_times = ";".join(num(v / LOOP_SECONDS) for v in times)
    frames    = [src, src, c0, c0, c1, c1, c2, c2, src]
    opc_v     = "0;0;1;1;1;1;1;1;0"

    # panel geometry
    LP_X, LP_Y = 20, 20
    LP_W, LP_H = 672, H - 40
    RP_X = LP_X + LP_W + 16
    RP_W = W - RP_X - 20
    RP_Y, RP_H = LP_Y, LP_H

    p: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" '
        'aria-label="Angel Jeremias Avellaneda — GitHub profile">',

        # ── defs ──
        "<defs>",
        # subtle diagonal scanline pattern (Linux terminal vibe)
        f'<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<line x1="0" y1="0" x2="4" y2="4" stroke="{t["border"]}" stroke-width=".3" opacity=".4"/>'
        f'</pattern>',
        # purple glow filter for portrait dots
        f'<filter id="pglow" x="-40%" y="-40%" width="180%" height="180%">'
        f'<feGaussianBlur stdDeviation="2.5" result="b"/>'
        f'<feFlood flood-color="{t["purple"]}" flood-opacity=".25"/>'
        f'<feComposite in2="b" operator="in"/>'
        f'<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
        # green glow for status dot
        f'<filter id="gglow" x="-100%" y="-100%" width="300%" height="300%">'
        f'<feGaussianBlur stdDeviation="3" result="b"/>'
        f'<feFlood flood-color="{t["green"]}" flood-opacity=".5"/>'
        f'<feComposite in2="b" operator="in"/>'
        f'<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
        f'<clipPath id="rclip"><rect x="{RP_X}" y="{RP_Y}" width="{RP_W}" height="{RP_H}" rx="8"/></clipPath>',
        "</defs>",

        # ── background ──
        f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
        # scanline overlay — very subtle
        f'<rect width="{W}" height="{H}" fill="url(#scan)" opacity=".6"/>',

        # ══ LEFT PANEL ══
        f'<rect x="{LP_X}" y="{LP_Y}" width="{LP_W}" height="{LP_H}" rx="8" '
        f'fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1"/>',

        # title bar with traffic lights
        f'<rect x="{LP_X}" y="{LP_Y}" width="{LP_W}" height="34" rx="8" fill="{t["panel2"]}"/>',
        f'<rect x="{LP_X}" y="{LP_Y+24}" width="{LP_W}" height="10" fill="{t["panel2"]}"/>',
        f'<line x1="{LP_X}" y1="{LP_Y+34}" x2="{LP_X+LP_W}" y2="{LP_Y+34}" stroke="{t["border"]}"/>',
        f'<circle cx="{LP_X+18}" cy="{LP_Y+17}" r="5.5" fill="#ff5f57"/>',
        f'<circle cx="{LP_X+36}" cy="{LP_Y+17}" r="5.5" fill="#febc2e"/>',
        f'<circle cx="{LP_X+54}" cy="{LP_Y+17}" r="5.5" fill="#28c840"/>',
        f'<text x="{LP_X+LP_W//2}" y="{LP_Y+21}" text-anchor="middle" '
        f'fill="{t["muted"]}" font-family="{FONT_MONO}" font-size="11.5" letter-spacing=".3">'
        f'~/profile.sh</text>',

        # ── shell prompt line ──
        # user@host in purple, path in text, $ in green
        f'<text x="{LP_X+20}" y="{LP_Y+62}" font-family="{FONT_MONO}" font-size="13">',
        f'<tspan fill="{t["purple"]}" font-weight="700">{html.escape(USER)}</tspan>',
        f'<tspan fill="{t["muted"]}"> ~ </tspan>',
        f'<tspan fill="{t["green"]}" font-weight="700">$ </tspan>',
        f'<tspan fill="{t["text"]}">cat profile.json</tspan>',
        f'</text>',

        # ── name block ──
        # opening brace in purple
        f'<text x="{LP_X+20}" y="{LP_Y+88}" font-family="{FONT_MONO}" font-size="14" '
        f'fill="{t["purple"]}">' + html.escape("{") + '</text>',

        # "name": "Angel Jeremias Avellaneda"
        f'<text x="{LP_X+36}" y="{LP_Y+112}" font-family="{FONT_MONO}" font-size="13">',
        f'<tspan fill="{t["purple"]}">"name"</tspan>',
        f'<tspan fill="{t["muted"]}">: </tspan>',
        f'<tspan fill="{t["bright"]}" font-size="22" font-family="{FONT_SANS}" font-weight="800">'
        f'{html.escape(NAME + " " + SURNAME)}</tspan>',
        f'</text>',

        # tagline
        f'<text x="{LP_X+36}" y="{LP_Y+134}" font-family="{FONT_MONO}" font-size="13">',
        f'<tspan fill="{t["purple"]}">"role"</tspan>',
        f'<tspan fill="{t["muted"]}">: </tspan>',
        f'<tspan fill="{t["muted"]}">{html.escape(TAGLINE)}</tspan>',
        f'</text>',

        # separator
        f'<line x1="{LP_X+20}" y1="{LP_Y+146}" x2="{LP_X+LP_W-20}" y2="{LP_Y+146}" '
        f'stroke="{t["border"]}" stroke-width="1" stroke-dasharray="4 3"/>',
    ]

    # ── info rows ──
    row_y    = LP_Y + 165
    key_x    = LP_X + 36
    val_x    = LP_X + 220
    for key, val in INFO_ROWS:
        # key in purple
        p.append(
            f'<text x="{key_x}" y="{row_y}" font-family="{FONT_MONO}" font-size="12.5" '
            f'fill="{t["purple"]}">{html.escape(chr(34) + key + chr(34))}</text>'
        )
        # colon
        kw = tw(f'"{key}"', 12.5)
        p.append(
            f'<text x="{key_x + kw + 4}" y="{row_y}" font-family="{FONT_MONO}" font-size="12.5" '
            f'fill="{t["muted"]}">:</text>'
        )
        # dotted leader
        p.append(
            f'<path d="{dotted_leader(key_x + kw + 16, val_x - 6, row_y - 3)}" '
            f'fill="none" stroke="{t["border"]}" stroke-width="1" shape-rendering="crispEdges"/>'
        )
        # value
        p.append(
            f'<text x="{val_x}" y="{row_y}" font-family="{FONT_MONO}" font-size="12.5" '
            f'fill="{t["text"]}">{html.escape(val)}</text>'
        )
        row_y += 24

    # closing brace
    p.append(
        f'<text x="{LP_X+20}" y="{row_y + 4}" font-family="{FONT_MONO}" font-size="14" '
        f'fill="{t["purple"]}">' + html.escape("}") + '</text>'
    )

    # ── bottom status bar ──
    p += [
        f'<line x1="{LP_X}" y1="{LP_Y+LP_H-30}" x2="{LP_X+LP_W}" y2="{LP_Y+LP_H-30}" '
        f'stroke="{t["border"]}"/>',
        # green pulsing dot
        f'<g filter="url(#gglow)">',
        f'<circle cx="{LP_X+18}" cy="{LP_Y+LP_H-15}" r="4" fill="{t["green"]}">',
        f'<animate attributeName="opacity" values="1;.3;1" dur="1.8s" repeatCount="indefinite"/>',
        f'</circle></g>',
        f'<text x="{LP_X+30}" y="{LP_Y+LP_H-10}" font-family="{FONT_MONO}" font-size="11" '
        f'fill="{t["green"]}">ALL SYSTEMS NOMINAL</text>',
        f'<text x="{LP_X+LP_W-16}" y="{LP_Y+LP_H-10}" text-anchor="end" '
        f'font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">UTC-5 · PE</text>',
    ]

    # ══ RIGHT PANEL — portrait ══
    p += [
        f'<rect x="{RP_X}" y="{RP_Y}" width="{RP_W}" height="{RP_H}" rx="8" '
        f'fill="{t["panel2"]}" stroke="{t["border"]}" stroke-width="1"/>',

        # corner brackets in purple (Linux tty feel)
        f'<path d="'
        f'M{RP_X+8} {RP_Y+22} L{RP_X+8} {RP_Y+8} L{RP_X+22} {RP_Y+8} '
        f'M{RP_X+RP_W-22} {RP_Y+8} L{RP_X+RP_W-8} {RP_Y+8} L{RP_X+RP_W-8} {RP_Y+22} '
        f'M{RP_X+8} {RP_Y+RP_H-22} L{RP_X+8} {RP_Y+RP_H-8} L{RP_X+22} {RP_Y+RP_H-8} '
        f'M{RP_X+RP_W-22} {RP_Y+RP_H-8} L{RP_X+RP_W-8} {RP_Y+RP_H-8} L{RP_X+RP_W-8} {RP_Y+RP_H-22}" '
        f'fill="none" stroke="{t["purple"]}" stroke-width="1.8"/>',

        # top label
        f'<text x="{RP_X+30}" y="{RP_Y+18}" font-family="{FONT_MONO}" font-size="11" '
        f'letter-spacing=".8" fill="{t["purple"]}">VISUAL.MAP</text>',

        # resolution label right
        f'<text x="{RP_X+RP_W-30}" y="{RP_Y+18}" text-anchor="end" '
        f'font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}">300x340 / 1-BIT</text>',

        # LIVE badge
        f'<circle cx="{RP_X+RP_W-30}" cy="{RP_Y+RP_H-15}" r="4" fill="{t["red"]}">',
        f'<animate attributeName="opacity" values="1;.2;1" dur="1.5s" repeatCount="indefinite"/>',
        f'</circle>',
        f'<text x="{RP_X+RP_W-22}" y="{RP_Y+RP_H-10}" font-family="{FONT_MONO}" font-size="11" '
        f'font-weight="700" fill="{t["red"]}">LIVE</text>',

        # portrait dots
        f'<g clip-path="url(#rclip)" shape-rendering="crispEdges">',
        '<g opacity="1">',
    ]

    # drifting portrait bands
    tgt_c    = c0.mean(axis=0)
    band_ids = rng.integers(0, 94, size=len(portrait))
    noise    = rng.normal(0, 4, size=(94, 2))
    for band in range(94):
        pts = portrait[band_ids == band]
        if not len(pts):
            continue
        centroid = pts.mean(axis=0)
        delta    = (tgt_c - centroid) * 0.18 + noise[band]
        d_       = point_path(pts)
        p.append(
            f'<path d="{d_}" fill="none" stroke="{t["purple2"]}" stroke-width="1" opacity=".85">'
            f'<animateTransform attributeName="transform" type="translate" begin="{INTRO_SECONDS}s" '
            f'dur="{LOOP_SECONDS}s" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="{key_times}" values="0 0;0 0;{num(delta[0])} {num(delta[1])};'
            f'{num(delta[0])} {num(delta[1])};0 0;0 0;0 0;0 0;0 0"/>'
            f'<animate attributeName="opacity" begin="{INTRO_SECONDS}s" dur="{LOOP_SECONDS}s" '
            f'repeatCount="indefinite" keyTimes="{key_times}" values=".85;.85;0;0;0;0;0;0;.85"/></path>'
        )

    # traveller squares — slightly lighter purple
    for i in range(n):
        pos = animate_values(frames, i)
        p.append(
            f'<path d="M-.65-.65h1.3v1.3h-1.3z" fill="{t["purple"]}">'
            f'<animateTransform attributeName="transform" type="translate" begin="{INTRO_SECONDS}s" '
            f'dur="{LOOP_SECONDS}s" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="{key_times}" values="{pos}"/>'
            f'<animate attributeName="opacity" begin="{INTRO_SECONDS}s" dur="{LOOP_SECONDS}s" '
            f'repeatCount="indefinite" calcMode="linear" keyTimes="{key_times}" values="{opc_v}"/></path>'
        )
    p.append("</g>")

    # scattered intro
    intro_ids = rng.integers(0, 60, size=len(portrait))
    order     = rng.permutation(60)
    starts    = np.empty(60)
    starts[order] = np.linspace(0.05, 1.2, 60)
    for grp in range(60):
        pts = portrait[intro_ids == grp]
        if not len(pts):
            continue
        p.append(
            f'<path d="{point_path(pts)}" fill="none" stroke="{t["purple2"]}" stroke-width="1" opacity="0">'
            f'<animate attributeName="opacity" begin="{num(starts[grp])}s" dur=".8s" values="0;1" fill="freeze"/>'
            f'<animate attributeName="opacity" begin="3.08s" dur=".12s" values="1;0" fill="freeze"/></path>'
        )

    p += [
        "</g>",
        f'<text x="{RP_X+30}" y="{RP_Y+RP_H-10}" '
        f'font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}">'
        f'PTS {len(portrait):05d} · FS/SERPENTINE</text>',
        "</svg>",
    ]
    return "".join(p)


# ── main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    if not SOURCE.exists():
        raise SystemExit(f"Missing: {SOURCE}")
    ASSETS.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)

    logos = make_logos()

    portraits: dict[str, np.ndarray] = {}
    for idx, theme in enumerate(THEMES):
        rng_ = np.random.default_rng(SEED + idx)
        pts  = portrait_points(theme, rng_)
        portraits[theme] = pts
        np.save(DATA / f"portrait-{theme}.npy", pts)
        print(f"  portrait-{theme}: {len(pts):,} dots")

    for idx, theme in enumerate(THEMES):
        rng_    = np.random.default_rng(SEED + 100 + idx)
        sampled = {k: sample_logo_points(v, rng_, TRAVELLER_COUNT) for k, v in logos.items()}
        svg     = render_svg(theme, portraits[theme], sampled, rng_)
        out     = ASSETS / f"banner-{theme}.svg"
        out.write_text(svg, encoding="utf-8")
        print(f"  banner-{theme}.svg: {out.stat().st_size/1024:.1f} KiB")


if __name__ == "__main__":
    main()
