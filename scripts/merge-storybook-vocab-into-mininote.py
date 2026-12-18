#!/usr/bin/env python3
"""모어톡 미니노트(study/index.html)의 스토리북 세트에 다음 회차(Story 7~12)를 이어 붙입니다.

  · 회차 데이터는 extract-storybook-part2-vocab.py 가 PDF에서 뽑은 JSON 을 씁니다.
  · 이미 들어 있는 회차 라벨("작품 7"·"Story 7")은 다시 넣지 않습니다 — 두 번 돌려도 안전.

실행:
    python3 scripts/merge-storybook-vocab-into-mininote.py bk-story1 /tmp/bk-story1.json
    python3 scripts/merge-storybook-vocab-into-mininote.py --all   # 다섯 세트 한 번에
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent
INDEX = WEB / "study" / "index.html"
SETS = ["bk-starter", "bk-story1", "bk-story2", "bk-adult1", "bk-adult2"]

# 세트별로 바뀌는 안내 문구 (편수)
TEXT_UPDATES = [
    ("모어톡 자체 교재 세트 (교재 9종 · 609개 표현)", "모어톡 자체 교재 세트 (교재 9종 · 1070개 표현)"),
    ('"sub": "6편 · 3~6단어 문장"', '"sub": "12편 · 3~6단어 문장"'),
    ('"tag": "스토리북 Vol.1 — 전래·명작 6편"', '"tag": "스토리북 Vol.1 — 전래·명작 12편"'),
    ('"title": "스토리북 Vol.1 — 전래·명작 6편"', '"title": "스토리북 Vol.1 — 전래·명작 12편"'),
    ('"sub": "전래·명작 6편 · Part 1~4"', '"sub": "전래·명작 12편 · Part 1~4"'),
    ('"tag": "스토리북 Lv.2 — 중급 6편"', '"tag": "스토리북 Lv.2 — 중급 12편"'),
    ('"title": "스토리북 Lv.2 — 중급 6편"', '"title": "스토리북 Lv.2 — 중급 12편"'),
    ('"sub": "중급 6편 · Part 1~4"', '"sub": "중급 12편 · Part 1~4"'),
    ('"sub": "6편 · 3~6단어 문장"', '"sub": "12편 · 3~6단어 문장"'),
    ('"sub": "명작·뮤지컬 6편 · Part 1~4"', '"sub": "명작·뮤지컬 12편 · Part 1~4"'),
    ('"sub": "영화·드라마 6편 · Part 1~4"', '"sub": "영화·드라마 12편 · Part 1~4"'),
]


def item_line(item: dict) -> str:
    return "          " + json.dumps(item, ensure_ascii=False).replace('"', '"')


def day_block(day: dict) -> str:
    head = "        " + json.dumps(
        {"label": day["label"], "name": day["name"], "note": day["note"]}, ensure_ascii=False
    )[:-1]  # 마지막 '}' 떼고 items 붙이기
    items = ",\n".join(item_line(item) for item in day["items"])
    return f"{head}, \"items\": [\n{items}\n        ]}}"


def days_array_span(text: str, set_id: str) -> tuple[int, int]:
    """세트의 "days": [ … ] 에서 '[' 위치와 짝이 맞는 ']' 위치."""
    anchor = text.index(f'"id": "{set_id}"')
    start = text.index('"days": [', anchor) + len('"days": [') - 1
    depth = 0
    in_string = False
    escape = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
            if depth == 0:
                return start, index
    raise ValueError(f"{set_id} days 배열을 찾지 못했습니다")


def apply_set(text: str, set_id: str, days: list[dict]) -> tuple[str, int]:
    start, end = days_array_span(text, set_id)
    block = text[start : end + 1]
    existing = set(re.findall(r'"label": "([^"]+)"', block))
    fresh = [day for day in days if day["label"] not in existing]
    if not fresh:
        return text, 0
    insert = ",\n" + ",\n".join(day_block(day) for day in fresh)
    return text[:end] + insert + text[end:], len(fresh)


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        payload = {}
        for set_id in SETS:
            output = subprocess.run(
                [sys.executable, str(WEB / "scripts" / "extract-storybook-part2-vocab.py"), set_id],
                capture_output=True,
                text=True,
                check=True,
            )
            payload[set_id] = json.loads(output.stdout)
    elif len(sys.argv) == 3:
        payload = {sys.argv[1]: json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))}
    else:
        print(__doc__)
        return 2

    text = INDEX.read_text(encoding="utf-8")
    for set_id, days in payload.items():
        text, added = apply_set(text, set_id, days)
        print(f"  {set_id}: {added}개 회차 추가")

    for old, new in TEXT_UPDATES:
        if old in text:
            text = text.replace(old, new)

    INDEX.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
