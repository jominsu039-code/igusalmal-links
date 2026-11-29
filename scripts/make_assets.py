#!/usr/bin/env python3
"""소스 이미지에서 사이트 에셋을 만든다 (1회용, 결과물은 커밋됨).

  python3 scripts/make_assets.py <마스코트.png> <제품사진.png>

- assets/profile.png  : 마스코트 얼굴 크롭 256px
- assets/favicon.png  : 64px
- assets/item-01.jpg  : 제품 사진 크롭 640px
- assets/og.png       : 1200x630 공유 카드
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"

BG = (16, 14, 12)
CREAM = (246, 238, 224)
MUTED = (185, 171, 152)
ORANGE = (210, 87, 43)


def rounded_avatar(src: Image.Image, box, size: int) -> Image.Image:
    face = src.crop(box).resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(face, (0, 0), mask)
    return out


def main() -> None:
    mascot_p, product_p = Path(sys.argv[1]), Path(sys.argv[2])
    ASSETS.mkdir(exist_ok=True)

    mascot = Image.open(mascot_p).convert("RGB")
    face_box = (250, 70, 990, 810)
    face256 = mascot.crop(face_box).resize((256, 256), Image.LANCZOS)
    face256.save(ASSETS / "profile.png", optimize=True)
    mascot.crop(face_box).resize((64, 64), Image.LANCZOS).save(
        ASSETS / "favicon.png", optimize=True
    )

    product = Image.open(product_p).convert("RGB")
    product.crop((240, 760, 840, 1360)).resize((640, 640), Image.LANCZOS).save(
        ASSETS / "item-01.jpg", "JPEG", quality=86, optimize=True, progressive=True
    )

    # OG card 1200x630
    W, H = 1200, 630
    og = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    gd = ImageDraw.Draw(glow)
    gd.ellipse((150, -330, 1050, 300), fill=(78, 34, 18))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    og = Image.blend(og, glow, 0.85)

    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse((92, 168, 400, 476), outline=(246, 238, 224, 70), width=6)
    og = Image.alpha_composite(og.convert("RGBA"), ring).convert("RGB")
    og.paste(rounded_avatar(mascot, face_box, 288), (94, 170), rounded_avatar(mascot, face_box, 288).split()[3])

    d = ImageDraw.Draw(og)
    f_name = ImageFont.truetype(FONT, 96)
    f_sub = ImageFont.truetype(FONT, 34)
    f_tag = ImageFont.truetype(FONT, 26)

    d.text((448, 214), "이거 살 말?", font=f_name, fill=CREAM, stroke_width=3, stroke_fill=CREAM)
    d.text((452, 344), "솔직하게 따져보고 고른 제품만", font=f_sub, fill=MUTED)
    d.text((452, 392), "1번부터 번호순으로 모아요", font=f_sub, fill=MUTED)

    # 번호 배지 미리보기
    bx = 452
    for label in ("01", "02", "03"):
        d.rounded_rectangle((bx, 468, bx + 84, 540), radius=20, fill=(246, 238, 224))
        w = d.textlength(label, font=ImageFont.truetype(FONT, 34))
        d.text((bx + (84 - w) / 2, 490), label, font=ImageFont.truetype(FONT, 34), fill=(23, 19, 15))
        bx += 96
    d.text((bx + 6, 495), "말한 번호 그대로", font=f_tag, fill=MUTED)

    d.text((452, 566), "instagram  @hadesag0341      youtube  @igusalmal", font=f_tag, fill=(150, 138, 122))
    og.save(ASSETS / "og.png", optimize=True)

    for name in ("profile.png", "favicon.png", "item-01.jpg", "og.png"):
        p = ASSETS / name
        print(f"{name}: {Image.open(p).size} · {p.stat().st_size // 1024}KB")


if __name__ == "__main__":
    main()
