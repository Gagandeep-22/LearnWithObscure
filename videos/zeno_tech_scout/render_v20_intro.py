#!/usr/bin/env python3
"""V20 mascot-first opening. Reveal project details only when Zeno starts speaking.

Keep all audio and V19 content after 00:21.067 unchanged.
Run: uv run --with pillow python videos/zeno_tech_scout/render_v20_intro.py
     --input media/zeno_tech_scout/Zeno_Tech_Scout_V19_Review.mp4
     --output media/zeno_tech_scout/Zeno_Tech_Scout_V20_Review.mp4
For standalone intro images: --preview-only (no input/output required).
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[2]
OBSCURE=ROOT/'assets'/'characters'/'student_chibi.png'
ZENO=ROOT/'assets'/'characters'/'robot_mentor.png'
BG,DARK,PURPLE,PINK,WHITE='#E6D9F2','#352044','#7B3FA1','#FF75AC','#FFFFFF'
# Boundaries match original intro audio at 0, 6.057, 12.750 and 16.120s.
BEATS=(182,383,483,632)

def font(size,bold=True):
    names=['segoeuib.ttf','arialbd.ttf'] if bold else ['segoeui.ttf','arial.ttf']
    paths=[Path('C:/Windows/Fonts')/f for f in names]
    paths.append(Path('/usr/share/fonts/truetype/dejavu')/
                 ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'))
    for f in paths:
        if f.is_file():return ImageFont.truetype(str(f),size)
    raise RuntimeError('Please install a scalable TrueType font.')

def paste_art(picture,file,box):
    """Use the canonical transparent repo image; no character redesign."""
    if not file.is_file():raise FileNotFoundError(str(file))
    art=Image.open(file).convert('RGBA')
    art.thumbnail((box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS)
    x=box[0]+(box[2]-box[0]-art.width)//2
    y=box[1]+(box[3]-box[1]-art.height)//2
    picture.alpha_composite(art,(x,y))

def mid(d,t,x,y,size=32,color=DARK):
    d.text((x,y),t,font=font(size),fill=color,anchor='mm')

def make_stage(stage,ob,ze,target):
    picture=Image.new('RGBA',(1920,1080),BG);d=ImageDraw.Draw(picture)
    d.ellipse((-320,600,450,1360),fill='#D5BCE8')
    d.ellipse((1500,-430,2240,330),fill='#F1E8FA')
    d.rounded_rectangle((145,40,1775,138),24,fill=WHITE)
    d.text((183,69),'LEARN WITH OBSCURE',font=font(32),fill=PURPLE)
    d.rounded_rectangle((182,121,534,129),4,fill=PINK)
    d.text((1739,75),'WITH ZENO SENSEI',font=font(24),fill=DARK,anchor='ra')
    d.rounded_rectangle((150,162,1770,963),34,fill='#FFFFFFF8',outline=PURPLE,width=4)
    if stage==0:
        # No project title or details until Zeno replies.
        d.ellipse((215,240,885,920),fill='#F3E7FA')
        d.ellipse((1020,250,1700,920),fill='#F7EBF9')
        paste_art(picture,ob,(220,240,876,917))
        paste_art(picture,ze,(1025,246,1707,912))
        d=ImageDraw.Draw(picture)
        d.rounded_rectangle((564,210,1375,351),29,fill=WHITE,outline='#B79BD3',width=4)
        mid(d,'Zeno Sensei!',970,255,35,PURPLE)
        mid(d,'Are we building an AI agent together?',970,312,31)
    else:
        d.rounded_rectangle((280,196,1640,305),25,fill='#F2E6F9')
        mid(d,'MEET ZENO TECH SCOUT',960,251,54,PURPLE)
        d.rounded_rectangle((255,366,1665,757),30,fill=WHITE,outline='#D1B4E7',width=3)
        for i,(label,detail) in enumerate([
            ('RSS FEEDS','Collect real headlines'),
            ('GEMINI','Classify AI relevance'),
            ("ZENO'S BRIEF",'Choose strong stories')
        ]):
            x=306+i*457;accent=PURPLE if i!=1 else PINK
            d.rounded_rectangle((x,418,x+391,680),23,
               fill='#F5EDF9' if i!=1 else '#FFE9F3',outline=accent,width=4)
            d.ellipse((x+25,436,x+97,508),fill=accent)
            mid(d,str(i+1),x+61,473,32,WHITE)
            mid(d,label,x+196,553,36,accent)
            mid(d,detail,x+196,619,22)
            if i<2:
                d.line((x+394,550,x+448,550),fill=PURPLE,width=7)
                d.polygon(((x+444,537),(x+462,550),(x+444,563)),fill=PURPLE)
        message=(
            'From real tech headlines to an AI-powered news shortlist.'
            if stage==1 else
            "Our scout will help discover stories for Zeno's Brief!"
            if stage==2 else
            "FIRST MISSION: BUILD THE SCOUT'S BRAIN IN PYTHON"
        )
        d.rounded_rectangle((355,805,1565,894),22,fill='#F4E9FA')
        mid(d,message,960,851,28)
        paste_art(picture,ob,(48,719,300,1055))
        paste_art(picture,ze,(1640,719,1895,1055))
    target.parent.mkdir(parents=True,exist_ok=True)
    picture.convert('RGB').save(target,optimize=True)
    return target

def call(args):
    p=subprocess.run([str(x) for x in args],capture_output=True,text=True)
    if p.returncode:raise RuntimeError(p.stderr[-4000:])
    return p.stdout

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path)
    ap.add_argument('--output',type=Path)
    ap.add_argument('--obscure',type=Path,default=OBSCURE)
    ap.add_argument('--zeno',type=Path,default=ZENO)
    ap.add_argument('--workdir',type=Path,default=ROOT/'media'/'zeno_tech_scout'/'v20_intro_work')
    ap.add_argument('--preview-only',action='store_true')
    a=ap.parse_args()
    images=[make_stage(i,a.obscure,a.zeno,a.workdir/f'intro_stage_{i}.png') for i in range(4)]
    for img in images:print('INTRO:',img,flush=True)
    if a.preview_only:return
    if not a.input or not a.input.is_file():ap.error('Pass an existing V19 --input')
    if not a.output:ap.error('Pass --output')
    if a.input.resolve()==a.output.resolve():ap.error('Output must differ from input')
    v=json.loads(call(['ffprobe','-v','error','-select_streams','v:0',
             '-show_entries','stream=r_frame_rate,width,height','-of','json',a.input]))['streams'][0]
    if v['r_frame_rate']!='30/1' or (v['width'],v['height'])!=(1920,1080):
        raise ValueError('Expected 1080p 30fps V19.')
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-i',a.input]
    for img in images: args+=['-loop','1','-framerate','30','-t','21.066667','-i',img]
    graph='[0:v]fps=30,format=yuv420p[b0]'
    previous=0;last='b0'
    for i,end in enumerate(BEATS):
        curr=f'b{i+1}'
        graph+=f";[{last}][{i+1}:v]overlay=0:0:enable='between(n,{previous},{end-1})':eof_action=pass:format=auto[{curr}]"
        last=curr;previous=end
    graph+=f';[{last}]format=yuv420p[v]'
    a.output.parent.mkdir(parents=True,exist_ok=True)
    args+=['-filter_complex',graph,'-map','[v]','-map','0:a:0',
           '-c:v','libx264','-preset','veryfast','-crf','21','-r','30',
           '-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',a.output]
    call(args)
    print('EXPORT',a.output)
    print('Concept reveal: 00:06.067 (when Zeno replies). Audio unchanged.')
    print('Verify full playback and approved character art before publishing.')

if __name__=='__main__':main()
