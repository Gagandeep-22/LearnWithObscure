"""Prepare only missing Java Internals narration clips (Achird / Leda).

Run from repo root:
  uv run --env-file .env python scripts/prepare_java_internals_audio.py
  uv run --env-file .env python scripts/prepare_java_internals_audio.py --check

Avoid generating during video render; the audio cache is ignored by Git.
"""
import argparse
import os
import time

from dotenv import load_dotenv
load_dotenv()

from learnwithobscure.scenes.java_internals_preview import (
    CUES, VOICES, AUDIO, clip_path, audio_duration
)
from learnwithobscure.scenes.ai_universe_audio import (
    ready, request_audio, MODEL
)


def prepare(max_new=8, interval=22, check=False):
    missing = [(cue,clip_path(cue)) for cue in CUES
               if not ready(clip_path(cue))]
    print(f"Model: {MODEL}; voices: {VOICES}")
    print(f"Dialogue beats: {len(CUES)}; missing clips: {len(missing)}")
    if check or not missing:
        return 0 if not missing else 1
    if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
        raise RuntimeError("GEMINI_API_KEY is missing from .env.")
    if not os.getenv("GEMINI_API_KEY"):
        os.environ["GEMINI_API_KEY"] = os.environ["GOOGLE_API_KEY"]

    AUDIO.mkdir(parents=True, exist_ok=True)
    last_request = None
    generated = 0
    for (cue_id,who,speech,_),path in missing[:max_new]:
        if last_request is not None:
            time.sleep(max(0, interval-(time.monotonic()-last_request)))
        print("Generating:",cue_id,VOICE_NAME(who),flush=True)
        last_request = time.monotonic()
        try:
            request_audio(speech,who,path,cue_id)
            audio_duration(path)
        except Exception:
            if path.exists() and not ready(path):
                path.unlink()
            raise
        generated += 1
        print(f"Cached {cue_id} ({audio_duration(path):.2f}s)",flush=True)
    print(f"New clips: {generated}; remaining: {len(missing)-generated}.")
    return 0 if generated == len(missing) else 2


def VOICE_NAME(who):
    return VOICES[who]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-new",type=int,default=8)
    parser.add_argument("--min-request-interval",type=float,default=22)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    if args.max_new<1 or args.min_request_interval<20:
        parser.error("Use max-new >=1 and min-request-interval >=20 seconds")
    try:
        raise SystemExit(prepare(args.max_new,args.min_request_interval,args.check))
    except Exception as exc:
        print(f"Audio preparation stopped ({type(exc).__name__}): {exc}")
        print("Already generated clips remain cached; rerun to continue.")
        raise SystemExit(1)
