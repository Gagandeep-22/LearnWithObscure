#!/usr/bin/env python3
"""Zeno Tech Scout V17: picture-and-speech synchronized editorial recut.

Unlike renaming captions, this tool edits the ACTUAL recorded video and audio.
It takes the fully rendered V16 video and original 60fps screen capture:

uv run --with pillow python videos/zeno_tech_scout/render_v17_recut.py `
  --input media/zeno_tech_scout/Zeno_Tech_Scout_V16_Review.mp4 `
  --source "$HOME\\Videos\\2026-11-29 18-33-47.mp4" `
  --map videos/zeno_tech_scout/v14_shot_map.csv `
  --output media/zeno_tech_scout/Zeno_Tech_Scout_V17_Review.mp4

V17 reorders two *existing* spoken cues so exception handling is explained
next to the actual try/except implementation, drops coffee-grinder/scrolling
cues completely (both picture and speech), and adds callout excerpts cropped
from the REAL source recording. No synthetic or rewritten speech is claimed.

This is still a review, because other V10 provisional voiceover lines remain.
"""
from __future__ import annotations
import argparse
import csv
import json
import subprocess
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FPS=30
SRC_FPS=48000
SAMPLES_PER_FRAME=SRC_FPS//FPS  # exact at 48k / 30fps
INTRO_FRAMES=632
OUTRO_FRAMES=1136
TOTAL_FRAMES=16839
SKIP={58,59,60,61,70}
MOVING=[14,15]
POPUPS={
    7: ('uv add', (410,600,1160,820), 68.0),
    14: ('HTTP error handling', (355,370,1065,590), 575.0),
    15: ('HTTP error handling', (355,370,1065,590), 575.0),
    27: ('Deduplicate links', (305,253,855,475), 602.5),
    62: ('OpenAI–Apple: headline-only result', (310,777,1070,855), 1947.0),
    63: ('OpenAI–Apple: headline-only result', (310,777,1070,855), 1947.0),
    65: ('Gemini: title + summary', (310,124,1130,535), 2010.0),
    66: ('Missing summary field', (310,590,1050,825), 2170.0),
    67: ('Capture article summary', (315,95,1050,425), 2197.0),
    77: ('Result after adding context', (290,590,1100,817), 2379.5),
}


def run(args):
    p=subprocess.run([str(a) for a in args],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if p.returncode:
        raise RuntimeError('Command failed: '+ ' '.join(str(a) for a in args[:9])+'\n'+p.stderr.decode(errors='replace')[-2500:])
    return p.stdout.decode(errors='replace')


def ffprobe(path):
    return json.loads(run(['ffprobe','-v','error','-count_frames','-show_streams',
                           '-show_format','-of','json',path]))


def font(size, bold=False):
    names=(['segoeuib.ttf','arialbd.ttf'] if bold else ['segoeui.ttf','arial.ttf'])
    for base in [Path('C:/Windows/Fonts'),Path('/usr/share/fonts/truetype/dejavu')]:
        for name in names+(['DejaVuSans-Bold.ttf'] if bold else ['DejaVuSans.ttf']):
            p=base/name
            if p.exists(): return ImageFont.truetype(str(p),size)
    return ImageFont.load_default()


def source_image(source,t,path):
    if not path.exists() or path.stat().st_size<1000:
        run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(t),
             '-i',source,'-frames:v','1','-an',path])
    return Image.open(path).convert('RGB')


def popup(src, idx, path, stills):
    """Transparent 1080p overlay: all magnified content is real footage."""
    if path.exists() and path.stat().st_size>1000:return
    name,rect,tm=POPUPS[idx]
    frame=source_image(src,tm,stills/f'{str(tm).replace(".","_")}.png')
    excerpt=frame.crop(rect)
    image=Image.new('RGBA',(1920,1080),(0,0,0,0));d=ImageDraw.Draw(image)
    # Readable large callouts (~39% wider than V17's original). Keep every
    # overlay within the VS Code demo, above the speaker-caption strip.
    x,y,w,h=628,288,1090,460
    if idx in (14,15): y,h=216,565
    if idx in (62,63): y,h=362,385
    if idx in (65,66,67,77): y,h=254,500
    d.rounded_rectangle((x+9,y+11,x+w+9,y+h+11),22,fill=(40,25,61,83))
    d.rounded_rectangle((x,y,x+w,y+h),22,fill='#FFFFFFF8',outline='#7B3FA1',width=5)
    d.rounded_rectangle((x+16,y+14,x+w-16,y+61),12,fill='#E6D9F2')
    title='CLOSE-UP  ·  '+name.upper()
    d.text((x+34,y+19),title,font=font(29,True),fill='#352044')
    # Leave enough breathing room around a readable, genuinely recorded code/output crop.
    if idx in (14,15):
        # Both crops must come from the post-refactor recording. The old
        # 151s screenshot had def fetch_news() with no parameters, while
        # the lower crop showed calls passing feed_url and source_name.
        request=source_image(src,575.0,stills/'575_0.png').crop((355,85,1100,230))
        a_width=w-56
        a_height=185
        request=request.resize((a_width,a_height),Image.Resampling.LANCZOS)
        d.rounded_rectangle((x+26,y+74,x+w-26,y+291),11,fill='#11121B')
        image.paste(request,(x+28,y+87))
        excerpt=excerpt.resize((a_width,209),Image.Resampling.LANCZOS)
        d.rounded_rectangle((x+26,y+307,x+w-26,y+h-16),11,fill='#11121B')
        image.paste(excerpt,(x+28,y+320))
        d.line((x+42,y+297,x+w-42,y+297),fill='#FF75AC',width=4)
    else:
        usablew,usableh=w-46,h-92
        ratio=min(usablew/excerpt.width,usableh/excerpt.height)
        excerpt=excerpt.resize((max(1,int(excerpt.width*ratio)),max(1,int(excerpt.height*ratio))),Image.Resampling.LANCZOS)
        picx=x+(w-excerpt.width)//2
        picy=y+77+(usableh-excerpt.height)//2
        d.rounded_rectangle((x+19,y+73,x+w-19,y+h-17),12,fill='#11121B')
        image.paste(excerpt,(picx,picy))
    image.save(path,optimize=True)


def render_one(idx,row,source,input_video,output,offset,work):
    if output.exists() and output.stat().st_size>4000:return
    n=int(row['n'])
    start=offset/FPS
    inp=['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',f'{start:.6f}',
         '-i',input_video]
    if idx in POPUPS:
        po=work/'popups'/(f'{idx:03}_arguments_fixed_v22.png' if idx in (14,15) else f'{idx:03}.png')
        popup(source,idx,po,work/'stills')
        inp+=['-loop','1','-framerate','30','-i',po]
        flt=(f'[0:v]fps=30,trim=end_frame={n},setpts=N/(30*TB)[v0];'
             f'[v0][1:v]overlay=0:0:format=auto,format=yuv420p[v]')
        inp+=['-filter_complex',flt,'-map','[v]']
    else:
        inp+=['-vf',f'fps=30,trim=end_frame={n},setpts=N/(30*TB)', '-map','0:v:0']
    inp+=['-an','-frames:v',n,'-r','30','-c:v','libx264','-preset','ultrafast',
          '-crf','24','-pix_fmt','yuv420p','-threads','2',
          '-x264-params','keyint=60:min-keyint=60:scenecut=0',output]
    run(inp)


def make_audio(input_video,rows,order,offsets,work):
    wav=work/'temp_original_audio.wav'
    if not wav.exists():
        run(['ffmpeg','-hide_banner','-loglevel','error','-y',
             '-i',input_video,'-vn','-ar',SRC_FPS,'-ac','1',
             '-c:a','pcm_s16le',wav])
    with wave.open(str(wav),'rb') as f:
        assert f.getframerate()==SRC_FPS and f.getnchannels()==1 and f.getsampwidth()==2
        data=f.readframes(f.getnframes())
    out=work/'edited_narration.wav'
    with wave.open(str(out),'wb') as f:
        f.setnchannels(1);f.setframerate(SRC_FPS);f.setsampwidth(2)
        # Each video frame is precisely 1600 PCM samples at 48kHz, so the
        # rearranged audio stays frame-exact with the assembled picture.
        def audio_section(frame0,frames):
            p=frame0*SAMPLES_PER_FRAME*2
            n=frames*SAMPLES_PER_FRAME*2
            part=data[p:p+n]
            if len(part)<n:part+=b'\x00'*(n-len(part))
            f.writeframesraw(part)
        audio_section(0,INTRO_FRAMES)
        for i in order:audio_section(offsets[i],int(rows[i]['n']))
        outro_offset=INTRO_FRAMES+sum(int(x['n']) for x in rows)
        audio_section(outro_offset,OUTRO_FRAMES)
    return out


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,required=True,help='Full already-rendered V16 MP4 with sound')
    p.add_argument('--source',type=Path,required=True,help='Original full-quality screen recording')
    p.add_argument('--map',type=Path,required=True,help='80-cue V16 shot map')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--workdir',type=Path)
    p.add_argument('--only',type=int,nargs='*',help='Render only selected original cue numbers, then exit')
    a=p.parse_args()
    for v in (a.input,a.source,a.map):
        if not v.is_file():p.error('Missing input: '+str(v))
    rows=list(csv.DictReader(a.map.open(encoding='utf-8-sig',newline='')))
    if len(rows)!=80 or sum(int(r['n']) for r in rows)!=15071:
        raise ValueError('Expected the locked V16 80-cue shot map')
    if [int(r['i']) for r in rows]!=list(range(80)):
        raise ValueError('Cue indices must be sequential 0..79')
    info=ffprobe(a.input)
    stream=next((s for s in info['streams'] if s['codec_type']=='video'),None)
    if not stream or stream.get('width')!=1920 or stream.get('height')!=1080:
        raise ValueError('Expected completed 1920x1080 V16 source MP4')
    if stream.get('r_frame_rate')!='30/1':
        raise ValueError('Expected 30fps source; found '+str(stream.get('r_frame_rate')))
    total=int(stream.get('nb_read_frames') or stream.get('nb_frames') or 0)
    if total and total!=TOTAL_FRAMES:
        raise ValueError(f'Expected {TOTAL_FRAMES} source frames; found {total}. Do not recut an already-trimmed edit.')
    wd=a.workdir or a.output.parent/'v17_large_callouts_work'
    for fld in ('stills','popups','scenes'): (wd/fld).mkdir(parents=True,exist_ok=True)
    offsets={};off=INTRO_FRAMES
    for idx,row in enumerate(rows):offsets[idx]=off;off+=int(row['n'])
    # Existing voice clips are rearranged as picture+speech pairs.
    # After the initial RSS explanation, jump directly to first fetched results.
    # Later, when we actually see try/except code, ask and answer the failure question.
    # Remove the coffee-grinder dialogue AND the confusing scrolling footage.
    order=list(range(0,14))+list(range(16,25))+MOVING+list(range(25,58))+list(range(62,70))+list(range(71,80))
    assert set(order)==set(range(80))-SKIP and len(order)==75
    selected=(a.only if a.only else order)
    for i in selected:
        if i not in range(80):p.error(f'Invalid cue index {i}')
        path=wd/'scenes'/(f'{i:03d}_arguments_fixed_v22.mp4' if i in (14,15) else f'{i:03d}.mp4')
        render_one(i,rows[i],a.source,a.input,path,offsets[i],wd)
        print(f'RENDERED cue {i:02d} / 80',flush=True)
    if a.only:
        print('Preview-only scenes:',wd/'scenes')
        return
    intro=wd/'intro.mp4'
    outro=wd/'outro.mp4'
    if not intro.exists():
        run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',a.input,
             '-vf',f'fps=30,trim=end_frame={INTRO_FRAMES},setpts=N/(30*TB)',
             '-frames:v',INTRO_FRAMES,'-an','-c:v','libx264','-preset','ultrafast',
             '-crf','24','-r','30','-pix_fmt','yuv420p',intro])
    if not outro.exists():
        run(['ffmpeg','-hide_banner','-loglevel','error','-y',
             '-ss',f'{off/FPS:.6f}','-i',a.input,
             '-vf',f'fps=30,trim=end_frame={OUTRO_FRAMES},setpts=N/(30*TB)',
             '-frames:v',OUTRO_FRAMES,'-an','-c:v','libx264',
             '-preset','ultrafast','-crf','24','-r','30','-pix_fmt','yuv420p',outro])
    seq=[intro]+[wd/'scenes'/(f'{i:03d}_arguments_fixed_v22.mp4' if i in (14,15) else f'{i:03d}.mp4') for i in order]+[outro]
    concat=wd/'video_segments.txt'
    concat.write_text(''.join("file '"+str(q.resolve()).replace("'","'\\''")+"'\n" for q in seq),encoding='utf-8')
    audio=make_audio(a.input,rows,order,offsets,wd)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0',
         '-i',concat,'-i',audio,'-map','0:v:0','-map','1:a:0','-c:v','copy',
         '-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-c:a','aac',
         '-b:a','192k','-movflags','+faststart',a.output])
    goal=INTRO_FRAMES+sum(int(rows[i]['n']) for i in order)+OUTRO_FRAMES
    print('EXPORT',a.output,flush=True)
    print('Expected frames:',goal,'duration:',goal/FPS,'seconds',flush=True)
    print('Skipped cues:',sorted(SKIP),'and moved cues:',MOVING,flush=True)

if __name__=='__main__':main()