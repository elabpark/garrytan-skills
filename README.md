# Garry Tan Skills

[Garry Tan](https://www.youtube.com/@GarryTan) (Y Combinator 대표) 채널의 영상을
**하루 1개씩** 자막으로 받아, 영상 1편당 **PRD 1개 + 스킬(SKILL.md) 1개**로
변환해 쌓는 저장소.

- 채널: <https://www.youtube.com/@GarryTan> (`UCIBgYfDjtWlbJhg--Z4sOgQ`)
- 처리 순서: **새 업로드가 있으면 그 최신 영상 먼저**, 없으면 미처리분 중 최신순
- 자막 원문: `transcripts/`, PRD+스킬: `skills/<slug>/`, 진행 상태: `data/manifest.json`
- 옵시디언 볼트에도 같은 내용이 미러링된다 (`scripts/sync_obsidian.py`)

## 진행 상황

- 전체 영상: **158개**
- 스킬 완성: **1개** `░░░░░░░░░░░░░░░░░░░░` 0.6%
- 자막만 추출: 0개
- 대기: 157개
- 자막 없음: 0개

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

- `2026-12-14` [Change the Game Before the Game Changes You](skills/change-the-game-before-the-game-changes-you/SKILL.md) — [영상](https://www.youtube.com/watch?v=ZVpVvGWy46Q) · [자막](transcripts/001_ZVpVvGWy46Q_change-the-game-before-the-game-changes-you.md)

---
_자동 생성: 2026-12-14 20:24 KST_
