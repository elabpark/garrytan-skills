# Garry Tan Skills

[Garry Tan](https://www.youtube.com/@GarryTan) (Y Combinator 대표) 채널의 영상을
**하루 1개씩** 자막으로 받아, 실행 가능한 스킬(SKILL.md) 문서로 변환해 쌓는 저장소.

- 채널: <https://www.youtube.com/@GarryTan> (`UCIBgYfDjtWlbJhg--Z4sOgQ`)
- 처리 순서: 최신 영상 → 과거 영상
- 자막 원문: `transcripts/`, 변환된 스킬: `skills/`, 진행 상태: `data/manifest.json`

## 진행 상황

- 전체 영상: **158개**
- 스킬 완성: **1개** `░░░░░░░░░░░░░░░░░░░░` 0.6%
- 자막만 추출: 0개
- 대기: 157개
- 자막 없음: 0개

## 구조

```
scripts/refresh_manifest.py   채널 영상 목록 갱신 (yt-dlp)
scripts/fetch_next.py         다음 영상 1개 자막 추출 → transcripts/
scripts/build_index.py        README/INDEX 재생성
data/manifest.json            영상별 상태(pending / transcribed / done / no_transcript)
transcripts/NNN_<id>_<slug>.md  타임스탬프 자막 원문
skills/<slug>/SKILL.md        영상에서 추출한 스킬 문서
```

## 수동 실행

```bash
./.venv/Scripts/python.exe scripts/refresh_manifest.py
./.venv/Scripts/python.exe scripts/fetch_next.py
# → 출력된 transcript 를 읽고 skills/<slug>/SKILL.md 작성
./.venv/Scripts/python.exe scripts/build_index.py
git add -A && git commit -m "..." && git push
```

## 완성된 스킬

- `2026-12-14` [Change the Game Before the Game Changes You](skills/change-the-game-before-the-game-changes-you/SKILL.md) — [영상](https://www.youtube.com/watch?v=ZVpVvGWy46Q) · [자막](transcripts/001_ZVpVvGWy46Q_change-the-game-before-the-game-changes-you.md)

---
_자동 생성: 2026-12-14 20:19 KST_
