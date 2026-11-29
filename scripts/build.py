#!/usr/bin/env python3
"""items.json + template.html -> index.html

index.html 은 손으로 고치지 말고 items.json 을 고친 뒤 이 스크립트를 돌린다.
    python3 scripts/build.py
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEMS = ROOT / "items.json"
TEMPLATE = ROOT / "template.html"
OUT = ROOT / "index.html"


def won(n: int) -> str:
    return f"{int(n):,}원"


def summary_html(text: str) -> str:
    """' · ' 로 나뉜 스펙 라벨이 어색하게 끊기지 않게, 조각 단위로만 줄바꿈되게 감싼다."""
    parts = [p.strip() for p in re.split(r"\s*·\s*", text) if p.strip()]
    if len(parts) <= 1:
        return html.escape(text)
    joiner = '<span class="d">·</span>'
    return joiner.join(f"<span>{html.escape(p)}</span>" for p in parts)


def title_html(text: str) -> str:
    """'(RD210/화이트)' 같은 괄호 묶음은 중간에서 줄바꿈되지 않게 감싼다."""
    esc = html.escape(text)
    return re.sub(r"(\([^)]{1,24}\))", r'<span class="nb">\1</span>', esc)


def card_html(item: dict) -> str:
    no = int(item["no"])
    title = html.escape(item["title"])
    title_markup = title_html(item["title"])
    summary = summary_html(item.get("summary", ""))
    url = html.escape(item["url"], quote=True)
    image = html.escape(item["image"], quote=True)
    badges = item.get("badges") or []

    badge_html = []
    for i, b in enumerate(badges):
        if i == 0:
            badge_html.append(f'<span class="off">{html.escape(b)}</span>')
        else:
            badge_html.append(f'<span class="ship">{html.escape(b)}</span>')
    price_html = "".join(badge_html)
    if item.get("price"):
        price_html = f"<b>{won(item['price'])}</b>" + price_html

    key = html.escape(
        f"{no} {no:02d} {item['title']} {item.get('summary','')}".strip(), quote=True
    )

    return f"""    <a class="card" href="{url}" target="_blank" rel="noopener noreferrer" data-no="{no}" data-key="{key}" aria-label="{no}번 {title}">{chr(10)}\
      <span class="num" aria-hidden="true">{no:02d}</span>{chr(10)}\
      <div class="body">{chr(10)}\
        <p class="name">{title_markup}</p>{chr(10)}\
        <p class="sum">{summary}</p>{chr(10)}\
        <div class="price">{price_html}</div>{chr(10)}\
      </div>{chr(10)}\
      <img class="thumb" src="{image}" alt="{title}" width="72" height="72" loading="lazy" decoding="async">{chr(10)}\
    </a>"""


def pretty_date(iso: str) -> str:
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", iso or "")
    return f"{m.group(1)}.{m.group(2)}.{m.group(3)}" if m else iso


def build() -> str:
    data = json.loads(ITEMS.read_text(encoding="utf-8"))
    meta = data["meta"]
    items = sorted(data.get("items", []), key=lambda i: int(i["no"]))

    nums = [int(i["no"]) for i in items]
    dupe = {n for n in nums if nums.count(n) > 1}
    if dupe:
        raise SystemExit(f"번호가 겹칩니다: {sorted(dupe)}")

    cards = "\n".join(card_html(i) for i in items) if items else (
        '    <p class="empty on">아직 올라온 제품이 없어요.</p>'
    )

    values = {
        "{{TITLE}}": html.escape(meta["title"]),
        "{{DESC}}": html.escape(meta["desc"]),
        "{{SITE_URL}}": html.escape(meta["site"]),
        "{{CHANNEL}}": html.escape(meta["channel"]),
        "{{TAGLINE}}": html.escape(meta["tagline"]).replace("\n", "<br>"),
        "{{IG_URL}}": html.escape(meta["instagram"]["url"], quote=True),
        "{{IG_HANDLE}}": html.escape(meta["instagram"]["handle"]),
        "{{YT_URL}}": html.escape(meta["youtube"]["url"], quote=True),
        "{{YT_HANDLE}}": html.escape(meta["youtube"]["handle"]),
        "{{DISCLOSURE}}": html.escape(meta["disclosure"]),
        "{{UPDATED}}": html.escape(pretty_date(meta.get("updated", ""))),
        "{{COUNT}}": str(len(items)),
        "{{CARDS}}": cards,
    }

    out = TEMPLATE.read_text(encoding="utf-8")
    for k, v in values.items():
        out = out.replace(k, v)
    OUT.write_text(out, encoding="utf-8")
    return str(OUT)


if __name__ == "__main__":
    path = build()
    data = json.loads(ITEMS.read_text(encoding="utf-8"))
    print(f"built {path} · {len(data.get('items', []))}개 상품")
