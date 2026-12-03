#!/usr/bin/env python3
"""V21 final editorial polish on an ALREADY rendered Zeno Tech Scout V20.

Keep the approved V20 video intact except for:
 - A source-grounded close-up of feed_url, source_name and real source arguments
   during cues 22-24 of the refactor explanation.
 - Replace only Zeno Sensei's final line, so she does not accept an audience deal.

The closing clip is genuinely spoken by Leda Gemini TTS and its caption is
updated in the existing original-art subscribe end card. No phantom dialogue.

Prepare the single new Leda line:
  uv run --env-file .env --with pillow python videos/zeno_tech_scout/render_v21_final_polish.py --prepare-audio

Review the callout source cropping without API calls:
  uv run --with pillow python videos/zeno_tech_scout/render_v21_final_polish.py \
    --source "$HOME\\Videos\\2026-11-29 18-33-47.mp4" --preview-only

Render the full updated V21 review:
  uv run --with pillow python videos/zeno_tech_scout/render_v21_final_polish.py \
    --input media/zeno_tech_scout/Zeno_Tech_Scout_V20_Review.mp4 \
    --source "$HOME\\Videos\\2026-11-29 18-33-47.mp4" \
    --output media/zeno_tech_scout/Zeno_Tech_Scout_V21_Review.mp4
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import wave

from PIL import Image, ImageDraw

import render_v19_polish as v19

ROOT = Path(__file__).resolve().parents[2]
FPS = 30
HZ = 48000
SAMPLES_PER_FRAME = HZ // FPS  # 1600 samples at 48kHz
BYTES_PER_FRAME = SAMPLES_PER_FRAME * 2
FINAL_SPEAKER = 'robot'
FINAL_LINE = 'See you in Part Two. Keep learning with Obscure!'
SOURCE_FRAME_TIME = 575.0
SCENE_IDS = (22, 23, 24)


def ff(argv: list[str | Path], *, binary=False):
    result = subprocess.run([str(a) for a in argv], capture_output=True,
                            text=not binary)
    if result.returncode:
        err = result.stderr if not binary else result.stderr.decode(errors='replace')
        raise RuntimeError('FFmpeg failed: ' + err[-4000:])
    return result.stdout


def actual_pcm(path: Path) -> bytes:
    return ff(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', path,
               '-ar', str(HZ), '-ac', '1', '-f', 's16le', '-c:a',
               'pcm_s16le', '-'], binary=True)


def final_clip_path(narration_dir: Path) -> Path:
    model = os.getenv('LWO_GEMINI_TTS_MODEL', 'gemini-3.8-flash-lite-tts')
    key = hashlib.sha256((model + '|' + FINAL_SPEAKER + '|' + FINAL_LINE)
                         .encode('utf-8')).hexdigest()[:20]
    return narration_dir / f'zeno_final_{key}.wav'


def find_cached_final_voice(current_dir: Path) -> Path:
    """Reuse the exact same Leda clip from the V21 cache before the visual fix.

    The no-underline revision moved --workdir to invalidate old PNG frames,
    but the original official voice is still valid and must not be re-billed.
    """
    wanted = final_clip_path(current_dir)
    previous = final_clip_path(
        ROOT / 'media' / 'zeno_tech_scout' / 'v21_final_work' / 'narration'
    )
    for candidate in (wanted, previous):
        if candidate.is_file() and candidate.stat().st_size > 1024:
            return candidate
    return wanted


def prepare(narration_dir: Path):
    path = find_cached_final_voice(narration_dir)
    if path.is_file() and path.stat().st_size > 1024:
        print('OFFICIAL OUTRO VOICE: cached', path)
        return
    if not os.getenv('GEMINI_API_KEY'):
        raise RuntimeError('Private GEMINI_API_KEY required in root .env; use uv run --env-file .env')
    narration_dir.mkdir(parents=True, exist_ok=True)
    tts = v19.v18.audio_module()
    print('Generating replacement Zeno Sensei line with Leda voice using', tts.MODEL, flush=True)
    tts.request_audio(FINAL_LINE, FINAL_SPEAKER, path)
    print('OFFICIAL OUTRO VOICE:', path, flush=True)


def make_arguments_panel(source: Path, work: Path) -> Path:
    """Magnify ORIGINAL source screenshot; no invented code snippets."""
    path = work / 'popup_feed_arguments_v21_no_underline.png'
    if path.is_file() and path.stat().st_size > 3000:
        return path
    work.mkdir(parents=True, exist_ok=True)
    src = v19.get_capture(source, SOURCE_FRAME_TIME,
                          work / 'original_sources_575.png')
    # These two crops are from the same original 1920x1080 VS Code frame.
    # First: function declaration; second: publisher list + invocation.
    signature = src.crop((375, 85, 1010, 116))
    invocation = src.crop((392, 311, 895, 531))
    pic = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pic)
    purple, dark = '#7B3FA1', '#352044'
    x, y, w, h = 555, 139, 1180, 692
    draw.rounded_rectangle((x+11, y+12, x+w+11, y+h+12),
                           24, fill=(40, 25, 61, 90))
    draw.rounded_rectangle((x, y, x+w, y+h), 24,
                           fill='#FFFFFF', outline=purple, width=5)
    draw.rounded_rectangle((x+18, y+16, x+w-18, y+80),
                           14, fill='#E6D9F2')
    draw.text((x+34, y+28), 'CLOSE-UP  ·  ONE FUNCTION, TWO NEWS SOURCES',
              font=v19.font(28, True), fill=dark)
    draw.text((x+36, y+97), '1   Accept feed URL and publisher name',
              font=v19.font(24, True), fill=purple)
    draw.rounded_rectangle((x+24, y+137, x+w-24, y+213),
                           12, fill='#111219')
    ratio = min((w-105)/signature.width, 61/signature.height)
    sig = signature.resize((round(signature.width * ratio),
                            round(signature.height * ratio)),
                           Image.Resampling.LANCZOS)
    pic.alpha_composite(sig.convert('RGBA'), (x+47, y+147))
    draw = ImageDraw.Draw(pic)
    draw.text((x+36, y+234), '2   Pass actual arguments for TechCrunch and The Verge',
              font=v19.font(24, True), fill=purple)
    top = y+280
    bottom = y+h-22
    draw.rounded_rectangle((x+24, top, x+w-24, bottom),
                           12, fill='#111219')
    ratio = min((w-105)/invocation.width,
                (bottom-top-20)/invocation.height)
    zoom = invocation.resize((round(invocation.width*ratio),
                              round(invocation.height*ratio)),
                             Image.Resampling.LANCZOS)
    zx = x+(w-zoom.width)//2
    zy = top+(bottom-top-zoom.height)//2
    pic.alpha_composite(zoom.convert('RGBA'), (zx,zy))
    pic.save(path, optimize=True)
    return path


def cue_boundaries() -> tuple[int, int]:
    """V18/V19 moved 14-15, but NO revised voice lines occur before cue 24.

    So the 22..24 boundary is exact without depending on old audio caches.
    """
    shotmap = ROOT/'videos'/'zeno_tech_scout'/'v14_shot_map.csv'
    rows = list(csv.DictReader(shotmap.open(encoding='utf-8-sig',newline='')))
    if len(rows)!=80 or [int(r['i']) for r in rows] != list(range(80)):
        raise ValueError('Expected the original 80-cue locked shot map')
    offset = v19.v18.INTRO
    first, last = None, None
    for idx in v19.v18.ORDER:
        if idx == SCENE_IDS[0]:
            first = offset
        offset += int(rows[idx]['n'])
        if idx == SCENE_IDS[-1]:
            last = offset-1
            break
    if first is None or last is None:
        raise AssertionError('Could not find argument explanation segment')
    return first, last


def video_info(video: Path) -> tuple[int, dict]:
    data = json.loads(ff(['ffprobe','-v','error','-count_frames',
                          '-show_entries','stream=codec_type,width,height,r_frame_rate,nb_read_frames,nb_frames',
                          '-of','json',video]))
    stream = next((s for s in data['streams'] if s['codec_type']=='video'), None)
    if not stream or stream.get('r_frame_rate') != '30/1':
        raise ValueError('Expected a 30fps V20 MP4')
    if (stream.get('width'),stream.get('height')) != (1920,1080):
        raise ValueError('Expected full-HD V20')
    n = int(stream.get('nb_read_frames') or stream.get('nb_frames') or 0)
    if n<9000:raise ValueError('Input is not a complete V20 export')
    return n,stream


def old_final_audio_path(old_work: Path) -> Path:
    paths=v19.clip_paths(old_work/'narration')
    old=paths[-1]
    if old.is_file():return old
    choices=list((old_work/'narration').glob('03_*.wav'))
    if len(choices)==1:return choices[0]
    raise FileNotFoundError('V19 final Zeno voice WAV is missing or ambiguous. '
                            'Keep your V19 work directory from the prior render.')


def create_replacement_audio(input_video: Path, prefix_frames: int,
                             new_pcm: bytes, final_frames: int, target: Path):
    original = ff(['ffmpeg','-hide_banner','-loglevel','error','-i',input_video,
                   '-vn','-ar',str(HZ),'-ac','1', '-c:a','pcm_s16le',
                   '-f','s16le','-'],binary=True)
    count = prefix_frames*BYTES_PER_FRAME
    if len(original)<count:
        raise ValueError('V20 audio ends before the original final Zeno line')
    with wave.open(str(target),'wb') as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(HZ)
        out.writeframesraw(original[:count])
        out.writeframesraw(new_pcm.ljust(final_frames*BYTES_PER_FRAME,b'\0'))


def render_video(input_video: Path, source: Path, output: Path,
                 work: Path, old_final: Path, new_final: Path):
    if not input_video.is_file():raise FileNotFoundError(input_video)
    if not source.is_file():raise FileNotFoundError(source)
    if input_video.resolve()==output.resolve():raise ValueError('Output cannot overwrite V20')
    total,_=video_info(input_video)
    # V19 pads the final Leda line with exactly 18 frames (0.6 seconds).
    old_pcm=actual_pcm(old_final)
    old_frames=math.ceil(len(old_pcm)/BYTES_PER_FRAME)+18
    if old_frames>400 or old_frames<45:
        raise ValueError('Unexpected V19 final Zeno line length; cannot cut safely')
    prefix_frames=total-old_frames
    cue_first,cue_last=cue_boundaries()
    if cue_last>=prefix_frames:raise ValueError('Argument explanation after outro!')
    panel=make_arguments_panel(source,work)
    new_pcm=actual_pcm(new_final)
    final_frames=math.ceil(len(new_pcm)/BYTES_PER_FRAME)+18
    if final_frames<30 or final_frames>360:
        raise ValueError('Unexpected revised voice length')
    # This is the original already-approved ending card, now with Leda's real
    # new sentence shown in the caption and in the actual audio.
    art=work/'v21_final_zeno_card.png'
    if not art.is_file():
        v19.subscribe_page('robot',FINAL_LINE,art,v19.SUBSCRIBE_ART,v19.ZENO_ART)
    prefix=work/'v21_prefix_with_arguments.mp4'
    print(f'Adding argument close-up from {cue_first/FPS:.2f}s to {(cue_last+1)/FPS:.2f}s',flush=True)
    print(f'Replacing last Zeno line: {old_frames} original frames -> {final_frames} frames',flush=True)
    ff(['ffmpeg','-hide_banner','-loglevel','error','-y',
        '-i',input_video,'-loop','1','-framerate','30','-i',panel,
        '-filter_complex',
        f'[0:v]fps=30,trim=end_frame={prefix_frames},setpts=N/(30*TB)[base];'
        f"[base][1:v]overlay=0:0:enable='between(n,{cue_first},{cue_last})':"
        'format=auto,format=yuv420p[v]',
        '-map','[v]','-an','-frames:v',str(prefix_frames),
        '-r','30','-c:v','libx264','-preset','veryfast','-crf','21',
        '-threads','2','-pix_fmt','yuv420p',prefix])
    final=work/'v21_final_zeno_line.mp4'
    ff(['ffmpeg','-hide_banner','-loglevel','error','-y',
        '-loop','1','-framerate','30','-i',art,
        '-frames:v',str(final_frames),'-r','30','-an',
        '-c:v','libx264','-preset','veryfast','-crf','21',
        '-threads','2','-pix_fmt','yuv420p',final])
    audio=work/'v21_revised_audio.wav'
    create_replacement_audio(input_video,prefix_frames,new_pcm,final_frames,audio)
    manifest=work/'v21_parts.txt'
    manifest.write_text(''.join("file '"+str(p.resolve()).replace("'","'\\''")+"'\n"
                                for p in (prefix,final)), encoding='utf-8')
    output.parent.mkdir(parents=True,exist_ok=True)
    ff(['ffmpeg','-hide_banner','-loglevel','error','-y',
        '-f','concat','-safe','0','-i',manifest,'-i',audio,
        '-map','0:v:0','-map','1:a:0','-c:v','copy',
        '-bsf:v','setts=pts=N*512:dts=N*512:duration=512',
        '-c:a','aac','-b:a','192k','-movflags','+faststart',output])
    print('EXPORT',output)
    print('Final Zeno line:',FINAL_LINE)
    print('Expected video duration:',(prefix_frames+final_frames)/FPS,'seconds')
    print('Review callout and final spoken line before YouTube publication.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,help='Completed V20_Review.mp4')
    p.add_argument('--source',type=Path,help='Original screen recording')
    p.add_argument('--output',type=Path,help='New V21_Review.mp4')
    p.add_argument('--workdir',type=Path,
                   default=ROOT/'media'/'zeno_tech_scout'/'v21_no_underline_work')
    p.add_argument('--v19-workdir',type=Path,
                   default=ROOT/'media'/'zeno_tech_scout'/'v19_polish_work')
    p.add_argument('--prepare-audio',action='store_true')
    p.add_argument('--preview-only',action='store_true')
    a=p.parse_args()
    a.workdir.mkdir(parents=True,exist_ok=True)
    if a.prepare_audio:
        prepare(a.workdir/'narration')
        return
    if a.preview_only:
        if not a.source or not a.source.is_file():p.error('Pass --source for actual code callout preview')
        print('CALL-OUT PREVIEW:',make_arguments_panel(a.source,a.workdir))
        outro=a.workdir/'v21_final_zeno_card.png'
        v19.subscribe_page('robot',FINAL_LINE,outro,v19.SUBSCRIBE_ART,v19.ZENO_ART)
        print('OUTRO PREVIEW:',outro)
        return
    for name,val in (('--input',a.input),('--source',a.source),('--output',a.output)):
        if not val:p.error(f'{name} is required to export V21')
    last=find_cached_final_voice(a.workdir/'narration')
    if not last.is_file() or last.stat().st_size<1000:
        raise FileNotFoundError('New official Zeno line is missing. Run --prepare-audio first.')
    render_video(a.input,a.source,a.output,a.workdir,
                 old_final_audio_path(a.v19_workdir),last)


if __name__=='__main__':
    main()