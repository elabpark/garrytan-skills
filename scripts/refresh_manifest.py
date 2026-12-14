#!/usr/bin/env python3
"""Refresh data/manifest.json from Garry Tan's YouTube channel.

Existing entries keep their status; new uploads are inserted at the front
(newest-first ordering) with status "pending".
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "manifest.json"
CHANNEL = "https://www.youtube.com/@GarryTan/videos"
PY = ROOT / ".venv" / "Scripts" / "python.exe"
if not PY.exists():  # non-Windows fallback
    PY = ROOT / ".venv" / "bin" / "python"


def list_channel() -> list[dict]:
    cmd = [
        str(PY), "-m", "yt_dlp", "--flat-playlist", "--ignore-errors",
        "--print", "%(id)s\t%(title)s\t%(duration)s", CHANNEL,
    ]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=600)
    rows = []
    for line in out.stdout.splitlines():
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 3 or len(parts[0]) != 11:
            continue
        vid, title, dur = parts
        rows.append({
            "id": vid,
            "title": title,
            "duration_s": int(dur) if dur.isdigit() else None,
            "url": f"https://www.youtube.com/watch?v={vid}",
        })
    if not rows:
        sys.stderr.write(out.stderr[-2000:])
        raise SystemExit("yt-dlp returned no videos")
    return rows


def main() -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    old = {}
    if MANIFEST.exists():
        old = {v["id"]: v for v in json.loads(MANIFEST.read_text(encoding="utf-8"))["videos"]}

    fresh = list_channel()
    videos = []
    for v in fresh:  # yt-dlp returns newest-first
        prev = old.get(v["id"], {})
        videos.append({
            "id": v["id"],
            "title": v["title"],
            "duration_s": v["duration_s"],
            "url": v["url"],
            "status": prev.get("status", "pending"),
            "transcript": prev.get("transcript"),
            "skill": prev.get("skill"),
            "processed_at": prev.get("processed_at"),
            "note": prev.get("note"),
        })
    for i, v in enumerate(videos, 1):
        v["seq"] = i

    payload = {
        "channel": "https://www.youtube.com/@GarryTan",
        "channel_id": "UCIBgYfDjtWlbJhg--Z4sOgQ",
        "order": "newest-first",
        "total": len(videos),
        "videos": videos,
    }
    MANIFEST.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    added = [v["id"] for v in videos if v["id"] not in old]
    counts: dict[str, int] = {}
    for v in videos:
        counts[v["status"]] = counts.get(v["status"], 0) + 1
    print(json.dumps({"total": len(videos), "new": added, "status_counts": counts}, ensure_ascii=False))


if __name__ == "__main__":
    main()
