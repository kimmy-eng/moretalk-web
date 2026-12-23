#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""매일 아침 갱신되는 모어톡 미니노트 주제 세트(01·02·03·04·05·08 6개)를 공용 JSON으로 내보낸다.

- 원본:  study/index.html 안의 SETS 배열 + DAILY_LATEST
         (매일 08:30 예약 작업이 이 두 곳에 새 회차(Day)를 누적한다)
- 결과:  study/sets/topics.json  — 두 사이트(모어톡 미니노트 · DJ Tutor 미니노트)가
         함께 읽는 공용 데이터. DJ Tutor 홈페이지가 이 파일을 fetch 해서
         성인용 필터를 거쳐 같은 회차·표현을 보여 준다.

사용:
    python3 scripts/export_study_topics.py      # study/sets/topics.json 갱신
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY_HTML = ROOT / "study" / "index.html"
OUT = ROOT / "study" / "sets" / "topics.json"
KST = timezone(timedelta(hours=9))


def load_sets(html: str) -> list:
    i = html.index("  var SETS = [")
    j = html.index("\n  ];", i)
    block = html[i + len("  var SETS = ") : j + 4].strip()
    if block.endswith(","):
        block = block[:-1]
    # JSON 객체 끝의 trailing comma 제거
    block = re.sub(r",\s*([}\]])", r"\1", block)
    data = json.loads(block)
    if not isinstance(data, list) or not data:
        raise SystemExit("SETS 배열을 읽지 못했습니다.")
    return data


def load_daily_latest(html: str) -> dict:
    m = re.search(r'var\s+DAILY_LATEST\s*=\s*\{\s*setId\s*:\s*"([^"]+)"\s*,\s*day\s*:\s*(\d+)\s*\}\s*;', html)
    if not m:
        raise SystemExit("DAILY_LATEST 를 읽지 못했습니다.")
    return {"setId": m.group(1), "day": int(m.group(2))}


def main() -> None:
    html = STUDY_HTML.read_text(encoding="utf-8")
    sets = load_sets(html)
    daily = load_daily_latest(html)

    out_sets = []
    for s in sets:
        days = s.get("days", [])
        out = dict(s)
        out["dayCount"] = len(days)
        out["itemCount"] = sum(len(d.get("items", [])) for d in days)
        out_sets.append(out)

    payload = {
        "schema": "moretalk.daily-topics.v1",
        "generatedAt": datetime.now(KST).strftime("%Y-%m-%d"),
        "source": "moretalk-web/study/index.html — SETS 배열 + DAILY_LATEST",
        "note": (
            "모어톡 미니노트 · DJ Tutor 미니노트가 함께 읽는 매일 갱신 주제 세트(01·02·03·04·05·08 6개) 공용 원본. "
            "수정은 study/index.html 의 SETS 를 고친 뒤 scripts/export_study_topics.py 를 실행해 다시 만듭니다. "
            "성인 사이트(DJ Tutor) 노출 필터는 각 사이트의 상수표 한 곳에서 관리합니다."
        ),
        "dailyLatest": daily,
        "sets": out_sets,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"wrote {OUT} — sets {len(out_sets)}, items {sum(s['itemCount'] for s in out_sets)}, dailyLatest {daily}")


if __name__ == "__main__":
    sys.exit(main())
