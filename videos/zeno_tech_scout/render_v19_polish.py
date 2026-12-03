#!/usr/bin/env python3
"""V19 finishing polish for Zeno Tech Scout.

Input: an already-rendered V18 MP4 (with or without the old subscribe overlay).
Changes: repair both real-footage close-up crops; end the old outro before the
coffee-grinder joke; use new Obscure/Zeno speech and ORIGINAL subscribe artwork.

Generate narration (cached in media/zeno_tech_scout/v19_polish_work/narration):
 uv run --env-file .env --with pillow python videos/zeno_tech_scout/render_v19_polish.py --prepare-audio --max-new 4

Create a corrected photo-only preview (no voice/API calls):
 uv run --with pillow python videos/zeno_tech_scout/render_v19_polish.py --source ORIGINAL.mp4 --preview-only

Export after narration is complete:
 uv run --with pillow python videos/zeno_tech_scout/render_v19_polish.py \
     --input media/zeno_tech_scout/Zeno_Tech_Scout_V18_Subscribe_Review.mp4 \
     --source ORIGINAL.mp4 \
     --output media/zeno_tech_scout/Zeno_Tech_Scout_V19_Review.mp4

Preserves all V18 audio prior to the original coffee-grinder joke; no invented
code or news results; no synthetic image of Obscure or Zeno.
"""
from __future__ import annotations

import argparse
import hashlib
import math
import os
from pathlib import Path
import subprocess
import sys
import wave

from PIL import Image, ImageDraw, ImageFont

import render_v18_story as v18

ROOT = Path(__file__).resolve().parents[2]
FPS = 30
HZ = 48000
SAMPLES_PER_FRAME = HZ // FPS
WHITE, BG, DARK, PURPLE, PINK = '#FFFFFF', '#E6D9F2', '#352044', '#7B3FA1', '#FF75AC'
SUBSCRIBE_ART = ROOT / 'assets' / 'characters' / 'Chibi Creator’s Subscribe Moment.png'
ZENO_ART = ROOT / 'assets' / 'characters' / 'robot_mentor.png'

# This supersedes original outro audio from the beginning of the obsolete
# coffee-grinder joke. Original first two outro lines are retained.
NEW_OUTRO = [
    ('student', "So we're only halfway there? Subscribe and join us for Part Two, where we finish building our AI news scout!"),
    ('robot', "Exactly. Next time we'll verify sources, rank the strongest stories, and choose a headline for Zeno's Brief."),
    ('student', "I'll bring the code. You bring a like and a subscribe. Deal?"),
    ('robot', "Deal! See you in Part Two. Keep learning with Obscure!"),
]


def ff(args: list):
    proc = subprocess.run([str(v) for v in args], capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError('FFmpeg failed:\n' + proc.stderr[-4000:])
    return proc.stdout


def font(size: int, bold: bool = False):
    cands = ([Path('C:/Windows/Fonts')/p for p in ('segoeuib.ttf', 'arialbd.ttf')]
             if bold else [Path('C:/Windows/Fonts')/p for p in ('segoeui.ttf', 'arial.ttf')])
    cands.extend([Path('/usr/share/fonts/truetype/dejavu')/
                  ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')])
    for file in cands:
        if file.exists():
            return ImageFont.truetype(str(file), size)
    raise RuntimeError('A scalable TrueType font is required (Segoe UI, Arial, or DejaVu).')


def draw_wrapped(draw, txt, xy, max_width, max_height, start_size=32, bold=False, color=DARK):
    for size in range(start_size, 17, -1):
        f = font(size, bold)
        lines, line = [], ''
        for word in txt.split():
            candidate = (line + ' ' + word).strip()
            if line and draw.textbbox((0, 0), candidate, font=f)[2] > max_width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        if len(lines) * (size + 6) < max_height:
            break
    if len(lines) * (size + 6) > max_height:
        raise ValueError('Text does not fit: ' + txt)
    for i, line in enumerate(lines):
        draw.text((xy[0], xy[1] + i * (size + 6)), line, font=f, fill=color)


def contain_original(canvas: Image.Image, file: Path, box):
    if not file.is_file():
        raise FileNotFoundError(f'Original established character illustration missing: {file}')
    art = Image.open(file).convert('RGBA')
    art.thumbnail((box[2] - box[0], box[3] - box[1]), Image.Resampling.LANCZOS)
    xx = box[0] + (box[2] - box[0] - art.width) // 2
    yy = box[1] + (box[3] - box[1] - art.height) // 2
    canvas.alpha_composite(art, (xx, yy))


def get_capture(source: Path, second: float, target: Path) -> Image.Image:
    if not target.is_file() or target.stat().st_size < 500:
        target.parent.mkdir(parents=True, exist_ok=True)
        ff(['ffmpeg','-hide_banner','-loglevel','error','-y',
            '-ss',f'{second:.3f}','-i',source,'-frames:v','1','-an',target])
    shot = Image.open(target).convert('RGB')
    if shot.size != (1920, 1080):
        raise ValueError('Original screen capture must be 1920x1080')
    return shot


def closeup(source: Path, idx: int, target: Path, stills: Path):
    """Cover the stale V18 popup exactly, showing the correct original pixels."""
    if target.is_file() and target.stat().st_size > 3000:
        return target
    if idx == 69:
        frame = get_capture(source, 2197.0, stills/'src_2197.png')
        # At 36:37, 'summary' is on source line 25 (~y=384).
        crop = frame.crop((438, 401, 1010, 484))
        title = 'CLOSE-UP  ·  THE RSS SUMMARY FIELD'
        explanation = 'The feed reader now stores entry.get("summary", "No Summary")'
    elif idx == 77:
        frame = get_capture(source, 2379.5, stills/'src_2379_5.png')
        # Actual OpenAI v Apple result, including title and 'Relevant: True'.
        crop = frame.crop((327, 490, 1240, 565))
        title = 'CLOSE-UP  ·  OPENAI–APPLE AFTER THE FIX'
        explanation = 'Relevant: True  ·  Gemini now has the article summary'
    else:
        raise ValueError('Unexpected closeup: ' + str(idx))
    p = Image.new('RGBA', (1920, 1080), (0,0,0,0))
    d = ImageDraw.Draw(p)
    x,y,w,h = 628,254,1090,500  # SAME panel bounds as old V18, so no ghost edges
    d.rounded_rectangle((x+9,y+11,x+w+9,y+h+11),23,fill=(40,25,61,92))
    d.rounded_rectangle((x,y,x+w,y+h),23,fill='#FFFFFF',outline=PURPLE,width=5)
    d.rounded_rectangle((x+15,y+14,x+w-15,y+64),13,fill='#E6D9F2')
    d.text((x+33,y+20),title,font=font(27,True),fill=DARK)
    d.rounded_rectangle((x+20,y+81,x+w-20,y+350),15,fill='#111219')
    width = w-60
    # Preserve the real text aspect ratio; never stretch/deform code.
    ratio = min(width/crop.width, 244/crop.height)
    enhanced = crop.resize((round(crop.width*ratio),round(crop.height*ratio)), Image.Resampling.LANCZOS)
    px=x+(w-enhanced.width)//2
    py=y+85+(250-enhanced.height)//2
    p.paste(enhanced,(px,py))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((x+26,y+367,x+w-26,y+474),15,
                        fill='#F3E9FA',outline='#CEB3E4',width=2)
    if idx == 77:
        d.rounded_rectangle((x+49,y+386,x+392,y+456),16,fill='#E8D8F3')
        d.text((x+75,y+396),'RELEVANT: TRUE',font=font(33,True),fill=PURPLE)
        draw_wrapped(d,'The OpenAI–Apple article is back in the shortlist.',
                     (x+416,y+391),w-473,72,start_size=25,color=DARK)
    else:
        draw_wrapped(d,explanation,(x+45,y+388),w-100,70,
                     start_size=29,bold=True,color=PURPLE)
    target.parent.mkdir(parents=True,exist_ok=True)
    p.save(target,optimize=True)
    return target


def subscribe_page(speaker: str, narration: str, target: Path, obscure_art: Path, zeno_art: Path):
    """The original sign-holding Obscure artwork is the dominant page element."""
    picture = Image.new('RGBA',(1920,1080),BG)
    d=ImageDraw.Draw(picture)
    d.ellipse((-250,700,350,1320),fill='#D9C3EB')
    d.ellipse((1510,-300,2150,340),fill='#F4EAFC')
    d.rounded_rectangle((130,45,1790,137),23,fill=WHITE)
    d.text((180,70),'LEARN WITH OBSCURE',font=font(31,True),fill=PURPLE)
    d.text((1750,76),'ZENO TECH SCOUT',font=font(29,True),fill=DARK,anchor='ra')
    d.rounded_rectangle((180,125,532,133),3,fill=PINK)
    d.rounded_rectangle((128,162,1791,910),31,fill='#FFFFFFFA',outline=PURPLE,width=4)
    d.rounded_rectangle((160,202,870,883),28,fill='#F6ECFC',outline='#C8AEE0',width=3)
    d.ellipse((223,264,819,851),fill='#EDDEF7')
    contain_original(picture,obscure_art,(190,219,846,870))
    d=ImageDraw.Draw(picture)
    d.rounded_rectangle((923,228,1726,308),18,fill='#F2E5FA')
    d.text((955,250),'LEARN WITH OBSCURE',font=font(31,True),fill=PURPLE)
    d.text((956,355),'FINISH THE',font=font(63,True),fill=DARK)
    d.text((956,438),'AI NEWS SCOUT',font=font(57,True),fill=DARK)
    d.rounded_rectangle((951,563,1712,710),30,fill=PINK)
    d.rounded_rectangle((974,596,1065,674),18,fill=WHITE)
    d.polygon(((1007,608),(1007,662),(1051,636)),fill=PINK)
    d.text((1109,601),'SUBSCRIBE',font=font(63,True),fill=WHITE)
    d.rounded_rectangle((960,753,1700,860),20,fill='#F5EAF9',outline='#CCA9E1',width=2)
    d.text((988,767),'COMING IN PART TWO',font=font(25,True),fill=PURPLE)
    d.text((988,808),'Verify  •  Rank  •  Choose a headline',font=font(26,True),fill=DARK)
    contain_original(picture,zeno_art,(1730,752,1900,1050))
    d=ImageDraw.Draw(picture)
    d.rounded_rectangle((167,922,1745,1059),23,fill=WHITE,outline='#C8AEDB',width=3)
    accent=PURPLE if speaker=='student' else PINK
    d.rounded_rectangle((181,935,435,1045),18,
                        fill='#EEE2F6' if speaker=='student' else '#FEE6F2',
                        outline=accent,width=3)
    d.text((308,992),'OBSCURE' if speaker=='student' else 'ZENO SENSEI',
           font=font(27,True),fill=DARK,anchor='mm')
    draw_wrapped(d,narration,(465,947),1195,96,start_size=28,bold=True,color=DARK)
    target.parent.mkdir(parents=True,exist_ok=True)
    picture.convert('RGB').save(target,optimize=True)
    return target


def wav_duration(path):
    with wave.open(str(path),'rb') as wf:
        if not wf.getnframes() or wf.getframerate()<=0:
            raise ValueError(f'Invalid WAV: {path}')
        return wf.getnframes()/wf.getframerate()


def clip_paths(directory):
    model=os.environ.get('LWO_GEMINI_TTS_MODEL','gemini-3.8-flash-lite-tts')
    return [directory/(f'{i:02d}_'+hashlib.sha256((model+'|'+speaker+'|'+line).encode()).hexdigest()[:20]+'.wav')
            for i,(speaker,line) in enumerate(NEW_OUTRO)]


def prep_audio(outdir, max_new):
    paths=clip_paths(outdir)
    missing=[i for i,p in enumerate(paths) if not p.is_file() or p.stat().st_size<1024]
    print('V19 outro lines:',len(paths),'missing:',len(missing))
    if not missing:
        return
    if not os.getenv('GEMINI_API_KEY'):
        raise RuntimeError('Load your root .env using uv run --env-file .env ...')
    tts=v18.audio_module()
    outdir.mkdir(parents=True,exist_ok=True)
    for i in missing[:max_new]:
        speaker, line=NEW_OUTRO[i]
        print(f'VOICE {i+1}/4 {speaker} ...',flush=True)
        tts.request_audio(line,speaker,paths[i])
        print(f'Cached: {paths[i].name} ({wav_duration(paths[i]):.2f}s)',flush=True)
    print('Rerun preparation until it reports missing: 0.')


def old_cue_timing(input_video: Path, work: Path):
    """Recover exact cue frames from the actual cached V18 voice durations."""
    source_work=input_video.parent/'v18_story_work'/'narration'
    paths=v18.clip_paths(source_work)
    for i,p in list(paths.items()):
        if not p.is_file():
            candidates=list(source_work.glob(f'{i:03d}_*.wav'))
            if len(candidates)==1: paths[i]=candidates[0]
            else: raise FileNotFoundError(
                f'Original V18 narration cue {i} missing in {source_work}; '
                'need the V18 cached WAVs to locate accurate clip boundaries.')
    import csv
    shotmap=ROOT/'videos'/'zeno_tech_scout'/'v14_shot_map.csv'
    rows=list(csv.DictReader(shotmap.open(encoding='utf-8-sig',newline='')))
    frames={i:v18.length_in_frames(i,int(r['n']),paths) for i,r in enumerate(rows)}
    starts={}
    tick=v18.INTRO
    for i in v18.ORDER:
        starts[i]=tick
        tick+=frames[i]
    outro_start=tick
    full_length=tick+v18.OUTRO
    # Coffee joke begins 8:57.621, intro outro begins 8:43.433.
    # Use explicitly known V10 cue offsets, not a recalculated V18 speech length.
    # The intact V18 outro always has its original 1136 frames.
    offset_into_outro=round((537.621-523.4333333333333)*FPS)
    cutoff=outro_start+offset_into_outro
    if not (300<offset_into_outro<500):
        raise AssertionError('Unexpected outro CTA offset')
    return starts,frames,full_length,cutoff


def ensure_frame_count(video:Path,expected:int):
    stream=v18.v17.ffprobe(video)
    vs=next((s for s in stream['streams'] if s.get('codec_type')=='video'),None)
    if not vs or vs.get('r_frame_rate')!='30/1':
        raise ValueError('V18 input must be 30fps.')
    if (vs.get('width'),vs.get('height'))!=(1920,1080):
        raise ValueError('V18 input must be 1920x1080.')
    count=int(vs.get('nb_read_frames') or vs.get('nb_frames') or 0)
    if count and abs(count-expected)>1:
        raise ValueError(f'Expected original V18 {expected} frames, found {count}. '
                         'Use untrimmed V18_Review or V18_Subscribe_Review, not V17.')


def pcm_audio_prefix(video:Path,numframes:int,work:Path):
    wav=work/'v19_original_48k.wav'
    if not wav.is_file():
        ff(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',video,
            '-vn','-ar','48000','-ac','1','-c:a','pcm_s16le',wav])
    with wave.open(str(wav),'rb') as read:
        if read.getframerate()!=HZ or read.getnchannels()!=1 or read.getsampwidth()!=2:
            raise ValueError('Wrong original PCM format')
        chunk=read.readframes(numframes*SAMPLES_PER_FRAME)
        expected=numframes*SAMPLES_PER_FRAME*2
        if len(chunk)<expected: raise ValueError('Original audio ends before outro cut')
    return chunk


def build_outro_audio(video:Path,split:int,paths,work:Path):
    target=work/'v19_audio.wav'
    prefix=pcm_audio_prefix(video,split,work)
    frame_sizes=[]
    with wave.open(str(target),'wb') as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(HZ)
        out.writeframesraw(prefix)
        for idx,clip in enumerate(paths):
            audio=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(clip),
                 '-ar',str(HZ),'-ac','1','-f','s16le','-c:a','pcm_s16le','-'],
                 stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
            pause_frames=10 if idx<len(paths)-1 else 18
            framecount=math.ceil(len(audio)/(SAMPLES_PER_FRAME*2))+pause_frames
            capacity=framecount*SAMPLES_PER_FRAME*2
            out.writeframesraw(audio.ljust(capacity,b'\0'))
            frame_sizes.append(framecount)
    return target,frame_sizes


def video_prefix_with_fixes(video,split,starts,frames,overlays,work):
    part=work/'v19_prefix_fixed.mp4'
    # No stale cache reuse from previous review versions.
    if part.is_file() and part.stat().st_size>3000:return part
    inputs=['ffmpeg','-hide_banner','-loglevel','error','-y','-i',video]
    for idx in (69,77):
        inputs+=['-loop','1','-framerate','30','-i',overlays[idx]]
    a0,b0=starts[69],starts[69]+frames[69]-1
    a1,b1=starts[77],starts[77]+frames[77]-1
    graph=(f'[0:v]fps=30,trim=end_frame={split},setpts=N/(30*TB)[base];'
           f"[base][1:v]overlay=0:0:enable='between(n,{a0},{b0})':format=auto[v1];"
           f"[v1][2:v]overlay=0:0:enable='between(n,{a1},{b1})':format=auto,format=yuv420p[v]")
    inputs+=['-filter_complex',graph,'-map','[v]','-frames:v',str(split),'-an',
             '-c:v','libx264','-preset','veryfast','-crf','21','-r','30',
             '-pix_fmt','yuv420p','-threads','2',part]
    ff(inputs)
    return part


def make_card_clips(paths,frame_sizes,art,zeno,work):
    segments=[]
    for i,((speaker,line),n) in enumerate(zip(NEW_OUTRO,frame_sizes)):
        poster=subscribe_page(speaker,line,work/f'v19_subscribe_{i}.png',art,zeno)
        clip=work/f'v19_subscribe_{i}.mp4'
        if not clip.is_file() or clip.stat().st_size<1000:
            ff(['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1',
                '-framerate','30','-i',poster,'-frames:v',str(n),'-an','-r','30',
                '-c:v','libx264','-preset','veryfast','-crf','21',
                '-pix_fmt','yuv420p','-threads','2',clip])
        segments.append(clip)
    return segments


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,help='Completed V18 Review or V18 Subscribe Review MP4')
    p.add_argument('--source',type=Path,help='Original screen recording: 2026-11-29 18-33-47.mp4')
    p.add_argument('--output',type=Path)
    p.add_argument('--workdir',type=Path,default=ROOT/'media'/'zeno_tech_scout'/'v19_polish_work')
    p.add_argument('--subscribe-art',type=Path,default=SUBSCRIBE_ART)
    p.add_argument('--zeno-art',type=Path,default=ZENO_ART)
    p.add_argument('--prepare-audio',action='store_true')
    p.add_argument('--max-new',type=int,default=4)
    p.add_argument('--preview-only',action='store_true')
    a=p.parse_args()
    work=a.workdir
    for folder in ('stills','popups','narration'): (work/folder).mkdir(parents=True,exist_ok=True)
    paths=clip_paths(work/'narration')
    if a.prepare_audio:
        prep_audio(work/'narration',a.max_new)
        return
    if a.preview_only:
        if not a.source or not a.source.is_file(): p.error('--source is required for closeup preview')
        for idx in (69,77):
            image=closeup(a.source,idx,work/'popups'/f'v19_{idx}.png',work/'stills')
            print('CLOSE-UP:',image)
        subscribe_page('robot',NEW_OUTRO[-1][1],work/'subscribe_preview.png',
                       a.subscribe_art,a.zeno_art)
        print('SUBSCRIBE PREVIEW:',work/'subscribe_preview.png')
        return
    if not a.input or not a.input.is_file():p.error('Pass an existing --input V18 MP4')
    if not a.source or not a.source.is_file():p.error('Pass the original --source MP4')
    if not a.output:p.error('--output is required for full render')
    if a.input.resolve()==a.output.resolve():p.error('--output must differ from --input')
    for path in paths:
        if not path.is_file() or wav_duration(path)<=0:
            raise FileNotFoundError('New outro voice clips missing. Run --prepare-audio first: '+str(path))
    starts,frames,expected,split=old_cue_timing(a.input,work)
    ensure_frame_count(a.input,expected)
    for idx in (69,77):
        if starts[idx]+frames[idx]>=split:
            raise RuntimeError('A close-up cue spills past the outro cut')
    overlays={idx:closeup(a.source,idx,work/'popups'/f'v19_{idx}.png',work/'stills')
              for idx in (69,77)}
    soundtrack,frame_sizes=build_outro_audio(a.input,split,paths,work)
    prefix=video_prefix_with_fixes(a.input,split,starts,frames,overlays,work)
    cards=make_card_clips(paths,frame_sizes,a.subscribe_art,a.zeno_art,work)
    seq=[prefix]+cards
    listfile=work/'v19_parts.txt'
    listfile.write_text(''.join("file '"+str(q.resolve()).replace("'","'\\''")+"'\n" for q in seq),encoding='utf-8')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    ff(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0',
        '-i',listfile,'-i',soundtrack,'-map','0:v:0','-map','1:a:0',
        '-c:v','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512',
        '-c:a','aac','-b:a','192k','-movflags','+faststart',a.output])
    expected_final=split+sum(frame_sizes)
    print('EXPORT',a.output)
    print('FRAME COUNT',expected_final,'DURATION',expected_final/FPS,'seconds')
    print('Original outro preserved until',split/FPS,'sec, then 4 NEW voice clips')
    print('Corrected original screenshot callouts: cue 69, cue 77')
    print('Full playback review needed before uploading.')


if __name__=='__main__':main()