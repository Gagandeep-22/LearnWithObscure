#!/usr/bin/env python3
"""Render the final Zeno Tech Scout review with ALL approved Gemini voices.

Prerequisite: the 82 WAV clips prepared by prepare_all_official_voices.py.
Unlike V21, this replaces *every* provisional voice, re-times each video scene
to the actual Achird/Leda recording, and draws subtitles from the same script.
The original V21-Clean film supplies the creator-approved live code footage,
large callouts, mascot-first intro and subscribe ending. It is never modified.

PowerShell (from repo root):
  uv run --with pillow python videos/zeno_tech_scout/render_official_final.py --check
  uv run --with pillow python videos/zeno_tech_scout/render_official_final.py \
     --input media/zeno_tech_scout/Zeno_Tech_Scout_V21_Clean.mp4 \
     --output media/zeno_tech_scout/Zeno_Tech_Scout_Official_Final_Review.mp4

No Gemini API calls or new TTS charges occur in THIS script.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
from pathlib import Path
import subprocess
import wave

from PIL import Image, ImageDraw

import prepare_all_official_voices as voices
import render_v18_story as v18
import render_v19_polish as v19
import render_v20_intro as v20
import render_v21_final_polish as v21

ROOT = Path(__file__).resolve().parents[2]
FPS = 30
RATE = 48000
BYTES_PER_FRAME = RATE // FPS * 2
W, H = 1920, 1080
DEFAULT_V21 = ROOT / "media" / "zeno_tech_scout" / "Zeno_Tech_Scout_V21_Clean.mp4"
DEFAULT_OUTPUT = ROOT / "media" / "zeno_tech_scout" / "Zeno_Tech_Scout_Official_Final_Review.mp4"


def run(args, binary=False):
    proc = subprocess.run([str(a) for a in args], capture_output=True,
                          text=not binary)
    if proc.returncode:
        err = proc.stderr if not binary else proc.stderr.decode(errors="replace")
        raise RuntimeError("FFmpeg: " + err[-3000:])
    return proc.stdout


def frames_in(file):
    raw = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
               "-count_frames", "-show_entries",
               "stream=nb_read_frames,nb_frames,width,height,r_frame_rate",
               "-of", "json", file])
    streams = json.loads(raw)["streams"]
    if not streams:
        raise RuntimeError(f"No video stream in {file}")
    stream = streams[0]
    if (stream["width"],stream["height"])!=(W,H) or stream["r_frame_rate"]!="30/1":
        raise ValueError(f"Expected 1920x1080 @30fps: {file}")
    return int(stream.get("nb_read_frames") or stream.get("nb_frames") or 0)


def pcm(file):
    return run(["ffmpeg","-hide_banner","-loglevel","error",
                "-i",file,"-vn","-ac","1","-ar",str(RATE),
                "-f","s16le","-acodec","pcm_s16le","-"],binary=True)


def clip_frames(file, pause=8):
    """Duration rounded up to an *exact* number of 30fps frames."""
    wav = pcm(file)
    return (math.ceil(len(wav)/BYTES_PER_FRAME)+pause, wav)


def old_body_lengths(shotmap):
    """Recover actual V21 body cue boundaries, including V18 retimed lines."""
    base = ROOT / "media" / "zeno_tech_scout" / "v18_story_work"
    cached = v18.clip_paths(base / "narration")
    sizes = {}
    for cue in v18.ORDER:
        row = shotmap[cue]
        if cue not in v18.REPLACEMENTS:
            sizes[cue] = int(row["n"])
            continue
        audio = cached[cue]
        if audio.is_file():
            sizes[cue] = v18.length_in_frames(cue,int(row["n"]),cached)
            continue
        # A previously rendered V18 segment has the same frame budget and
        # can recover the boundary if the intermediate narration was moved.
        scene = base / "scenes" / f"{cue:03d}.mp4"
        if scene.is_file():
            sizes[cue] = frames_in(scene)
            continue
        raise FileNotFoundError(
            f"Cannot determine original V21 timing for revised cue {cue}. "
            f"Keep {audio} OR the original V18 {scene}; "
            "do not guess and desynchronize the film."
        )
    return sizes


def old_final_lengths():
    """V19 uses the first three official outro clips, V21 the corrected last."""
    base = ROOT / "media" / "zeno_tech_scout"
    previous = v19.clip_paths(base / "v19_polish_work" / "narration")
    sizes = []
    for idx, file in enumerate(previous[:3]):
        if file.is_file():
            sizes.append(clip_frames(file,10)[0])
            continue
        segment = base / "v19_polish_work" / f"v19_subscribe_{idx}.mp4"
        if segment.is_file():
            sizes.append(frames_in(segment))
            continue
        raise FileNotFoundError(
            f"Missing V19 outro timing for clip {idx}: need {file} or {segment}"
        )
    final = v21.find_cached_final_voice(
        base / "v21_no_underline_work" / "narration"
    )
    if final.is_file():
        sizes.append(clip_frames(final,18)[0])
        return sizes
    # The rendered V21 final line is an equivalent exact-frame source.
    segment = base / "v21_no_underline_work" / "v21_final_zeno_line.mp4"
    if segment.is_file():
        sizes.append(frames_in(segment))
        return sizes
    raise FileNotFoundError(
        "Missing last V21 voice timing. Keep its cached Leda WAV or rendered "
        "v21_final_zeno_line.mp4."
    )


def original_segments():
    """Reconstruct V21 frame ranges without brittle timestamp guesses."""
    rows=list(csv.DictReader(voices.MAP_PATH.open(encoding="utf-8-sig",newline="")))
    assert len(rows)==80 and sum(int(r["n"]) for r in rows)==15071
    body=old_body_lengths(rows)
    slices={}
    intro_starts=[0]+list(v20.BEATS)
    for i in range(4):
        slices[f"intro_{i:02d}"]=(intro_starts[i],
                                 intro_starts[i+1]-intro_starts[i])
    offset=v18.INTRO
    for cue in v18.ORDER:
        slices[f"cue_{cue:02d}"]=(offset,body[cue])
        offset+=body[cue]
    # V19 preserved V16's first 426 frames of its original outro. The second
    # spoken outro line begins 8:49.290 vs the original outro start 8:43.433.
    lead0=round((529.290-523.4333333333333)*FPS)  # 176 frames
    cutoff=round((537.621-523.4333333333333)*FPS) # 426 frames
    if not (0<lead0<cutoff):
        raise AssertionError("Bad V19 preserved outro boundaries")
    slices["outro_lead_00"]=(offset,lead0)
    slices["outro_lead_01"]=(offset+lead0,cutoff-lead0)
    offset+=cutoff
    for i,n in enumerate(old_final_lengths()):
        slices[f"outro_{i:02d}"]=(offset,n)
        offset+=n
    return slices,offset


def wrap(draw, text, width, height):
    """Give each official spoken line a readable synchronized caption."""
    for size in range(34,18,-1):
        f=v19.font(size,True)
        lines=[]
        current=""
        for word in text.split():
            trial=(current+" "+word).strip()
            if current and draw.textbbox((0,0),trial,font=f)[2]>width:
                lines.append(current)
                current=word
            else:
                current=trial
        if current:
            lines.append(current)
        if len(lines)<=4 and len(lines)*(size+5)<=height:
            return lines,f,size
    raise ValueError("Caption cannot fit: "+text)


def make_caption(entry,path):
    canvas=Image.new("RGBA",(W,H),(0,0,0,0))
    draw=ImageDraw.Draw(canvas)
    # Covers ONLY the prior subtitles, never the mascots or code screen.
    draw.rounded_rectangle((177,919,1746,1071),20,
                           fill="#FFFFFF",outline="#C7B0DF",width=3)
    student=entry["speaker"]=="student"
    accent="#7B3FA1" if student else "#FF75AC"
    light="#EEE2F6" if student else "#FFE4F1"
    draw.rounded_rectangle((190,934,431,1057),17,
                           fill=light,outline=accent,width=3)
    draw.text((310,995),"OBSCURE" if student else "ZENO SENSEI",
              font=v19.font(26,True),fill="#352044",anchor="mm")
    lines, f, size = wrap(draw,entry["text"],1270,128)
    y=934+(128-len(lines)*(size+5))//2
    for line in lines:
        draw.text((454,y),line,font=f,fill="#352044")
        y+=size+5
    path.parent.mkdir(parents=True,exist_ok=True)
    canvas.save(path,optimize=True)


def corrected_http_panel(source, workdir):
    """Patch the upper HTTP close-up with the parameterized definition.

    The old popup was baked into V21 using an early screenshot showing
    fetch_news(). Source footage at 575s is the later multi-feed refactor.
    Replace only the upper code image; retain the lower call and narration.
    """
    target = workdir / "http_fetch_news_arguments_v22.png"
    if target.is_file() and target.stat().st_size > 3000:
        return target
    if not source.is_file():
        raise FileNotFoundError(
            f"Original screen recording is required for accurate HTTP patch: {source}"
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    original = workdir / "http_source_frame_575_v22.png"
    v19.get_capture(source, 575.0, original)
    screenshot = Image.open(original).convert("RGB")
    # The source contains def fetch_news(feed_url, source_name) and the
    # corresponding httpx request; maintain its original proportions.
    snippet = screenshot.crop((355, 85, 1100, 230))
    patch = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(patch)
    # Match the existing V17 HTTP popup's upper source-image slot exactly.
    x, y, width, height = 656, 303, 1034, 185
    draw.rectangle((x, y, x + width - 1, y + height - 1), fill="#11121B")
    scale = min(width / snippet.width, height / snippet.height)
    rw, rh = round(snippet.width * scale), round(snippet.height * scale)
    snippet = snippet.resize((rw, rh), Image.Resampling.LANCZOS)
    patch.paste(snippet, (x + (width - rw)//2, y + (height - rh)//2))
    patch.save(target, optimize=True)
    return target


def scene_from_source(video, entry, start, old, target, output, caption, preset, crf, http_patch=None):
    """Keep approved code footage, shorten/hold only inside a single cue."""
    if output.is_file() and output.stat().st_size>3000:
        return
    vf=(f"fps=30,trim=end_frame={old},setpts=N/(30*TB),"
        f"tpad=stop_mode=clone:stop_duration={target/30+1:.5f},"
        f"trim=end_frame={target},setpts=N/(30*TB)")
    args=["ffmpeg","-hide_banner","-loglevel","error","-y",
          "-ss",f"{start/FPS:.6f}","-i",video,
          "-loop","1","-framerate","30","-i",caption]
    if http_patch is not None:
        args += ["-loop","1","-framerate","30","-i",http_patch]
        overlay=(f"[0:v]{vf}[raw];[raw][2:v]overlay=0:0:format=auto[fixed];"
                 "[fixed][1:v]overlay=0:0:format=auto,format=yuv420p[v]")
    else:
        overlay=(f"[0:v]{vf}[raw];[raw][1:v]overlay=0:0:format=auto,"
                 "format=yuv420p[v]")
    args += ["-filter_complex",overlay,
          "-map","[v]","-an","-frames:v",str(target),"-r","30",
          "-c:v","libx264","-preset",preset,"-crf",str(crf),
          "-pix_fmt","yuv420p","-threads","2",output]
    run(args)


def still_scene(image, n, output, preset, crf):
    if output.is_file() and output.stat().st_size>3000:
        return
    run(["ffmpeg","-hide_banner","-loglevel","error","-y",
         "-loop","1","-framerate","30","-i",image,
         "-frames:v",str(n),"-r","30","-an",
         "-c:v","libx264","-preset",preset,"-crf",str(crf),
         "-pix_fmt","yuv420p","-threads","2",output])


def build_audio(entries, files, sizes, decoded, target):
    with wave.open(str(target),"wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        for entry in entries:
            data=decoded[entry["id"]]
            capacity=sizes[entry["id"]]*BYTES_PER_FRAME
            if len(data)>capacity:
                raise ValueError("Audio longer than frame budget: "+entry["id"])
            out.writeframesraw(data.ljust(capacity,b"\0"))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input",type=Path,default=DEFAULT_V21)
    ap.add_argument("--output",type=Path,default=DEFAULT_OUTPUT)
    ap.add_argument("--workdir",type=Path,default=None,
                    help="Render cache; defaults to a separate cache for HQ")
    ap.add_argument("--source",type=Path,default=None,
                    help="Original 60fps capture; required for corrected HTTP close-up")
    ap.add_argument("--high-quality",action="store_true",
                    help="Encode each source scene with CRF 17 / slow in a fresh cache")
    ap.add_argument("--check",action="store_true",
                    help="Verify 82 clips and source edit timing without rendering")
    ap.add_argument("--max-scenes",type=int,default=0,
                    help="Render first N scenes only for testing; 0=all")
    args=ap.parse_args()
    if args.input.resolve()==args.output.resolve():
        ap.error("--input and --output must differ")
    entries=voices.full_script()
    if len(entries)!=82:
        raise RuntimeError(f"Expected 82 approved lines, found {len(entries)}")
    model=voices.tts.MODEL
    clipfiles={entry["id"]:voices.clip_path(entry,model,voices.AUDIO_DIR)
               for entry in entries}
    missing=[item["id"] for item in entries
             if not voices.valid_wav(clipfiles[item["id"]])]
    print(f"Approved dialogue: {len(entries)} clips; missing: {len(missing)}")
    if missing:
        print("First missing: "+", ".join(missing[:12]))
        raise RuntimeError(
            "Generate official voices before rendering: "
            "uv run --env-file .env --with pillow python "
            "videos/zeno_tech_scout/prepare_all_official_voices.py --max-new 8"
        )
    if not args.input.is_file():
        raise FileNotFoundError(f"Approved V21 input missing: {args.input}")
    cuts,old_total=original_segments()
    actual_total=frames_in(args.input)
    print(f"Source V21 frames: expected {old_total}, found {actual_total}")
    if abs(actual_total-old_total)>2:
        raise ValueError(
            "V21 input does not match the saved approved edit's cue lengths. "
            "Do not approximate audio boundaries; check the cached V18/V19 "
            "voices and provide the original V21_Clean.mp4."
        )
    if args.check:
        print("PASS: all official voice clips and V21 cue boundaries found.")
        return

    if not args.source or not args.source.is_file():
        raise FileNotFoundError("Pass --source with original recording to fix the HTTP close-up")
    wd=(args.workdir or ROOT/"media"/"zeno_tech_scout"/
        ("official_final_hq_work" if args.high_quality else "official_final_work"))
    preset="slow" if args.high_quality else "veryfast"
    crf=17 if args.high_quality else 21
    print(f"Encoding scene segments: preset={preset}, CRF={crf}, cache={wd}",flush=True)
    for name in ("cards","stages","scenes"):
        (wd/name).mkdir(parents=True,exist_ok=True)
    # Every approved line gets a separate actual voice clip and exact-frame
    # video shot; old captions are replaced, avoiding audio/caption drift.
    decoded={}
    sizes={}
    for entry in entries:
        key=entry["id"]
        wav_data=pcm(clipfiles[key])
        pause=15 if key=="outro_03" else 9 if key.startswith("outro") else 8
        sizes[key]=math.ceil(len(wav_data)/BYTES_PER_FRAME)+pause
        decoded[key]=wav_data

    http_patch=corrected_http_panel(args.source,wd/"cards")
    outputs=[]
    subset=entries[:args.max_scenes] if args.max_scenes>0 else entries
    for count,entry in enumerate(subset,1):
        key=entry["id"]
        length=sizes[key]
        version="_http_v22" if key in ("cue_14","cue_15") else ""
        output=wd/"scenes"/f"{count:03d}_{key}_{length}_{preset}_{crf}{version}.mp4"
        if key.startswith("intro_"):
            # Explicit four-stage intro: no project explanation before Zeno's
            # spoken reply; all sprites come from canonical repo PNGs.
            idx=int(key.split("_")[1])
            poster=wd/"stages"/f"intro_{idx}.png"
            if not poster.is_file():
                v20.make_stage(idx,v20.OBSCURE,v20.ZENO,poster)
            still_scene(poster,length,output,preset,crf)
        elif key.startswith("outro_") and not key.startswith("outro_lead"):
            # The viewer-approved sign-holding Obscure subscribe page, with
            # actual spoken words replacing the temporary V19/V21 captions.
            poster=wd/"stages"/f"{key}.png"
            if not poster.is_file():
                v19.subscribe_page(entry["speaker"],entry["text"],poster,
                                   v19.SUBSCRIBE_ART,v19.ZENO_ART)
            still_scene(poster,length,output,preset,crf)
        else:
            caption=wd/"cards"/f"{key}.png"
            if not caption.is_file():
                make_caption(entry,caption)
            start,old_length=cuts[key]
            scene_from_source(args.input,entry,start,old_length,length,
                              output,caption,preset,crf,
                              http_patch=http_patch if key in ("cue_14","cue_15") else None)
        outputs.append(output)
        if count%10==0 or count==len(subset):
            print(f"RENDERED {count}/{len(subset)}",flush=True)

    if args.max_scenes:
        print(f"Preview scenes in {wd/'scenes'}; no final movie assembled.")
        return
    outaudio=wd/"official_voice_track_48k.wav"
    build_audio(entries,clipfiles,sizes,decoded,outaudio)
    sequence=wd/"official_concatenation.txt"
    sequence.write_text("".join("file '"+str(p.resolve()).replace("'","'\\''")+"'\n"
                                for p in outputs),encoding="utf-8")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    run(["ffmpeg","-hide_banner","-loglevel","error","-y",
         "-f","concat","-safe","0","-i",sequence,
         "-i",outaudio,"-map","0:v:0","-map","1:a:0",
         "-c:v","copy","-bsf:v","setts=pts=N*512:dts=N*512:duration=512",
         "-c:a","aac","-b:a","192k","-movflags","+faststart",
         args.output])
    outframes=sum(sizes.values())
    print("EXPORT:",args.output)
    print(f"OFFICIAL VOICES: Obscure=Achird, Zeno Sensei=Leda ({len(entries)} clips)")
    print(f"EXPECTED RUNTIME: {outframes/FPS:.2f}s / {outframes} frames")
    print("Final visual+audio review required before publishing to YouTube.")


if __name__=="__main__":
    main()
