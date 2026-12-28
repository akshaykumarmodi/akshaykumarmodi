#!/usr/bin/env python3
"""Composite photorealistic assets into README-ready PNG cards matching the reference design."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
BRAIN = Path("/Users/akshaykumarmodi/.gemini/antigravity/brain/44762a5e-42aa-4ab1-a170-9f7b5e81d802")
SCRATCH = BRAIN / "scratch"

HERO_SRC = BRAIN / "developer_workspace_banner_1798437576921.jpg"
DESK_SRC = BRAIN / "developer_desk_intro_1798437640620.jpg"
MTN_SRC = BRAIN / "about_me_dark_mountains_bg_1798437676448.jpg"
SKY_SRC = BRAIN / "moody_overcast_sky_backdrop_1798437548980.jpg"
PORTRAIT_SRC = SCRATCH / "akshay-portrait.webp"

# Colors (strictly charcoal + forest-green + sage-green + warm subtle white)
BG_DARK = (13, 18, 16)
CARD_TOP = (18, 24, 21)
CARD_BOT = (13, 18, 16)
BORDER = (39, 56, 47)
SAGE = (126, 201, 141)
SAGE_LIGHT = (162, 216, 171)
SAGE_SOFT = (138, 179, 147)
WHITE = (243, 247, 244)
MUTED = (162, 179, 168)
MUTED_DIM = (117, 138, 125)
GOLD = (224, 189, 102)
DIVIDER = (34, 49, 41)

FONT_BRUSH = "/System/Library/Fonts/Supplemental/Brush Script.ttf"
FONT_AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
FONT_MONO = "/System/Library/Fonts/SFNSMono.ttf"
FONT_GEORGIA_I = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
FONT_GEORGIA_BI = "/System/Library/Fonts/Supplemental/Georgia Bold Italic.ttf"


def avenir(size: int, style: str = "regular") -> ImageFont.FreeTypeFont:
    idx_map = {
        "bold": 0,
        "bold_italic": 1,
        "demi": 2,
        "demi_italic": 3,
        "italic": 4,
        "medium": 5,
        "medium_italic": 6,
        "regular": 7,
        "heavy": 8,
    }
    return ImageFont.truetype(FONT_AVENIR, size, index=idx_map[style])


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    w, h = size
    # Draw at 2x for smooth anti-aliased corners
    scale = 2
    m = Image.new("L", (w * scale, h * scale), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((0, 0, w * scale - 1, h * scale - 1), radius=radius * scale, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)


def apply_card_border(img: Image.Image, radius: int, border_color: tuple[int, int, int] = BORDER, width: int = 2) -> Image.Image:
    w, h = img.size
    mask = rounded_mask((w, h), radius)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(img.convert("RGBA"), (0, 0), mask)
    overlay = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle(
        (width, width, w * 2 - 1 - width, h * 2 - 1 - width),
        radius=(radius - width // 2) * 2,
        outline=(*border_color, 255),
        width=width * 2,
    )
    overlay = overlay.resize((w, h), Image.Resampling.LANCZOS)
    return Image.alpha_composite(out, overlay)


def vertical_gradient(size: tuple[int, int], c1: tuple[int, int, int], c2: tuple[int, int, int]) -> Image.Image:
    w, h = size
    t = np.linspace(0, 1, h)[:, None, None]
    arr = np.array(c1, dtype=np.float32) * (1 - t) + np.array(c2, dtype=np.float32) * t
    arr = np.repeat(arr, w, axis=1).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def draw_gradient_text(
    canvas: Image.Image,
    pos: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    left_color: tuple[int, int, int],
    right_color: tuple[int, int, int],
    shadow: bool = True,
) -> None:
    x, y = pos
    dummy = ImageDraw.Draw(canvas)
    bbox = dummy.textbbox((0, 0), text, font=font)
    tw = max(1, bbox[2] - bbox[0] + 24)
    th = max(1, bbox[3] - bbox[1] + 24)
    mask = Image.new("L", (tw, th), 0)
    md = ImageDraw.Draw(mask)
    md.text((-bbox[0] + 12, -bbox[1] + 12), text, font=font, fill=255)

    if shadow:
        sh = mask.filter(ImageFilter.GaussianBlur(8))
        sh_layer = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        sh_layer.putalpha(sh.point(lambda a: int(a * 0.65)))
        canvas.alpha_composite(sh_layer, (x - 10, y - 6))

    t = np.linspace(0, 1, tw)[None, :, None]
    grad = (np.array(left_color) * (1 - t) + np.array(right_color) * t).astype(np.uint8)
    grad = np.repeat(grad, th, axis=0)
    txt_img = Image.fromarray(grad, "RGB").convert("RGBA")
    txt_img.putalpha(mask)
    canvas.alpha_composite(txt_img, (x - 12, y - 12))


def draw_check_circle(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int, fill: tuple[int, int, int]) -> None:
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)
    pts = [
        (cx - int(r * 0.46), cy + int(r * 0.02)),
        (cx - int(r * 0.12), cy + int(r * 0.36)),
        (cx + int(r * 0.48), cy - int(r * 0.30)),
    ]
    draw.line(pts, fill=(14, 24, 18), width=max(2, r // 4), joint="curve")


def draw_bolt_icon(draw: ImageDraw.ImageDraw, x: int, y: int, s: int, color: tuple[int, int, int]) -> None:
    pts = [
        (x + s * 0.56, y),
        (x + s * 0.14, y + s * 0.56),
        (x + s * 0.46, y + s * 0.56),
        (x + s * 0.36, y + s),
        (x + s * 0.84, y + s * 0.42),
        (x + s * 0.52, y + s * 0.42),
    ]
    draw.polygon(pts, fill=color)


def draw_code_badge(canvas: Image.Image, cx: int, cy: int, r: int) -> None:
    d = ImageDraw.Draw(canvas)
    d.ellipse((cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3), fill=(15, 21, 18))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(21, 32, 26), outline=SAGE, width=3)
    mono = ImageFont.truetype(FONT_MONO, int(r * 0.72))
    bb = d.textbbox((0, 0), "</>", font=mono)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text((cx - tw // 2 - bb[0], cy - th // 2 - bb[1]), "</>", font=mono, fill=SAGE_LIGHT)


def draw_mini_icon(draw: ImageDraw.ImageDraw, kind: str, x: int, y: int, s: int, color: tuple[int, int, int]) -> None:
    lw = max(2, s // 10)
    if kind == "python":
        # Stylized clean dual snake pills (muted gold + sage)
        draw.rounded_rectangle((x + s * 0.18, y + s * 0.08, x + s * 0.74, y + s * 0.54), radius=s * 0.16, fill=(92, 146, 122))
        draw.rounded_rectangle((x + s * 0.26, y + s * 0.46, x + s * 0.82, y + s * 0.92), radius=s * 0.16, fill=(217, 182, 92))
        draw.ellipse((x + s * 0.30, y + s * 0.18, x + s * 0.42, y + s * 0.30), fill=(18, 26, 22))
        draw.ellipse((x + s * 0.58, y + s * 0.70, x + s * 0.70, y + s * 0.82), fill=(18, 26, 22))
    elif kind == "cpp":
        pts = [
            (x + s * 0.5, y + s * 0.05),
            (x + s * 0.92, y + s * 0.28),
            (x + s * 0.92, y + s * 0.72),
            (x + s * 0.5, y + s * 0.95),
            (x + s * 0.08, y + s * 0.72),
            (x + s * 0.08, y + s * 0.28),
        ]
        draw.polygon(pts, fill=(58, 108, 92))
        f = avenir(int(s * 0.36), "bold")
        bb = draw.textbbox((0, 0), "C++", font=f)
        draw.text((x + (s - (bb[2] - bb[0])) / 2 - bb[0], y + (s - (bb[3] - bb[1])) / 2 - bb[1]), "C++", font=f, fill=WHITE)
    elif kind == "web":
        draw.ellipse((x + s * 0.08, y + s * 0.08, x + s * 0.92, y + s * 0.92), outline=color, width=lw)
        draw.ellipse((x + s * 0.28, y + s * 0.08, x + s * 0.72, y + s * 0.92), outline=color, width=lw)
        draw.line((x + s * 0.10, y + s * 0.50, x + s * 0.90, y + s * 0.50), fill=color, width=lw)
        draw.line((x + s * 0.18, y + s * 0.29, x + s * 0.82, y + s * 0.29), fill=color, width=max(1, lw - 1))
        draw.line((x + s * 0.18, y + s * 0.71, x + s * 0.82, y + s * 0.71), fill=color, width=max(1, lw - 1))
    elif kind == "dsa":
        draw.rounded_rectangle((x + s * 0.10, y + s * 0.56, x + s * 0.30, y + s * 0.90), radius=3, fill=SAGE)
        draw.rounded_rectangle((x + s * 0.40, y + s * 0.34, x + s * 0.60, y + s * 0.90), radius=3, fill=SAGE_LIGHT)
        draw.rounded_rectangle((x + s * 0.70, y + s * 0.12, x + s * 0.90, y + s * 0.90), radius=3, fill=(84, 168, 108))
    elif kind == "aiml":
        # Clean neural network nodes
        nodes = [
            (x + s * 0.22, y + s * 0.28),
            (x + s * 0.22, y + s * 0.72),
            (x + s * 0.50, y + s * 0.50),
            (x + s * 0.78, y + s * 0.24),
            (x + s * 0.78, y + s * 0.76),
        ]
        edges = [(0, 2), (1, 2), (2, 3), (2, 4), (0, 3), (1, 4)]
        for a, b in edges:
            draw.line((nodes[a], nodes[b]), fill=(120, 178, 134), width=max(1, lw - 1))
        nr = max(3, int(s * 0.11))
        for nx, ny in nodes:
            draw.ellipse((nx - nr, ny - nr, nx + nr, ny + nr), fill=SAGE_LIGHT)
    elif kind == "pin":
        draw.ellipse((x + s * 0.20, y + s * 0.08, x + s * 0.80, y + s * 0.68), outline=color, width=lw)
        draw.polygon([(x + s * 0.26, y + s * 0.54), (x + s * 0.74, y + s * 0.54), (x + s * 0.50, y + s * 0.94)], fill=color)
        draw.ellipse((x + s * 0.38, y + s * 0.26, x + s * 0.62, y + s * 0.50), fill=(15, 21, 18))
    elif kind == "cap":
        draw.polygon([(x + s * 0.50, y + s * 0.16), (x + s * 0.94, y + s * 0.38), (x + s * 0.50, y + s * 0.60), (x + s * 0.06, y + s * 0.38)], outline=color, width=lw)
        draw.line((x + s * 0.24, y + s * 0.52, x + s * 0.24, y + s * 0.76), fill=color, width=lw)
        draw.line((x + s * 0.76, y + s * 0.52, x + s * 0.76, y + s * 0.76), fill=color, width=lw)
        draw.arc((x + s * 0.24, y + s * 0.64, x + s * 0.76, y + s * 0.86), 0, 180, fill=color, width=lw)
    elif kind == "link":
        draw.rounded_rectangle((x + s * 0.08, y + s * 0.34, x + s * 0.56, y + s * 0.66), radius=s * 0.16, outline=color, width=lw)
        draw.rounded_rectangle((x + s * 0.44, y + s * 0.34, x + s * 0.92, y + s * 0.66), radius=s * 0.16, outline=color, width=lw)
    elif kind == "cal":
        draw.rounded_rectangle((x + s * 0.12, y + s * 0.20, x + s * 0.88, y + s * 0.88), radius=3, outline=color, width=lw)
        draw.line((x + s * 0.12, y + s * 0.42, x + s * 0.88, y + s * 0.42), fill=color, width=lw)
        draw.line((x + s * 0.32, y + s * 0.08, x + s * 0.32, y + s * 0.26), fill=color, width=lw)
        draw.line((x + s * 0.68, y + s * 0.08, x + s * 0.68, y + s * 0.26), fill=color, width=lw)
    elif kind == "repo":
        draw.rounded_rectangle((x + s * 0.16, y + s * 0.10, x + s * 0.84, y + s * 0.90), radius=3, outline=color, width=lw)
        draw.line((x + s * 0.16, y + s * 0.68, x + s * 0.84, y + s * 0.68), fill=color, width=lw)
        draw.line((x + s * 0.32, y + s * 0.32, x + s * 0.68, y + s * 0.32), fill=color, width=max(1, lw - 1))


def build_hero_banner() -> None:
    W, H = 1600, 448
    canvas = vertical_gradient((W, H), (14, 19, 17), (10, 14, 12)).convert("RGBA")

    src = Image.open(HERO_SRC).convert("RGB")
    # Crop vertically to focus on plant, books, GitHub laptop, and Dream Big tumbler
    # Original is 1344x756; laptop bottom ~615, plant top ~195
    crop_box = (0, 150, 1344, 650)  # 1344 x 500
    desk = src.crop(crop_box)
    target_h = H
    target_w = int(desk.width * (target_h / desk.height))  # ~1204
    desk = desk.resize((target_w, target_h), Image.Resampling.LANCZOS)
    # Slightly enrich natural forest green contrast
    desk = ImageEnhance.Contrast(desk).enhance(1.06)
    desk = ImageEnhance.Color(desk).enhance(1.04)

    # Paste desk shifted to center-right so right rail (1355..1600) is clean dark space
    paste_x = 160
    alpha = np.ones((H, target_w), dtype=np.float32) * 255.0
    # Smooth fade on left 220px
    fade_l = np.linspace(0, 1, 210)
    alpha[:, :210] *= fade_l[None, :] ** 1.35
    # Smooth fade on right 90px
    fade_r = np.linspace(1, 0, 95)
    alpha[:, -95:] *= fade_r[None, :] ** 1.25
    desk_rgba = desk.convert("RGBA")
    desk_rgba.putalpha(Image.fromarray(alpha.astype(np.uint8), "L"))
    canvas.alpha_composite(desk_rgba, (paste_x, 0))

    # Preserve lush upper-left green foliage from the original photo
    leaves = src.crop((0, 0, 290, 290)).resize((270, 270), Image.Resampling.LANCZOS)
    leaves = ImageEnhance.Brightness(leaves).enhance(0.95)
    la = np.ones((270, 270), dtype=np.float32)
    yy, xx = np.mgrid[0:270, 0:270]
    fade_leaf = np.clip(1.0 - (xx / 245.0) ** 1.6, 0, 1) * np.clip(1.0 - (yy / 250.0) ** 1.8, 0, 1)
    la = (fade_leaf * 245).astype(np.uint8)
    leaves_rgba = leaves.convert("RGBA")
    leaves_rgba.putalpha(Image.fromarray(la, "L"))
    canvas.alpha_composite(leaves_rgba, (0, 0))

    # Subtle dark vignette over the left text area for crisp contrast
    vign = np.zeros((H, W, 4), dtype=np.uint8)
    vx = np.linspace(0, 1, W)
    dark_alpha = np.clip((0.52 - vx) / 0.42, 0, 1) ** 1.2 * 135
    vign[:, :, 0] = 10
    vign[:, :, 1] = 14
    vign[:, :, 2] = 12
    vign[:, :, 3] = dark_alpha[None, :].astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(vign, "RGBA"))

    # Typography on the left
    script_font = ImageFont.truetype(FONT_BRUSH, 80)
    draw_gradient_text(
        canvas,
        (96, 98),
        "Akshay Kumar Modi",
        script_font,
        (246, 250, 247),
        (140, 206, 152),
        shadow=True,
    )

    d = ImageDraw.Draw(canvas)
    tag_font = ImageFont.truetype(FONT_MONO, 25)
    tx, ty = 114, 222
    part1 = "Code.  Create.  "
    part2 = "Keep Growing."
    d.text((tx, ty), part1, font=tag_font, fill=(238, 244, 240))
    w1 = d.textbbox((tx, ty), part1, font=tag_font)[2]
    d.text((w1, ty), part2, font=tag_font, fill=SAGE)

    sub_font = avenir(18, "regular")
    sub_mono = ImageFont.truetype(FONT_MONO, 18)
    sx, sy = 116, 280
    sub_txt = "Building a better tomorrow, one commit at a time.  "
    d.text((sx, sy), sub_txt, font=sub_font, fill=(198, 212, 202))
    sw = d.textbbox((sx, sy), sub_txt, font=sub_font)[2]
    d.text((sw, sy), "</>", font=sub_mono, fill=SAGE)

    # Subtle green underline glint under script name
    glint = np.zeros((H, W, 4), dtype=np.uint8)
    gx0, gx1 = 116, 540
    gy = 200
    gt = np.sin(np.linspace(0, math.pi, gx1 - gx0))
    glint[gy : gy + 2, gx0:gx1, 0] = 126
    glint[gy : gy + 2, gx0:gx1, 1] = 201
    glint[gy : gy + 2, gx0:gx1, 2] = 141
    glint[gy : gy + 2, gx0:gx1, 3] = (gt * 115).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(glint, "RGBA"))

    # Far-right vertical rail with subtle divider line and 5 labels
    rail_x = 1354
    line_arr = np.zeros((H, 2, 4), dtype=np.uint8)
    lt = np.sin(np.linspace(0, math.pi, H - 110))
    line_arr[55 : H - 55, :, 0] = 98
    line_arr[55 : H - 55, :, 1] = 136
    line_arr[55 : H - 55, :, 2] = 108
    line_arr[55 : H - 55, :, 3] = (lt[:, None] * 125).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(line_arr, "RGBA"), (rail_x, 0))

    items = [
        ("python", "Python", (217, 182, 92)),
        ("cpp", "C++", SAGE_LIGHT),
        ("web", "Web Dev", (152, 198, 166)),
        ("dsa", "DSA", SAGE),
        ("aiml", "AI & ML", SAGE_LIGHT),
    ]
    lbl_font = avenir(21, "demi")
    start_y = 88
    step_y = 62
    for idx, (kind, label, color) in enumerate(items):
        iy = start_y + idx * step_y
        draw_mini_icon(d, kind, rail_x + 30, iy, 30, color)
        d.text((rail_x + 74, iy + 2), label, font=lbl_font, fill=(228, 236, 231))

    final = apply_card_border(canvas, radius=18, border_color=BORDER, width=2)
    ASSETS.mkdir(parents=True, exist_ok=True)
    final.save(ASSETS / "hero-banner.png", optimize=True)
    print("Wrote", ASSETS / "hero-banner.png", final.size)


def build_profile_card() -> None:
    # 2x resolution matching logical 280x500
    W, H = 560, 1000
    canvas = vertical_gradient((W, H), (18, 24, 21), (12, 17, 15)).convert("RGBA")

    # Subtle top sage glow
    glow = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((60, -70, W - 60, 50), fill=(95, 166, 114, 42))
    glow = glow.filter(ImageFilter.GaussianBlur(36))
    canvas.alpha_composite(glow, (0, 0))

    # Circular real profile photograph
    dia = 310
    cx, cy = W // 2, 196
    sky = Image.open(SKY_SRC).convert("RGB").resize((dia, dia), Image.Resampling.LANCZOS)
    sky = ImageEnhance.Brightness(sky).enhance(0.84)
    sky = ImageEnhance.Contrast(sky).enhance(1.08)

    portrait = Image.open(PORTRAIT_SRC).convert("RGBA")
    pw, ph = portrait.size
    portrait = portrait.resize((int(dia * 0.98), int(dia * 0.98 * (ph / pw))), Image.Resampling.LANCZOS)
    px = (dia - portrait.width) // 2
    py = dia - portrait.height + 12
    avatar_comp = sky.convert("RGBA")
    avatar_comp.alpha_composite(portrait, (px, py))

    # Circular mask (2x anti-aliased)
    cmask = Image.new("L", (dia * 2, dia * 2), 0)
    ImageDraw.Draw(cmask).ellipse((0, 0, dia * 2 - 1, dia * 2 - 1), fill=255)
    cmask = cmask.resize((dia, dia), Image.Resampling.LANCZOS)

    # Outer sage-tinted ring (anti-aliased at 2x)
    ring_layer = Image.new("RGBA", (W * 2, 420 * 2), (0, 0, 0, 0))
    ring_r = dia // 2 + 8
    ImageDraw.Draw(ring_layer).ellipse(
        ((cx - ring_r) * 2, (cy - ring_r) * 2, (cx + ring_r) * 2, (cy + ring_r) * 2),
        fill=(18, 25, 21, 255),
        outline=(145, 184, 154, 255),
        width=9,
    )
    canvas.alpha_composite(ring_layer.resize((W, 420), Image.Resampling.LANCZOS), (0, 0))
    canvas.paste(avatar_comp, (cx - dia // 2, cy - dia // 2), cmask)
    d = ImageDraw.Draw(canvas)

    # Bottom-right </> badge on portrait
    draw_code_badge(canvas, cx + 108, cy + 108, 30)

    # Name & handle
    name_font = avenir(36, "bold")
    handle_font = avenir(23, "regular")
    bio_font = avenir(21, "regular")
    info_font = avenir(20, "medium")

    nx, ny = 42, 396
    d.text((nx, ny), "Akshay Kumar Modi", font=name_font, fill=WHITE)
    d.text((nx, ny + 48), "@akshaykumarmodi", font=handle_font, fill=SAGE_SOFT)

    d.text((nx, ny + 96), "Fresher @ NST-RU  •  Tech Enthusiast", font=bio_font, fill=(212, 224, 216))
    d.text((nx, ny + 126), "Coder | Learner | Dreamer", font=bio_font, fill=(186, 204, 192))

    # Subtle divider
    d.line((nx, 568, W - nx, 568), fill=DIVIDER, width=2)

    # Info rows
    rows = [
        ("pin", "India", None),
        ("cap", "Newton School of Technology", "& Rishihood University"),
        ("link", "akshaykumarmodi.isonewho.codes", None),
        ("cal", "Joined September 2025", None),
        ("repo", "9 public repos · 284 contribs", None),
    ]
    ry = 598
    for kind, line1, line2 in rows:
        icon_col = SAGE if kind == "link" else MUTED_DIM
        draw_mini_icon(d, kind, nx, ry + 1, 24, icon_col)
        text_col = SAGE_LIGHT if kind == "link" else (210, 222, 214)
        f = avenir(19, "medium") if kind == "link" else info_font
        d.text((nx + 38, ry), line1, font=f, fill=text_col)
        if line2:
            d.text((nx + 38, ry + 26), line2, font=info_font, fill=MUTED)
            ry += 72
        else:
            ry += 44

    # Bottom verified social icon row (clean minimal badges)
    d.line((nx, 858, W - nx, 858), fill=DIVIDER, width=2)
    d.text((W // 2, 876), "VERIFIED PROFILES", anchor="mt", font=avenir(14, "bold"), fill=(108, 130, 117))

    socials = ["GH", "in", "Mail", "Web", "</>"]
    bw, bh, gap = 82, 54, 14
    total_bw = len(socials) * bw + (len(socials) - 1) * gap
    sx = (W - total_bw) // 2
    sy = 908
    for i, label in enumerate(socials):
        bx = sx + i * (bw + gap)
        d.rounded_rectangle((bx, sy, bx + bw, sy + bh), radius=12, fill=(22, 33, 27), outline=(49, 74, 59), width=2)
        f = ImageFont.truetype(FONT_MONO, 19) if label == "</>" else avenir(19, "bold")
        bb = d.textbbox((0, 0), label, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text((bx + (bw - tw) / 2 - bb[0], sy + (bh - th) / 2 - bb[1]), label, font=f, fill=SAGE_LIGHT)

    final = apply_card_border(canvas, radius=24, border_color=BORDER, width=2)
    final.save(ASSETS / "profile-card.png", optimize=True)
    print("Wrote", ASSETS / "profile-card.png", final.size)


def build_intro_about_card() -> None:
    # 2x resolution matching logical 620x500
    W, H = 1240, 1000
    canvas = vertical_gradient((W, H), (16, 22, 19), (12, 16, 14)).convert("RGBA")

    # 1. Right-side warm-lit coding desk photo seamlessly blended into upper section
    desk = Image.open(DESK_SRC).convert("RGB")
    desk_crop = desk.crop((410, 0, 1344, 756))
    dw, dh = 760, 466
    scale = max(dw / desk_crop.width, dh / desk_crop.height)
    dr = desk_crop.resize((int(desk_crop.width * scale), int(desk_crop.height * scale)), Image.Resampling.LANCZOS)
    ox = max(0, dr.width - dw)
    oy = max(0, (dr.height - dh) // 2 - 10)
    dr = dr.crop((ox, oy, ox + dw, oy + dh))
    dr = ImageEnhance.Contrast(dr).enhance(1.06)

    # Smooth left & bottom fade into #0e1411
    da = np.ones((dh, dw), dtype=np.float32) * 255.0
    lx = np.linspace(0, 1, 290)
    da[:, :290] *= lx[None, :] ** 1.65
    by = np.linspace(1, 0, 100)
    da[-100:, :] *= by[:, None] ** 1.35
    dr_rgba = dr.convert("RGBA")
    dr_rgba.putalpha(Image.fromarray(da.astype(np.uint8), "L"))
    canvas.alpha_composite(dr_rgba, (W - dw, 0))

    # 2. Dark misty mountain landscape seamlessly blended across lower section
    mtn = Image.open(MTN_SRC).convert("RGB")
    mtn_crop = mtn.crop((0, 130, 1344, 756))
    mh = 460
    mw = W
    mtn_r = mtn_crop.resize((mw, mh), Image.Resampling.LANCZOS)
    mtn_r = ImageEnhance.Brightness(mtn_r).enhance(0.95)
    mtn_r = ImageEnhance.Contrast(mtn_r).enhance(1.08)

    ma = np.ones((mh, mw), dtype=np.float32) * 255.0
    top_fade = np.linspace(0, 1, 180)
    ma[:180, :] *= top_fade[:, None] ** 1.4
    mtn_rgba = mtn_r.convert("RGBA")
    mtn_rgba.putalpha(Image.fromarray(ma.astype(np.uint8), "L"))
    canvas.alpha_composite(mtn_rgba, (0, H - mh))

    # Extra readability scrim on upper-left & mid-left over photos
    scrim = np.zeros((H, W, 4), dtype=np.uint8)
    sx = np.linspace(0, 1, W)
    left_scrim = np.clip((0.64 - sx) / 0.42, 0, 1) ** 1.2 * 145
    scrim[:480, :, 0] = 12
    scrim[:480, :, 1] = 17
    scrim[:480, :, 2] = 14
    scrim[:480, :, 3] = left_scrim[None, :].astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(scrim, "RGBA"))

    d = ImageDraw.Draw(canvas)

    # README.md top header bar
    d.rounded_rectangle((46, 36, 72, 62), radius=5, outline=MUTED_DIM, width=2)
    d.line((52, 45, 66, 45), fill=MUTED_DIM, width=2)
    d.line((52, 53, 62, 53), fill=MUTED_DIM, width=2)
    d.text((84, 34), "README.md", font=ImageFont.truetype(FONT_MONO, 22), fill=(198, 212, 202))

    # Main Intro Heading
    h1_font = avenir(46, "bold")
    hx, hy = 46, 148
    p1 = "Hi, I'm "
    p2 = "Akshay Kumar Modi"
    d.text((hx, hy), p1, font=h1_font, fill=WHITE)
    w1 = d.textbbox((hx, hy), p1, font=h1_font)[2]
    d.text((w1, hy), p2, font=h1_font, fill=SAGE)
    # Clean subtle gold accent dot/brackets after name
    wx = d.textbbox((w1, hy), p2, font=h1_font)[2] + 14
    d.text((wx, hy + 8), "</>", font=ImageFont.truetype(FONT_MONO, 28), fill=GOLD)

    sub_font = avenir(23, "regular")
    d.text((46, 224), "A curious mind, a passionate coder, and a lifelong learner.", font=sub_font, fill=(214, 224, 217))

    # Technology pills row (C++, Python, Web Development, DSA, AI/ML)
    pills = [
        ("cpp", "C++", SAGE_LIGHT),
        ("python", "Python", GOLD),
        ("web", "Web Development", (152, 198, 166)),
        ("dsa", "DSA", SAGE),
        ("aiml", "AI/ML", SAGE_LIGHT),
    ]
    pill_font = avenir(17, "demi")
    px = 46
    py = 316
    for kind, label, col in pills:
        tw = d.textbbox((0, 0), label, font=pill_font)[2]
        pw = tw + 52
        d.rounded_rectangle((px, py, px + pw, py + 44), radius=22, fill=(18, 25, 22, 232), outline=(42, 62, 51), width=2)
        draw_mini_icon(d, kind, px + 12, py + 11, 22, col)
        d.text((px + 40, py + 10), label, font=pill_font, fill=(228, 238, 231))
        px += pw + 10

    # Divider between Intro and About Me
    d.line((46, 444, W - 46, 444), fill=(40, 56, 47), width=2)

    # About Me Header
    draw_bolt_icon(d, 48, 496, 36, GOLD)
    d.text((100, 488), "About Me", font=avenir(40, "bold"), fill=WHITE)

    # Paragraph
    body_font = avenir(24, "regular")
    lines = [
        "I'm a first-year student at NST-RU, exploring the world of technology,",
        "building cool projects, and aiming to grow in the field of Computer Science.",
    ]
    by = 562
    for ln in lines:
        d.text((48, by), ln, font=body_font, fill=(214, 226, 218))
        by += 38

    # 4 Green checkmark bullets
    bullets = [
        "Love Coding & Problem Solving",
        "Fitness Enthusiast",
        "Devotional at Heart",
        "Always Learning & Improving",
    ]
    bullet_font = avenir(24, "medium")
    bly = 682
    for text in bullets:
        draw_check_circle(d, 64, bly + 16, 15, (86, 178, 112))
        d.text((96, bly), text, font=bullet_font, fill=(228, 238, 231))
        bly += 56

    # Glassmorphic Quote Card (bottom right)
    qx, qy, qw, qh = 800, 682, 392, 256
    qcard = Image.new("RGBA", (qw, qh), (0, 0, 0, 0))
    qd = ImageDraw.Draw(qcard)
    qd.rounded_rectangle((0, 0, qw - 1, qh - 1), radius=20, fill=(13, 19, 16, 196), outline=(66, 94, 78, 210), width=2)
    canvas.alpha_composite(qcard, (qx, qy))

    # Opening quote glyph in sage green
    d = ImageDraw.Draw(canvas)
    qmark_font = ImageFont.truetype(FONT_GEORGIA_BI, 78)
    d.text((qx - 10, qy - 34), "“", font=qmark_font, fill=SAGE)

    q_font = ImageFont.truetype(FONT_GEORGIA_I, 30)
    d.text((qx + 38, qy + 42), "Better Skills.", font=q_font, fill=(238, 244, 240))
    d.text((qx + 38, qy + 84), "Healthier Me.", font=q_font, fill=(238, 244, 240))
    d.text((qx + 38, qy + 126), "A Greater Impact.”", font=q_font, fill=SAGE_LIGHT)

    sig_font = avenir(22, "demi")
    d.text((qx + qw - 34, qy + qh - 46), "— Akshay", anchor="rt", font=sig_font, fill=(182, 206, 188))

    final = apply_card_border(canvas, radius=24, border_color=BORDER, width=2)
    final.save(ASSETS / "intro-about-card.png", optimize=True)
    print("Wrote", ASSETS / "intro-about-card.png", final.size)


def main() -> None:
    build_hero_banner()
    build_profile_card()
    build_intro_about_card()


if __name__ == "__main__":
    main()
