#!/usr/bin/env python3
"""완성된 PRD + SKILL 을 옵시디언 볼트로 미러링한다.

대상: D:/obsidian/GarryTan/
  _index.md                  MOC (전체 목록 + 진행률)
  NNN_<slug>.md              영상 1편 노트 (PRD + SKILL 본문 합본)
  transcripts/NNN_<slug>.md  자막 원문

환경변수 GARRYTAN_VAULT 로 대상 폴더를 바꿀 수 있다.
"""
from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "manifest.json"
VAULT = Path(os.environ.get("GARRYTAN_VAULT", r"D:/obsidian/YouTube/GarryTan"))
KST = timezone(timedelta(hours=9))


def strip_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw = text[3:end]
    body = text[end + 4:].lstrip("\n")
    meta = {}
    for line in raw.splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line.strip())
        if m:
            meta[m.group(1)] = m.group(2).strip().strip('"')
    return meta, body


def main() -> None:
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    videos = data["videos"]
    (VAULT / "transcripts").mkdir(parents=True, exist_ok=True)

    written = []
    for v in videos:
        if v.get("status") != "done":
            continue
        slug = v.get("slug") or Path(v["skill"]).parent.name
        prd_p = ROOT / v["prd"]
        skill_p = ROOT / v["skill"]
        if not (prd_p.exists() and skill_p.exists()):
            continue

        _, prd_body = strip_frontmatter(prd_p.read_text(encoding="utf-8"))
        skill_meta, skill_body = strip_frontmatter(skill_p.read_text(encoding="utf-8"))

        stem = f"{v['seq']:03d}_{slug}"
        if v.get("transcript"):
            src = ROOT / v["transcript"]
            if src.exists():
                shutil.copyfile(src, VAULT / "transcripts" / f"{stem}.md")

        note = [
            "---",
            "type: garrytan-video",
            f"video_id: {v['id']}",
            f"title: {json.dumps(v['title'], ensure_ascii=False)}",
            f"url: {v['url']}",
            f"duration_s: {v.get('duration_s')}",
            f"processed: {v.get('processed_at', '')}",
            f"skill_name: {skill_meta.get('name', slug)}",
            "source: https://github.com/elabpark/garrytan-skills",
            "tags: [garrytan, yc, startup, skill]",
            "---",
            "",
            f"# {v['seq']:03d}. {v['title']}",
            "",
            f"[영상 보기]({v['url']}) · [[transcripts/{stem}|자막 원문]] · "
            f"[GitHub](https://github.com/elabpark/garrytan-skills/tree/main/skills/{slug})",
            "",
            "## PRD",
            "",
            prd_body.strip(),
            "",
            "## SKILL",
            "",
            skill_body.strip(),
            "",
        ]
        (VAULT / f"{stem}.md").write_text("\n".join(note), encoding="utf-8")
        written.append(stem)

    done = sum(1 for v in videos if v.get("status") == "done")
    total = len(videos)
    idx = [
        "---",
        "type: moc",
        "tags: [garrytan, yc, startup]",
        "---",
        "",
        "# Garry Tan 일일 스킬",
        "",
        "[채널](https://www.youtube.com/@GarryTan) 영상을 하루 1편씩 자막 → PRD 1개 + 스킬 1개로 변환.",
        f"원본 저장소: https://github.com/elabpark/garrytan-skills",
        "",
        f"진행: **{done} / {total}편** · 갱신 {datetime.now(KST).strftime('%Y-%m-%d %H:%M')} KST",
        "",
        "## 완료",
        "",
    ]
    for v in videos:
        if v.get("status") != "done":
            continue
        slug = v.get("slug") or Path(v["skill"]).parent.name
        idx.append(f"- [[{v['seq']:03d}_{slug}|{v['title']}]]")
    if done == 0:
        idx.append("_아직 없음._")
    (VAULT / "_index.md").write_text("\n".join(idx) + "\n", encoding="utf-8")

    print(json.dumps({"vault": str(VAULT).replace("\\", "/"),
                      "notes_written": len(written), "done": done, "total": total},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
