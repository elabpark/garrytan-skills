#!/usr/bin/env python3
"""Mark a video as done (skill authored) in data/manifest.json."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "manifest.json"
KST = timezone(timedelta(hours=9))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True, help="YouTube video id")
    ap.add_argument("--skill", help="skill path relative to repo root")
    ap.add_argument("--prd", help="PRD path relative to repo root")
    args = ap.parse_args()

    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for v in data["videos"]:
        if v["id"] != args.id:
            continue
        skill = args.skill or v.get("skill")
        prd = args.prd or v.get("prd")
        # 영상 1편 = PRD 1개 + SKILL 1개. 둘 다 실재해야 done 으로 넘어간다.
        for label, rel in (("skill", skill), ("prd", prd)):
            if not rel or not (ROOT / rel).exists():
                raise SystemExit(f"{label} file not found: {rel}")
        v["skill"] = skill
        v["prd"] = prd
        v["status"] = "done"
        v["processed_at"] = datetime.now(KST).isoformat(timespec="seconds")
        MANIFEST.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"ok": True, "id": v["id"], "skill": skill, "prd": prd},
                         ensure_ascii=False))
        return
    raise SystemExit(f"video id not found in manifest: {args.id}")


if __name__ == "__main__":
    main()
