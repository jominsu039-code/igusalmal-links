#!/usr/bin/env python3
"""1줄로 상품 추가 -> 이미지 정리 -> index.html 재생성 -> 커밋 -> 푸시

예)
  python3 scripts/add_item.py \
    --title "홈플래닛 초라 가습기 4L (RD210/화이트)" \
    --summary "4L 대용량 · 상부급수 · 통세척" \
    --price 21990 --list-price 49500 \
    --url "https://link.coupang.com/a/xxxx" \
    --image ~/Downloads/gaseup.jpg

  - 번호는 자동으로 마지막 번호 + 1 (--no 7 로 직접 지정 가능)
  - 이미지는 assets/item-NN.jpg 로 720px 이하로 줄여서 저장
  - --dry-run: 커밋/푸시 없이 파일만 만들고 미리보기
  - --no-push: 커밋까지만
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image

from build import ROOT, ITEMS, build

SEOUL = ZoneInfo("Asia/Seoul")
ASSETS = ROOT / "assets"


def load() -> dict:
    return json.loads(ITEMS.read_text(encoding="utf-8"))


def save(data: dict) -> None:
    ITEMS.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def prep_image(src: Path, no: int) -> str:
    if not src.is_file():
        sys.exit(f"이미지 파일이 없습니다: {src}")
    ASSETS.mkdir(exist_ok=True)
    dest = ASSETS / f"item-{no:02d}.jpg"

    im = Image.open(src)
    im = im.convert("RGB") if im.mode in ("RGBA", "LA", "P") else im.convert("RGB")
    im.thumbnail((720, 720), Image.LANCZOS)
    im.save(dest, "JPEG", quality=86, optimize=True, progressive=True)
    print(f"이미지 저장: {dest.relative_to(ROOT)} ({dest.stat().st_size // 1024}KB)")
    return str(dest.relative_to(ROOT))


def git(*args: str) -> None:
    r = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} 실패:\n{r.stdout}\n{r.stderr}")


def main() -> None:
    p = argparse.ArgumentParser(description="이거 살 말? 링크 페이지에 상품 1개 추가")
    p.add_argument("--title", required=True, help="상품명 (그대로 노출)")
    p.add_argument("--url", required=True, help="제휴 링크 (https://...)")
    p.add_argument("--price", type=int, help="판매가 숫자만 (예: 21990)")
    p.add_argument("--list-price", type=int, help="정가 숫자만")
    p.add_argument("--discount", help='할인 배지 (예: "55%%"). 없으면 정가로 자동 계산')
    p.add_argument("--summary", default="", help="한줄평/스펙 요약")
    p.add_argument("--badges", default="", help='쉼표로 구분 (예: "55%% 할인,무료배송")')
    p.add_argument("--image", help="썸네일 원본 이미지 경로")
    p.add_argument("--no", type=int, dest="number", help="번호 직접 지정 (기본: 자동)")
    p.add_argument("--dry-run", action="store_true", help="커밋/푸시 없이 미리보기")
    p.add_argument("--no-push", action="store_true", help="커밋까지만")
    a = p.parse_args()

    if not a.url.startswith("http"):
        sys.exit("--url 은 http(s) 주소여야 합니다.")
    if not a.image:
        sys.exit("--image 로 썸네일 이미지를 지정해 주세요.")

    data = load()
    items = data.setdefault("items", [])
    no = a.number or (max((int(i["no"]) for i in items), default=0) + 1)
    if any(int(i["no"]) == no for i in items):
        sys.exit(f"{no}번은 이미 있습니다. --no 로 다른 번호를 주세요.")

    if a.badges:
        badges = [b.strip() for b in a.badges.split(",") if b.strip()]
    else:
        badges = []
        if a.discount:
            badges.append(f"{a.discount} 할인")
        elif a.price and a.list_price and a.list_price > a.price:
            badges.append(f"{round((1 - a.price / a.list_price) * 100)}% 할인")

    image_rel = prep_image(Path(a.image).expanduser(), no)

    item = {
        "no": no,
        "title": a.title,
        "summary": a.summary,
        "price": a.price,
        "list_price": a.list_price,
        "badges": badges,
        "url": a.url,
        "image": image_rel,
        "added": datetime.now(SEOUL).strftime("%Y-%m-%d"),
    }
    items.append(item)
    data["meta"]["updated"] = datetime.now(SEOUL).strftime("%Y-%m-%d")
    save(data)

    build()
    print(f"추가 완료: {no:02d}번 · {a.title}")

    if a.dry_run:
        print("(dry-run) 커밋/푸시는 건너뜁니다.")
        return

    git("add", "-A")
    git("commit", "-m", f"{no:02d}번 추가: {a.title}")
    if a.no_push:
        print("(no-push) 커밋까지만 했습니다.")
        return
    git("push", "origin", "main")
    print(f"푸시 완료 · 1~2분 뒤 반영: {data['meta']['site']}")


if __name__ == "__main__":
    main()
