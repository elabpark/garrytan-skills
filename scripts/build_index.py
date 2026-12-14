#!/usr/bin/env python3
"""Regenerate README.md and INDEX.md from data/manifest.json."""
from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "manifest.json"
KST = timezone(timedelta(hours=9))

README = """# Garry Tan Skills

[Garry Tan](https://www.youtube.com/@GarryTan) (Y Combinator 대표) 채널의 영상을
**하루 1개씩** 자막으로 받아, 영상 1편당 **PRD 1개 + 스킬(SKILL.md) 1개**로
변환해 쌓는 저장소.

- 채널: <https://www.youtube.com/@GarryTan> (`UCIBgYfDjtWlbJhg--Z4sOgQ`)
- 처리 순서: **새 업로드가 있으면 그 최신 영상 먼저**, 없으면 미처리분 중 최신순
- 자막 원문: `transcripts/`, PRD+스킬: `skills/<slug>/`, 진행 상태: `data/manifest.json`
- 옵시디언 볼트에도 같은 내용이 미러링된다 (`scripts/sync_obsidian.py`)

## 진행 상황

{progress}

## 구조

```
scripts/refresh_manifest.py   채널 영상 목록 갱신 (yt-dlp, 신규 업로드 감지)
scripts/fetch_next.py         다음 영상 1개 자막 추출 → transcripts/
scripts/build_index.py        README/INDEX 재생성
scripts/sync_obsidian.py      옵시디언 볼트로 미러링
data/manifest.json            영상별 상태(pending / transcribed / done / no_transcript)
transcripts/NNN_<id>_<slug>.md  타임스탬프 자막 원문
skills/<slug>/PRD.md          영상 내용을 제품요구서 형태로 구조화
skills/<slug>/SKILL.md        영상에서 추출한 실행 가능한 스킬 문서
```

## 수동 실행

```bash
./.venv/Scripts/python.exe scripts/refresh_manifest.py
./.venv/Scripts/python.exe scripts/fetch_next.py
# → 출력된 transcript 를 읽고 skills/<slug>/PRD.md 와 SKILL.md 작성
./.venv/Scripts/python.exe scripts/mark_done.py --id <VIDEO_ID>
./.venv/Scripts/python.exe scripts/build_index.py
./.venv/Scripts/python.exe scripts/sync_obsidian.py
git add -A && git commit -m "..." && git push
```

## 완성된 PRD + 스킬

{skills}

---
_자동 생성: {now} KST_
"""


def main() -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    videos = data["videos"]
    counts: dict[str, int] = {}
    for v in videos:
        counts[v["status"]] = counts.get(v["status"], 0) + 1

    done = counts.get("done", 0)
    total = len(videos)
    bar_filled = int(round(done / total * 20)) if total else 0
    bar = "█" * bar_filled + "░" * (20 - bar_filled)
    progress = "\n".join([
        f"- 전체 영상: **{total}개**",
        f"- 스킬 완성: **{done}개** `{bar}` {done / total * 100:.1f}%" if total else "",
        f"- 자막만 추출: {counts.get('transcribed', 0)}개",
        f"- 대기: {counts.get('pending', 0)}개",
        f"- 자막 없음: {counts.get('no_transcript', 0)}개",
    ])

    rows = []
    for v in videos:
        if v["status"] != "done" or not v.get("skill"):
            continue
        day = (v.get("processed_at") or "")[:10]
        rows.append(f"- `{day}` [{v['title']}]({v['skill']}) — [영상]({v['url']}) · [자막]({v.get('transcript', '')})")
    skills = "\n".join(rows) if rows else "_아직 없음._"

    text = README.format(
        progress=progress,
        skills=skills,
        now=datetime.now(KST).strftime("%Y-%m-%d %H:%M"),
    )
    (ROOT / "README.md").write_text(text, encoding="utf-8")

    lines = ["# 전체 영상 목록", "", f"총 {total}개 · 최신순", ""]
    mark = {"done": "✅", "transcribed": "📝", "pending": "⬜", "no_transcript": "🚫"}
    for v in videos:
        link = f"[{v['title']}]({v['skill']})" if v["status"] == "done" and v.get("skill") else v["title"]
        lines.append(f"{v['seq']:03d}. {mark.get(v['status'], '?')} {link} — [{v['id']}]({v['url']})")
    (ROOT / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"total": total, "counts": counts}, ensure_ascii=False))


if __name__ == "__main__":
    main()
