#!/usr/bin/env python3
"""모어톡 자체 스토리북 Part 2(Story 7~12) 핵심 어휘 추출 — 미니노트 세트에 이어 넣을 JSON.

  입력: /workspace/moretalk_storybook_parts/part2/*.pdf  (김세진(@kimsejin826) 비서 제작분)
        - 4-Part 판: Part 1~4 쪽의 KEY WORDS & PHRASES (한 장에 4~5개)
        - 스타터 판: STORY TIME 쪽의 KEY WORDS (이야기마다 4개)
  출력: 표준출력으로 day 목록 JSON

실행:
    python3 scripts/extract-storybook-part2-vocab.py bk-story1
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pymupdf

PARTS = Path("/workspace/moretalk_storybook_parts/part2")

# 세트 → (PDF 파일, 쪽 구성, 시작 쪽 인덱스(0부터), 이야기별 쪽수, 스타터 여부)
SOURCES = {
    "bk-starter": ("0-MoreTalk_Starter_Level50_Vol2.pdf", 1, 6, 2, True),
    "bk-story1": ("0-MoreTalk_StoryBook_Vol1_4Part_Part2.pdf", 1, 6, 5, False),
    "bk-story2": ("0-MoreTalk_StoryBook_Lv2_4Part_Part2.pdf", 1, 6, 5, False),
    "bk-adult1": ("0-MoreTalk_Adult_StoryBook_Vol1_4Part_Part2.pdf", 1, 6, 5, False),
    "bk-adult2": ("0-MoreTalk_Adult_StoryBook_Vol2_4Part_Part2.pdf", 1, 6, 5, False),
}

# 이야기 7~12 제목 — LMS 스토리북 PDF·뷰어와 같은 값
TITLES = {
    "bk-starter": [
        (7, "할머니의 정원", "Grandma's Garden"),
        (8, "거품 목욕", "Bubble Bath"),
        (9, "잃어버린 벙어리장갑", "The Lost Mitten"),
        (10, "팬케이크 시간", "Pancake Time"),
        (11, "우리 아기 동생", "My Baby Brother"),
        (12, "시장에서", "At the Market"),
    ],
    "bk-story1": [
        (7, "콩쥐팥쥐", "Kongjwi and Patjwi"),
        (8, "선녀와 나무꾼", "The Woodcutter and the Fairy"),
        (9, "금도끼 은도끼", "The Golden Axe"),
        (10, "신데렐라", "Cinderella"),
        (11, "빨간 모자", "Little Red Riding Hood"),
        (12, "백설공주", "Snow White"),
    ],
    "bk-story2": [
        (7, "피터 팬", "Peter Pan"),
        (8, "오즈의 마법사", "The Wizard of Oz"),
        (9, "알라딘과 요술 램프", "Aladdin and the Wonderful Lamp"),
        (10, "피노키오", "Pinocchio"),
        (11, "해와 달이 된 오누이", "The Sun and the Moon"),
        (12, "혹부리 영감", "The Old Man with the Lump"),
    ],
    "bk-adult1": [
        (7, "제인 에어", "Jane Eyre"),
        (8, "크리스마스 캐럴", "A Christmas Carol"),
        (9, "노인과 바다", "The Old Man and the Sea"),
        (10, "프랑켄슈타인", "Frankenstein"),
        (11, "도리안 그레이의 초상", "The Picture of Dorian Gray"),
        (12, "노트르담의 꼽추", "The Hunchback of Notre-Dame"),
    ],
    "bk-adult2": [
        (7, "폭풍의 언덕", "Wuthering Heights"),
        (8, "삼총사", "The Three Musketeers"),
        (9, "두 도시 이야기", "A Tale of Two Cities"),
        (10, "안나 카레니나", "Anna Karenina"),
        (11, "드라큘라", "Dracula"),
        (12, "시라노 드 베르주라크", "Cyrano de Bergerac"),
    ],
}

NUMBER_LINE = re.compile(r"^\s*(\d{1,2})\s*$")
NUMBER_WORD = re.compile(r"^\s*(\d{1,2})\s+(\S.*)$")
WORD_IPA_KO = re.compile(r"^(.*?)\s*(/[^/]{1,40}/)\s*([가-힣].*)$")
WORD_KO = re.compile(r"^([A-Za-z][A-Za-z'’\- ]*?)\s+([가-힣].*)$")


def key_block(text: str) -> str:
    start = text.find("KEY WORDS")
    if start < 0:
        # 스타터 판은 머리글이 자간 벌림("K E Y W O R D S")으로 그려집니다.
        spaced = re.search(r"K\s*E\s*Y\s*W\s*O\s*R\s*D\s*S", text)
        if not spaced:
            return ""
        start = spaced.start()
    block = text[start:]
    end = len(block)
    for stop in ("LET’S TALK", "LET'S TALK", "ANSWER STARTERS", "TALK ABOUT IT", "TEACHER TIP", "R E A D & S A Y"):
        found = block.find(stop, 15)
        if 0 <= found < end:
            end = found
    return block[:end]


POS_KO = {"n.": "명사", "v.": "동사", "adj.": "형용사", "adv.": "부사", "prep.": "전치사", "phr.": "표현"}


def story_sentences(text: str) -> list[str]:
    """스타터 STORY TIME 쪽의 문장들 — 단어 예문을 그 이야기 문장에서 고를 때 씁니다."""
    lines = [line.strip() for line in text.splitlines()]
    sentences: list[str] = []
    for index, line in enumerate(lines):
        if re.fullmatch(r"\d{2}", line) and index + 1 < len(lines):
            sentences.append(lines[index + 1])
    return sentences


def parse_starter(block: str, sentences: list[str]) -> list[dict]:
    """스타터 KEY WORDS — 단어 / 품사 / IPA / 뜻 네 줄씩."""
    lines = [line.strip() for line in block.splitlines() if line.strip()]
    items: list[dict] = []
    index = 0
    # 머리글 2줄(K E Y W O R D S · 4 words · …)은 건너뜁니다.
    while index < len(lines) and not re.match(r"^[A-Za-z][A-Za-z'’\-]*$", lines[index]):
        index += 1
    while index + 3 < len(lines):
        en, pos, ipa, ko = lines[index : index + 4]
        if not re.match(r"^[A-Za-z]", en) or not ipa.startswith("/") or not re.match(r"^[가-힣]", ko):
            break
        found = next((s for s in sentences if re.search(rf"\b{re.escape(en)}(s|es|ed|ing|d)?\b", s, re.I)), "")
        items.append(
            {
                "en": en,
                "ipa": ipa,
                "pos": POS_KO.get(pos.lower(), "단어"),
                "ko": ko,
                "ex": found,
                "tip": "",
            }
        )
        index += 4
    return items


def parse_entries(block: str) -> list[dict]:
    lines = [line.strip() for line in block.splitlines()]
    items: list[dict] = []
    current: dict | None = None
    step = 0

    for line in lines:
        if not line or line.startswith("KEY WORDS") or "meaning" in line or "meaning · example" in line:
            continue
        if re.match(r"^(word or chunk|item)\b", line, re.I):
            continue

        number_word = NUMBER_WORD.match(line)
        number_only = NUMBER_LINE.match(line)
        if number_only:
            current = {"step": 0}
            items.append(current)
            continue
        if number_word:
            current = {"step": 0}
            items.append(current)
            line = number_word.group(2).strip()

        if current is None:
            continue

        if current["step"] == 0:
            parsed = WORD_IPA_KO.match(line) or WORD_KO.match(line)
            if parsed:
                current["en"] = parsed.group(1).strip()
                if parsed.lastindex == 3:
                    current["ipa"] = parsed.group(2).strip()
                    current["ko"] = parsed.group(3).strip()
                else:
                    current["ipa"] = ""
                    current["ko"] = parsed.group(2).strip()
                current["step"] = 1
            continue

        if re.match(r"^also\b", line, re.I):
            words = re.sub(r"^also\s*:?\s*", "", line, flags=re.I).strip()
            words = re.sub(r"\s*[,·]\s*", " · ", words)
            current["tip"] = "비슷한 말: " + words
            current["step"] = 3
            continue

        if current["step"] == 1:
            current["ex"] = line
            current["step"] = 2
            continue

    cleaned = []
    for item in items:
        if not item.get("en"):
            continue
        en = item["en"]
        cleaned.append(
            {
                "en": en,
                "ipa": item.get("ipa", ""),
                "pos": "표현" if " " in en else "단어",
                "ko": item.get("ko", ""),
                "ex": item.get("ex", ""),
                "tip": item.get("tip", ""),
            }
        )
    return cleaned


def dedupe(items: list[dict]) -> list[dict]:
    """한 작품 안에서 같은 표현이 두 Part 에 나오면 한 번만 — 앞에 나온 쪽을 남깁니다."""
    seen: set[str] = set()
    result: list[dict] = []
    for item in items:
        key = item["en"].lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(item)
    return result


def extract(set_id: str) -> list[dict]:
    file_name, first_page, story_count, per_story, is_starter = SOURCES[set_id]
    days: list[dict] = []
    with pymupdf.open(PARTS / file_name) as doc:
        for order, (number, ko, en) in enumerate(TITLES[set_id]):
            items: list[dict] = []
            if is_starter:
                page_text = doc[first_page + order * per_story].get_text()
                items = parse_starter(key_block(page_text), story_sentences(page_text))
            else:
                for step in range(per_story):
                    page_index = first_page + order * per_story + step
                    items.extend(parse_entries(key_block(doc[page_index].get_text())))
            days.append(
                {
                    "label": f"Story {number}" if is_starter else f"작품 {number}",
                    "name": ko,
                    "note": en if is_starter else "Part 1~4",
                    "items": dedupe(items),
                }
            )
    return days


def main() -> int:
    set_id = sys.argv[1] if len(sys.argv) > 1 else "bk-story1"
    days = extract(set_id)
    print(json.dumps(days, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
