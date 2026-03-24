#!/usr/bin/env python3
"""
Generate an animated GIF for AutoForge demo.
Requires: pip install Pillow

Run: uv run python scripts/generate_demo_gif.py
Output: docs/assets/autoforge-demo.gif
"""

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Install Pillow: uv add pillow")
    exit(1)

import os

W, H = 800, 400
BG = (12, 12, 15)
ACCENT = (99, 102, 241)
ACCENT2 = (34, 197, 94)
WHITE = (250, 250, 250)
MUTED = (161, 161, 170)

frames = []
try:
    font_large = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 36)
    font_small = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 18)
except Exception:
    font_large = font_small = ImageFont.load_default()


def draw_frame(step: int) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Logo
    draw.text((W // 2 - 80, 40), "AutoForge", fill=ACCENT, font=font_large)
    draw.text((W // 2 - 120, 90), "Smart Recruitment & Assessment", fill=MUTED, font=font_small)
    draw.text((W // 2 - 80, 110), "Platform", fill=MUTED, font=font_small)

    # Flow steps
    steps = ["1.Org Signup", "2.Invite Team", "3.Create Test", "4.Add Questions", "5.Reports"]
    x_start = 80
    step_w = 120
    gap = 40

    for i, s in enumerate(steps):
        x = x_start + i * (step_w + gap)
        y = 200
        active = (step + i) % 10 < 5
        color = ACCENT2 if active else ACCENT
        draw.rectangle([x, y, x + step_w, y + 60], outline=color, width=2)
        draw.text((x + 20, y + 18), s.split(".")[0], fill=color, font=font_small)
        draw.text((x + 15, y + 38), s.split(".")[1], fill=WHITE, font=font_small)

    # Arrows (pulsing)
    for i in range(4):
        ax = x_start + (i + 1) * step_w + i * gap + (step_w + gap) // 2 - 8
        ay = 225
        draw.text((ax, ay), ">", fill=ACCENT if step % 2 == 0 else MUTED, font=font_large)

    # Tagline
    draw.text((W // 2 - 100, H - 50), "From invite to report — automated.", fill=MUTED, font=font_small)

    return img


def main():
    # Create 20 frames (2 second loop at 10fps)
    for i in range(20):
        frames.append(draw_frame(i))

    out_dir = os.path.join(os.path.dirname(__file__), "..", "docs", "assets")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "autoforge-demo.gif")

    frames[0].save(
        out_path,
        save_all=True,
        append_images=frames[1:],
        duration=100,
        loop=0,
    )
    print(f"Created {out_path}")


if __name__ == "__main__":
    main()
