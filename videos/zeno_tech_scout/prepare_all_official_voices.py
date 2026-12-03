#!/usr/bin/env python3
"""Prepare the complete approved Zeno Tech Scout narration with Gemini TTS.

Obscure = Achird. Zeno Sensei = Leda.
Uses the actual V18 final scene order and replacement dialogue, plus V19/V21
approved ending. Reuses already-generated clips; never renders the movie.

From repository root (PowerShell):
    uv run --with pillow python videos/zeno_tech_scout/prepare_all_official_voices.py --check
    uv run --env-file .env --with pillow python videos/zeno_tech_scout/prepare_all_official_voices.py --max-new 8

Repeat the second command until the result says "Missing: 0".
Use --max-new 1 to test a single paid API request first.
Existing voice assets are never committed to GitHub.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import time
import wave

ROOT = Path(__file__).resolve().parents[2]
SCRIPTDIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTDIR))
sys.path.insert(0, str(ROOT / "src"))

import render_v18_story as v18
import render_v19_polish as v19
import render_v21_final_polish as v21
from learnwithobscure.scenes import ai_universe_audio as tts

AUDIO_DIR = ROOT / "media" / "zeno_tech_scout" / "official_all_voices"
MAP_PATH = SCRIPTDIR / "v14_shot_map.csv"

# The original approved opening script, as recorded for V10/V16.
# Retained in V20, where the mascots appear first and the concept is
# revealed only when Zeno replies.
INTRO_LINES = [
    ("student", "Zeno Sensei! You promised we'd build an AI agent together. Are we finally doing it? What kind?"),
    ("robot", "Meet Zeno Tech Scout. It collects technology headlines and asks Gemini which AI stories deserve attention."),
    ("student", "Like finding stories for our daily Zeno's Brief Shorts?"),
    ("robot", "Exactly. First we build its brain. Superhero cape optional."),
]

# These two original outro lines are retained in V19/V20/V21 before the
# rewritten Part Two subscribe ending.
OUTRO_LEAD = [
    ("student", "Zeno Sensei, our scout found the news. Are we letting it run the channel now?"),
    ("robot", "Not so fast! In Part Two, we'll verify sources, rank stories, and choose a strong headline for our next Zeno's Brief."),
]

def full_script() -> list[dict]:
    """One ordered transcript matching the actual creator-approved V21 edit."""
    rows = list(csv.DictReader(MAP_PATH.open(encoding="utf-8-sig", newline="")))
    if len(rows) != 80 or [int(row["i"]) for row in rows] != list(range(80)):
        raise ValueError("Expected the original 80-cue Zeno Tech Scout shot map")
    if sum(int(row["n"]) for row in rows) != 15071:
        raise ValueError("Unexpected original cue frames: verify the shot map")
    entries = []

    def add(label, who, line, *, original_cue=None):
        if who not in ("student", "robot") or not line.strip():
            raise ValueError(f"Bad voice/text in {label}")
        entries.append({
            "id": label,
            "speaker": who,
            "voice": "Achird" if who == "student" else "Leda",
            "text": line.strip(),
            "original_cue": original_cue,
        })

    for j, (who, line) in enumerate(INTRO_LINES):
        add(f"intro_{j:02d}", who, line)

    for cue in v18.ORDER:
        if cue in v18.REPLACEMENTS:
            who, line = v18.REPLACEMENTS[cue]
        else:
            narration = rows[cue]["narration"]
            person, sep, line = narration.partition(":")
            if not sep:
                raise ValueError(f"Missing speaker prefix in cue {cue}")
            who = ("student" if person.strip().lower() == "obscure"
                   else "robot" if person.strip().lower() == "zeno sensei"
                   else None)
        add(f"cue_{cue:02d}", who, line, original_cue=cue)

    for j, (who, line) in enumerate(OUTRO_LEAD):
        add(f"outro_lead_{j:02d}", who, line)

    for j, (who, line) in enumerate(v19.NEW_OUTRO):
        # V21 intentionally removed Zeno saying "Deal!" to the viewers.
        if j == len(v19.NEW_OUTRO) - 1:
            who, line = v21.FINAL_SPEAKER, v21.FINAL_LINE
        add(f"outro_{j:02d}", who, line)

    return entries


def clip_path(entry: dict, model: str, destination: Path) -> Path:
    digest = hashlib.sha256(
        f"{model}|{entry['speaker']}|{entry['text']}".encode("utf-8")
    ).hexdigest()[:20]
    return destination / f"{entry['id']}_{digest}.wav"


def valid_wav(file: Path) -> bool:
    try:
        if not file.is_file() or file.stat().st_size < 1000:
            return False
        with wave.open(str(file), "rb") as wav:
            return wav.getnframes() > 0 and wav.getframerate() > 0
    except (OSError, EOFError, wave.Error):
        return False


def existing_sources(entry: dict, model: str) -> list[Path]:
    """Find clips from V18, V19, V21; match voice/model AND exact spoken text.

    Never reuse a clip for another model or different wording.
    """
    key = hashlib.sha256(
        f"{model}|{entry['speaker']}|{entry['text']}".encode()
    ).hexdigest()[:20]
    base = ROOT / "media" / "zeno_tech_scout"
    sources = []
    if entry["original_cue"] is not None:
        sources.append(base / "v18_story_work" / "narration" /
                       f"{entry['original_cue']:03d}_{key}.wav")
    # V19 and V21 have different names, but all use the same hash formula.
    for i in range(len(v19.NEW_OUTRO)):
        sources.append(base / "v19_polish_work" / "narration" /
                       f"{i:02d}_{key}.wav")
    for work in ("v21_final_work", "v21_no_underline_work"):
        sources.append(base / work / "narration" / f"zeno_final_{key}.wav")
    return sources


def adopt_cache(entries: list[dict], model: str, destination: Path) -> int:
    count = 0
    for entry in entries:
        output = clip_path(entry, model, destination)
        if valid_wav(output):
            continue
        for existing in existing_sources(entry, model):
            if valid_wav(existing):
                destination.mkdir(parents=True, exist_ok=True)
                shutil.copy2(existing, output)
                count += 1
                break
    return count


def write_manifest(entries: list[dict], model: str, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    data = []
    for entry in entries:
        file = clip_path(entry, model, destination)
        data.append({
            **entry,
            "model": model,
            "path": str(file),
            "ready": valid_wav(file),
        })
    manifest = destination / "narration_manifest.json"
    manifest.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                        encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="Show audio progress without making any API calls")
    parser.add_argument("--max-new", type=int, default=8,
                        help="Maximum new Gemini TTS calls in one pass (default 8)")
    parser.add_argument("--min-request-interval", type=float, default=22.,
                        help="Minimum seconds between new API calls (default 22)")
    parser.add_argument("--outdir", type=Path, default=AUDIO_DIR)
    args = parser.parse_args()
    if args.max_new < 1 or args.min_request_interval < 20:
        parser.error("--max-new must be >=1; --min-request-interval must be >=20")

    model = tts.MODEL
    if model != os.environ.get("LWO_GEMINI_TTS_MODEL", "gemini-3.8-flash-lite-tts"):
        raise ValueError("Unexpected Gemini TTS model configuration")
    entries = full_script()
    copied = adopt_cache(entries, model, args.outdir)
    missing = [entry for entry in entries
               if not valid_wav(clip_path(entry, model, args.outdir))]
    print(f"Model: {model}; voices: Obscure=Achird, Zeno Sensei=Leda")
    print(f"Approved dialogue: {len(entries)} lines.")
    print(f"Reused: {copied} earlier cached clips.")
    print(f"Ready: {len(entries)-len(missing)}  Missing: {len(missing)}", flush=True)
    write_manifest(entries, model, args.outdir)
    if args.check or not missing:
        print("Manifest:", args.outdir / "narration_manifest.json")
        return
    if not os.environ.get("GEMINI_API_KEY"):
        raise RuntimeError(
            "Missing GEMINI_API_KEY. Run with 'uv run --env-file .env ...' "
            "and keep your secret out of Git."
        )
    args.outdir.mkdir(parents=True, exist_ok=True)
    last_started = None
    generated = 0
    for entry in missing[:args.max_new]:
        if last_started is not None:
            delay = args.min_request_interval - (time.monotonic()-last_started)
            if delay > 0:
                time.sleep(delay)
        target = clip_path(entry, model, args.outdir)
        print(f"VOICE {entry['id']}: {entry['voice']}", flush=True)
        last_started = time.monotonic()
        try:
            tts.request_audio(entry["text"], entry["speaker"], target)
            if not valid_wav(target):
                raise RuntimeError(f"Gemini returned an invalid WAV: {target}")
        except Exception:
            if target.exists() and not valid_wav(target):
                target.unlink()
            write_manifest(entries, model, args.outdir)
            raise
        generated += 1
        print(f"Cached {entry['id']} ({generated}/{min(len(missing), args.max_new)})",
              flush=True)
    write_manifest(entries, model, args.outdir)
    remain = sum(not valid_wav(clip_path(e, model, args.outdir))
                 for e in entries)
    print(f"Generated this pass: {generated}. Missing: {remain}.",
          flush=True)
    if remain:
        print("Run the SAME command again; completed voice clips remain cached.")
    else:
        print("ALL OFFICIAL VOICE CLIPS READY.")
    print("Narration files:", args.outdir)
    print("Preparation only: final movie audio has NOT been replaced yet.")


if __name__ == "__main__":
    main()
