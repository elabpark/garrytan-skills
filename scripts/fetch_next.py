#!/usr/bin/env python3
"""Pick the next pending video and write its subtitle transcript to disk.

Prints a JSON object describing the picked video so the agent can author the
skill from the saved transcript. Does NOT write the skill itself.

Usage:
    python scripts/fetch_next.py            # next pending video
    python scripts/fetch_next.py --id XXXX  # a specific video id
    python scripts/fetch_next.py --count 3  # several in one run
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "manifest.json"
TDIR = ROOT / "transcripts"
KST = timezone(timedelta(hours=9))
LANGS = ["en", "en-US", "en-GB"]


def slugify(title: str) -> str:
    s = title.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    s = re.sub(r"-{2,}", "-", s)
    return (s or "video")[:48].strip("-")


def ts(sec: float) -> str:
    sec = int(sec)
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def fetch(video_id: str):
    api = YouTubeTranscriptApi()
    try:
        return api.fetch(video_id, languages=LANGS).to_raw_data(), "en"
    except NoTranscriptFound:
        listing = api.list(video_id)
        tr = next(iter(listing))
        return tr.fetch().to_raw_data(), tr.language_code


def write_transcript(v: dict, segs: list[dict], lang: str) -> Path:
    TDIR.mkdir(parents=True, exist_ok=True)
    path = TDIR / f"{v['seq']:03d}_{v['id']}_{slugify(v['title'])}.md"
    body = [
        "---",
        f"video_id: {v['id']}",
        f"title: {json.dumps(v['title'], ensure_ascii=False)}",
        f"url: {v['url']}",
        f"duration_s: {v['duration_s']}",
        f"language: {lang}",
        f"fetched: {datetime.now(KST).isoformat(timespec='seconds')}",
        "---",
        "",
        f"# {v['title']}",
        "",
        f"<{v['url']}>",
        "",
        "## Transcript",
        "",
    ]
    for s in segs:
        text = " ".join(s["text"].split())
        if text:
            body.append(f"[{ts(s['start'])}] {text}")
    path.write_text("\n".join(body) + "\n", encoding="utf-8")
    return path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id")
    ap.add_argument("--count", type=int, default=1)
    args = ap.parse_args()

    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    videos = data["videos"]

    if args.id:
        queue = [v for v in videos if v["id"] == args.id]
    else:
        queue = [v for v in videos if v["status"] == "pending"][: args.count]

    picked = []
    for v in queue:
        try:
            segs, lang = fetch(v["id"])
        except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable) as exc:
            v["status"] = "no_transcript"
            v["note"] = f"{type(exc).__name__}"
            v["processed_at"] = datetime.now(KST).isoformat(timespec="seconds")
            picked.append({"id": v["id"], "title": v["title"], "error": v["note"]})
            continue
        path = write_transcript(v, segs, lang)
        chars = sum(len(s["text"]) for s in segs)
        slug = slugify(v["title"])
        v["status"] = "transcribed"
        v["slug"] = slug
        v["transcript"] = str(path.relative_to(ROOT)).replace("\\", "/")
        v["prd"] = f"skills/{slug}/PRD.md"
        v["skill"] = f"skills/{slug}/SKILL.md"
        v["processed_at"] = datetime.now(KST).isoformat(timespec="seconds")
        picked.append({
            "seq": v["seq"], "id": v["id"], "title": v["title"], "url": v["url"],
            "duration_s": v["duration_s"], "language": lang, "segments": len(segs),
            "chars": chars, "transcript": v["transcript"],
            "skill_slug": slug, "prd_path": v["prd"], "skill_path": v["skill"],
        })

    MANIFEST.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    remaining = sum(1 for v in videos if v["status"] == "pending")
    print(json.dumps({"picked": picked, "remaining_pending": remaining}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
