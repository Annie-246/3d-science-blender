"""
Reusable 2x-supersampled Pillow overlay helper for 3D science animations.
Supports Vietnamese & English typography, tracking callout lines, end title card, and attribution.
"""
import os
from PIL import Image, ImageDraw, ImageFont

FONT_BOLD = [
    os.environ.get("OVERLAY_FONT_BOLD", ""),
    os.path.expanduser(r"~\AppData\Local\Microsoft\Windows\Fonts\Inter-Bold.ttf"),
    r"C:\Windows\Fonts\Inter-Bold.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_REG = [
    os.environ.get("OVERLAY_FONT_REG", ""),
    os.path.expanduser(r"~\AppData\Local\Microsoft\Windows\Fonts\Inter-Regular.ttf"),
    r"C:\Windows\Fonts\Inter-Regular.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def load_font(candidates, size):
    for p in candidates:
        if p and os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def smooth_alpha(frame, f_in, f_in_end, f_out_start, f_out):
    if frame < f_in or frame > f_out:
        return 0.0
    if frame < f_in_end:
        t = (frame - f_in) / max(1, f_in_end - f_in)
        return t * t * (3 - 2 * t)
    if frame > f_out_start:
        t = (f_out - frame) / max(1, f_out - f_out_start)
        return t * t * (3 - 2 * t)
    return 1.0


def draw_tracking_callout(base_img, anchor_xy, label, sublabel="", alpha=1.0, offset=(160, 140), accent=(235, 195, 110)):
    if alpha <= 0.01:
        return base_img
    W, H = base_img.size
    S = 2
    ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    ax, ay = int(anchor_xy[0] * S), int(anchor_xy[1] * S)
    ex, ey = ax + int(offset[0] * S), ay + int(offset[1] * S)
    a255 = int(255 * alpha)

    # Target dot + ring
    r_out, r_in = 10 * S, 4 * S
    d.ellipse([ax - r_out, ay - r_out, ax + r_out, ay + r_out], outline=(*accent, a255), width=2 * S)
    d.ellipse([ax - r_in, ay - r_in, ax + r_in, ay + r_in], fill=(255, 255, 255, a255))

    # Leader line
    f_lbl = load_font(FONT_BOLD, 34 * S)
    f_sub = load_font(FONT_REG, 20 * S)
    tb = d.textbbox((0, 0), label, font=f_lbl)
    tw = tb[2] - tb[0]
    line_end_x = ex + (tw + 24 * S if offset[0] >= 0 else -(tw + 24 * S))
    d.line([(ax, ay), (ex, ey), (line_end_x, ey)], fill=(*accent, int(210 * alpha)), width=2 * S)

    tx = ex + 8 * S if offset[0] >= 0 else line_end_x + 8 * S
    d.text((tx, ey - (tb[3] - tb[1]) - 12 * S), label, font=f_lbl, fill=(255, 255, 255, a255))
    if sublabel:
        d.text((tx, ey + 8 * S), sublabel, font=f_sub, fill=(195, 202, 214, int(210 * alpha)))

    ov = ov.resize((W, H), Image.LANCZOS)
    return Image.alpha_composite(base_img.convert("RGBA"), ov)


def draw_end_card(base_img, title, lines, attribution="", alpha=1.0, y_start_ratio=0.64, accent=(235, 195, 110)):
    if alpha <= 0.01:
        return base_img
    W, H = base_img.size
    S = 2
    ov = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    a255 = int(255 * alpha)

    f_title = load_font(FONT_BOLD, 64 * S)
    f_body = load_font(FONT_REG, 32 * S)
    f_attr = load_font(FONT_REG, 19 * S)

    cx = (W * S) // 2
    y = int(H * y_start_ratio * S)

    # Accent bar
    d.rectangle([cx - 48 * S, y - 24 * S, cx + 48 * S, y - 20 * S], fill=(*accent, a255))

    # Title
    tb = d.textbbox((0, 0), title, font=f_title)
    d.text((cx - (tb[2] - tb[0]) // 2, y), title, font=f_title, fill=(255, 255, 255, a255))
    y += (tb[3] - tb[1]) + 36 * S

    # Body lines
    for line in lines:
        lb = d.textbbox((0, 0), line, font=f_body)
        d.text((cx - (lb[2] - lb[0]) // 2, y), line, font=f_body, fill=(225, 230, 238, int(235 * alpha)))
        y += (lb[3] - lb[1]) + 18 * S

    # Attribution at bottom
    if attribution:
        ab = d.textbbox((0, 0), attribution, font=f_attr)
        d.text((cx - (ab[2] - ab[0]) // 2, H * S - 64 * S), attribution, font=f_attr, fill=(150, 158, 172, int(200 * alpha)))

    ov = ov.resize((W, H), Image.LANCZOS)
    return Image.alpha_composite(base_img.convert("RGBA"), ov)
