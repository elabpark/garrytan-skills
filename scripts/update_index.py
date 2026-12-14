#!/usr/bin/env python3
"""videos/ 폴더를 훑어 README.md 의 인덱스 섹션을 다시 만든다."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "videos"
README = ROOT / "README.md"
KST = timezone(timedelta(hours=9))

START = "<!-- INDEX:START -->"
END = "<!-- INDEX:END -->"


def read_front(path: Path, key: str) -> str:
    if not path.exists():
        return ""
    for line in path.read_text(encoding="utf-8").splitlines()[:30]:
        m = re.match(rf"^{key}:\s*(.+)$", line.strip())
        if m:
            return m.group(1).strip().strip('"')
    return ""


def main() -> None:
    rows = []
    for folder in sorted(VIDEOS.glob("*")):
        if not folder.is_dir():
            continue
        tr = folder / "transcript.md"
        title = ""
        url = ""
        if tr.exists():
            txt = tr.read_text(encoding="utf-8")
            m = re.search(r"^# (.+)$", txt, re.M)
            title = m.group(1).strip() if m else folder.name
            m = re.search(r"^- url: (\S+)$", txt, re.M)
            url = m.group(1) if m else ""
        has_prd = (folder / "PRD.md").exists()
        has_skill = (folder / "SKILL.md").exists()
        rows.append({
            "folder": folder.name,
            "title": title or folder.name,
            "url": url,
            "prd": has_prd,
            "skill": has_skill,
        })

    lines = [START, "", f"총 {len(rows)}편 처리됨 · 최근 갱신 "
             f"{datetime.now(KST).strftime('%Y-%m-%d %H:%M KST')}", ""]
    for r in rows:
        link = f"[{r['title']}]({r['url']})" if r["url"] else r["title"]
        parts = [f"**{r['folder'].split('_')[0]}.** {link}"]
        sub = []
        if r["prd"]:
            sub.append(f"[PRD](videos/{r['folder']}/PRD.md)")
        if r["skill"]:
            sub.append(f"[SKILL](videos/{r['folder']}/SKILL.md)")
        sub.append(f"[transcript](videos/{r['folder']}/transcript.md)")
        parts.append(" · ".join(sub))
        lines.append(f"- {parts[0]}  \n  {parts[1]}")
    lines += ["", END]
    block = "\n".join(lines)

    text = README.read_text(encoding="utf-8") if README.exists() else ""
    if START in text and END in text:
        text = re.sub(re.escape(START) + r".*?" + re.escape(END), block, text, flags=re.S)
    else:
        text = (text.rstrip() + "\n\n## 인덱스\n\n" + block + "\n") if text else block + "\n"
    README.write_text(text, encoding="utf-8")
    print(json.dumps({"entries": len(rows),
                      "with_prd": sum(r["prd"] for r in rows),
                      "with_skill": sum(r["skill"] for r in rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
