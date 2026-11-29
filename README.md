# 이거 살 말? — 번호순 링크 페이지

인스타그램 [@hadesag0341](https://www.instagram.com/hadesag0341/) · 유튜브 [@igusalmal](https://www.youtube.com/@igusalmal)
영상에서 "프로필 링크 1번!" 이라고 말한 제품을 번호 그대로 찾는 페이지입니다.

- 라이브: https://jominsu039-code.github.io/igusalmal-links/
- 구조: `items.json`(데이터) + `template.html`(디자인) → `scripts/build.py` → `index.html`
- `index.html` 은 직접 고치지 마세요. 빌드하면 덮어써집니다.

## 상품 추가 (1줄)

```bash
python3 scripts/add_item.py \
  --title "상품명 그대로" \
  --summary "4L 대용량 · 상부급수 · 통세척" \
  --price 21990 --list-price 49500 \
  --url "https://link.coupang.com/a/xxxxxx" \
  --image ~/Downloads/thumb.jpg
```

- 번호는 마지막 번호 + 1로 자동 지정 (`--no 5` 로 직접 지정 가능)
- 이미지는 `assets/item-NN.jpg` 로 720px 이하로 줄여 저장
- 끝나면 `index.html` 재생성 → 커밋 → `origin main` 푸시까지 한 번에
- 미리보기만: `--dry-run` / 커밋만: `--no-push`
- 배지 직접 지정: `--badges "55% 할인,무료배송"` (없으면 정가로 할인율 자동 계산)

## 파일

- `items.json` — 채널 정보 + 상품 배열 (번호·이름·요약·가격·배지·제휴 링크·썸네일)
- `template.html` — 디자인/CSS/검색 스크립트 (420px 모바일 기준)
- `scripts/build.py` — `items.json` → `index.html`
- `scripts/add_item.py` — 상품 추가 + 빌드 + 커밋 + 푸시
- `scripts/make_assets.py` — 프로필·썸네일·OG 이미지 생성 (1회용)
- `assets/` — 프로필, 썸네일, OG 카드

## 고지

이 페이지의 일부 링크는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.
