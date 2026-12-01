#!/usr/bin/env python3
"""Render the Zeno Tech Scout V11 review/master picture from original screen capture.

Do not commit input videos, API credentials, generated voice clips or renders.
The V10 reference supplies temporary narration and 720p intro/outro. Replace its
audio with creator-approved character voice recordings before publication.

Example:
  python videos/zeno_tech_scout/edit_v11.py --source "screen.mp4" \
      --reference "Zeno_Tech_Scout_V10_Live_Footage_Sync_Review.mp4" \
      --output "Zeno_Tech_Scout_V11_1080p.mp4"
Requires ffmpeg/ffprobe on PATH and Pillow (installed with Manim).
Canonical mascot PNGs are read unchanged from assets/characters/.
"""
from __future__ import annotations
import argparse
import csv
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FPS=30
W,H=1920,1080
BG,DARK,PURPLE,PINK,WHITE,LAVENDER=('#E6D9F2','#352044','#7B3FA1','#FF75AC','#FFFFFF','#A987C5')

def run(cmd):
    result=subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace')[-2500:])

def font(size, bold=False):
    paths=[
        ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else
         '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
        ('C:/Windows/Fonts/segoeuib.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf'),
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    ]
    for path in paths:
        if os.path.isfile(path):
            return ImageFont.truetype(path,size)
    return ImageFont.load_default()

def asset(path,maxwidth,maxheight):
    im=Image.open(path).convert('RGBA')
    im.thumbnail((maxwidth,maxheight),Image.Resampling.LANCZOS)
    return im

def wrap(draw,text,limit,f):
    lines=[];current=''
    for word in text.split():
        attempt=(current+' '+word).strip()
        if current and draw.textbbox((0,0),attempt,font=f)[2]>limit:
            lines.append(current);current=word
        else:current=attempt
    if current:lines.append(current)
    return lines

def chapter(t):
    return ('SETUP' if t<54 else 'FETCH RSS' if t<118 else
            'COLLECT & CLEAN' if t<224 else 'AI FILTER' if t<303 else
            'TEST & DEBUG' if t<454 else 'FINAL RUN')

def card(row,obscure,zeno):
    pic=Image.new('RGBA',(W,H),(0,0,0,0))
    d=ImageDraw.Draw(pic)
    d.rounded_rectangle((160,8,1760,63),15,fill=WHITE,outline=LAVENDER,width=2)
    d.text((187,20),'LEARN WITH OBSCURE  /  ZENO TECH SCOUT',
           font=font(23,True),fill=DARK)
    headline=chapter(float(row['target_start']))
    headline_size=d.textbbox((0,0),headline,font=font(22,True))[2]
    d.text((1726-headline_size,21),headline,font=font(22,True),fill=PURPLE)
    d.rounded_rectangle((157,67,1763,974),11,outline=PURPLE,width=3)
    # Setup-only tip: displays an official Windows installation method
    # while uv is introduced, without replacing or obscuring the VS Code footage.
    if int(row['i']) in (1,2,3):
        d.rounded_rectangle((1040,83,1748,218),17,fill=WHITE,
                            outline=PINK,width=4)
        d.text((1062,97),"INSTALL uv  •  WINDOWS",font=font(23,True),fill=PURPLE)
        d.text((1062,133),"PowerShell:",font=font(20,True),fill=DARK)
        d.text((1062,161),"winget install --id=astral-sh.uv -e",
               font=font(20,True),fill=DARK)
        d.text((1062,192),"Then verify: uv --version",
               font=font(17),fill=PURPLE)
    name,_,spoken=row['narration'].partition(':')
    who='obscure' if name.strip().lower()=='obscure' else 'zeno'
    accent=PINK if who=='obscure' else PURPLE
    for persona,sprite,x in (('obscure',obscure,5),('zeno',zeno,1770)):
        col=PINK if persona=='obscure' else PURPLE
        d.rounded_rectangle((x,787,x+144,1055),18,fill='#FFFFFFE8',
                            outline=col,width=5 if persona==who else 2)
        little=sprite.copy()
        little.thumbnail((143,228 if persona==who else 215),Image.Resampling.LANCZOS)
        y=812+(12 if persona!=who else 0)
        pic.alpha_composite(little,(x+(144-little.width)//2,y+(220-little.height)//2))
    # Subtitle panel begins AFTER the 900px-tall screen capture: never cover code.
    d.rounded_rectangle((164,980,1756,1068),18,fill=WHITE,outline=accent,width=3)
    d.rounded_rectangle((178,992,375,1056),13,fill=accent)
    d.text((276,1023),'OBSCURE' if who=='obscure' else 'ZENO SENSEI',
           font=font(24,True),fill=WHITE,anchor='mm',align='center')
    for size in (32,29,27,25,23,21):
        f=font(size,True);lines=wrap(d,spoken.strip(),1334,f)
        if len(lines)<=3 and len(lines)*(size+5)<=76:break
    if len(lines)>3:raise ValueError('Subtitle needs a shorter editorial cue')
    top=1023-(len(lines)*(size+4))//2
    for k,line in enumerate(lines):
        d.text((393,top+k*(size+4)),line,font=f,fill=DARK)
    d.rounded_rectangle((380,1073,1570,1077),2,fill=LAVENDER)
    prog=(float(row['target_end'])-21.083)/(523.436-21.083)
    d.rounded_rectangle((380,1073,380+int(1190*min(max(prog,0),1)),1077),
                        2,fill=accent)
    return pic

def segment(row, source, overlay, dest):
    if dest.exists() and dest.stat().st_size>2000:return
    n=int(row['n']);duration=n/FPS
    start=float(row['source_start']);stop=float(row['source_end'])
    span=stop-start
    crop=row['crop'].split(',')[0]
    if crop.startswith('crop=1280:620:'):
        crop='crop=1280:720:275:360'
    # Decimate original 60fps BEFORE expensive crop and scale.
    scene_filter=f'fps=30,{crop},scale=1600:900:flags=bicubic'
    if row['mode']=='hold' or span<=.12:
        timing=f'trim=duration=0.07,setpts=PTS-STARTPTS,{scene_filter}'
        source_duration=.11
    else:
        # The last action in cue 71 completes the switch from Step 5
        # to Step 6; allow a longer visible freeze *after* that change.
        final_hold=1.70 if int(row['i'])==71 else .42
        moving=max(.4,duration-final_hold)
        if span<=moving*1.38:
            speed=span/moving
            timing=(f'trim=duration={span:.6f},'
                    f'setpts=(PTS-STARTPTS)/{speed:.7f},{scene_filter}')
        else:
            speed=1.26
            lead=moving*.5*speed
            tail=moving*.5*speed
            tail_start=max(lead+.02,span-tail)
            # Temporal ellipsis: first action + latest result, never rewind.
            timing=(f'split=2[a][b];'
                    f'[a]trim=start=0:duration={lead:.6f},'
                    f'setpts=(PTS-STARTPTS)/{speed:.6f}[a1];'
                    f'[b]trim=start={tail_start:.6f}:end={span:.6f},'
                    f'setpts=(PTS-STARTPTS)/{speed:.6f}[b1];'
                    f'[a1][b1]concat=n=2:v=1:a=0,{scene_filter}')
        source_duration=span+.07
    vf=(f'[0:v]{timing},'
        f'tpad=stop_mode=clone:stop_duration={duration+.5:.6f},'
        f'trim=end_frame={n},setpts=PTS-STARTPTS,'
        f'pad=1920:1080:160:70:color=0xE6D9F2[base];'
        f'[base][1:v]overlay=0:0:format=yuv420,format=yuv420p[v]')
    run(['ffmpeg','-hide_banner','-loglevel','error','-y',
         '-ss',f'{start:.6f}','-t',f'{source_duration:.6f}','-i',str(source),
         '-loop','1','-framerate','30','-i',str(overlay),
         '-filter_complex',vf,'-map','[v]','-frames:v',str(n),'-an',
         '-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p',
         '-r','30','-threads','2',
         '-x264-params','keyint=60:min-keyint=60:scenecut=0',str(dest)])

def bookend(reference, dest, start, frames):
    if dest.exists():return
    run(['ffmpeg','-hide_banner','-loglevel','error','-y',
         '-ss',str(start),'-i',str(reference),
         '-vf',f'scale=1920:1080:flags=lanczos,fps=30,'
               f'trim=end_frame={frames},setpts=PTS-STARTPTS',
         '-frames:v',str(frames),'-an','-c:v','libx264','-preset','veryfast',
         '-crf','23','-pix_fmt','yuv420p','-r','30','-threads','2',
         '-x264-params','keyint=60:min-keyint=60:scenecut=0',str(dest)])

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--reference',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--shots',type=Path,
                   default=Path(__file__).with_name('v12_shot_map.csv'))
    p.add_argument('--workers',type=int,default=2)
    p.add_argument('--workdir',type=Path)
    p.add_argument('--obscure',type=Path)
    p.add_argument('--zeno',type=Path)
    a=p.parse_args()
    root=Path(__file__).resolve().parents[2]
    ob=a.obscure or root/'assets/characters/student_chibi.png'
    ze=a.zeno or root/'assets/characters/robot_mentor.png'
    for path in (a.source,a.reference,a.shots,ob,ze):
        if not path.exists():p.error(f'File not found: {path}')
    rows=list(csv.DictReader(a.shots.open(encoding='utf-8-sig',newline='')))
    if len(rows)!=80:raise ValueError('Expected the 80 locked narration scenes')
    if sum(int(r['n']) for r in rows)!=15071:
        raise ValueError('Video frame budget changed; audio synchronization unsafe')
    wd=a.workdir or (a.output.parent/'zeno_v11_work')
    ui=wd/'caption_cards';parts=wd/'parts'
    ui.mkdir(parents=True,exist_ok=True);parts.mkdir(parents=True,exist_ok=True)
    obscure=asset(ob,140,220);zeno=asset(ze,145,223)
    for i,row in enumerate(rows):
        path=ui/f'{i:03d}.png'
        if not path.exists():card(row,obscure,zeno).save(path,optimize=True)
    bookend(a.reference,parts/'intro.mp4',0,632)
    bookend(a.reference,parts/'outro.mp4',523.4333333333333,1136)
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        fs=[ex.submit(segment,row,a.source,ui/f'{i:03d}.png',
                      parts/f'{i:03d}.mp4') for i,row in enumerate(rows)]
        for k,f in enumerate(as_completed(fs),1):
            f.result()
            if k%10==0:print(f'{k}/80 segments',flush=True)
    ordered=[parts/'intro.mp4',*[parts/f'{i:03d}.mp4' for i in range(80)],
             parts/'outro.mp4']
    listfile=wd/'concat.txt'
    listfile.write_text(''.join("file '"+str(x.resolve()).replace("'","'\\''")+
                                "'\n" for x in ordered),encoding='utf-8')
    picture=wd/'picture.mp4'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat',
         '-safe','0','-i',str(listfile),'-c','copy',str(picture)])
    a.output.parent.mkdir(parents=True,exist_ok=True)
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(picture),
         '-i',str(a.reference),'-map','0:v:0','-map','1:a:0','-c:v','copy',
         '-c:a','aac','-b:a','160k',
         '-af','highpass=f=80,lowpass=f=15000,'
               'acompressor=threshold=-20dB:ratio=2:attack=20:release=160',
         '-movflags','+faststart','-t','561.3',str(a.output)])
    print('Created',a.output)

if __name__=='__main__':main()
