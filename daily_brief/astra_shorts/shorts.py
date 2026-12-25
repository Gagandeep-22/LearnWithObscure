# /// script
# dependencies = ["numpy", "scipy", "pillow>=10"]
# ///
"""Reframe the existing Astra episode into five Shorts with one shared spoken outro."""
from pathlib import Path
from argparse import ArgumentParser
from functools import lru_cache
from math import ceil
from bisect import bisect_right
import hashlib, importlib.util, json, os, re, subprocess as sp
from tempfile import TemporaryDirectory
from math import sin, pi, gcd
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from scipy.ndimage import binary_fill_holes, binary_closing, gaussian_filter, maximum_filter
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
W,H=1080,1920
FPS=12
SAMPLE_RATE=48000
CTA_TEXT="Want to see what else people have created with GPT-6.3 Astra? Check out the full video on our YouTube channel!"
INK='#24143f'; PURPLE='#7142b6'; LAV='#e5d8fa'; WHITE='#fffaff'
X=49; CW=904; CX=X+CW//2
STORIES=[
 dict(name='01_Astra_Lost_Building', hook=['AI helped recreate','a lost landmark in 3D.'], keys=['plans','hall'], first=1, context='SUTRO BATHS'),
 dict(name='02_Astra_Tennis_Challenge', hook=['In or out?','Can AI tell?'], keys=['court','sound','path'], first=0, context='VIDEO + AUDIO'),
 dict(name='03_Astra_Blink_and_Miss_It',hook=['Did you catch','that tiny detail?'],keys=['label'],first=0,context='VIDEO PERCEPTION'),
 dict(name='04_Astra_Unexpected_Video',hook=['The AI made','a video on its own?'],keys=['inspect'],first=0,context='ENGINEERING REVIEW'),
 dict(name='05_Astra_Persistent_Mode',hook=['More time.','Better AI results?'],keys=['score'],first=0,context='PERSISTENT MODE'),
]

def ff(*args):return ['ffmpeg','-loglevel','error','-y',*map(str,args)]
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,duration,nb_frames','-of','json',str(p)]))['streams'][0]

def final_timing(src,project):
    # Match the final renderer's voice hashing and silence trim using existing
    # WAVs only. No regeneration, credentials, network requests or API quota.
    p=project/'narration.py'
    if not p.exists():raise SystemExit(f'Cannot find {p}. Set --project to the original Astra repository.')
    spec=importlib.util.spec_from_file_location('original_narration',p)
    n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
    text=(project/'dialogue.txt').read_text(encoding='utf-8')
    if text.splitlines()!= (ROOT/'dialogue.txt').read_text(encoding='utf-8').splitlines():raise SystemExit('Dialogue differs from the episode used for these Shorts.')
    scenes={}; f=0
    for row in text.splitlines():
        if row.startswith('#'):
            if scenes: scene['stop']=f/12
            k,title,s= row[1:].split('|')
            scene=scenes[k]={'title':title,'source':s,'start':f/12,'lines':[]}
            f+=5
        elif row:
            who,line=row.split(' ',1);voice=n.VOICES[who]
            direction=n.DIRECTIONS.get(line,'Ask naturally.' if line.endswith('?') else 'Speak to your co-host.')
            spoken=line.replace('6.3 Astra','six point three Astra').replace('Three.js','Three jay ess')
            body=json.dumps(n.script(voice,spoken,direction),sort_keys=True).encode()
            path=project/'voices'/(hashlib.sha256(body).hexdigest()[:24]+'.wav')
            if not path.exists():raise SystemExit(f'Missing saved Gemini take {path.name}. Keep the voices folder beside the finished episode.')
            sr,v=wavfile.read(path);v=v.astype(float)
            nz=np.flatnonzero(abs(v)>max(60,abs(v).max()*.009))
            if not len(nz):raise SystemExit(f'Invalid voice file: {path}')
            samples=ceil((min(len(v),nz[-1]+1800)-max(0,nz[0]-1200))*48000/sr)
            dur=ceil(samples/4000)
            scene['lines'].append({'at':f/12,'end':(f+dur)/12,'speaker':who,'text':line})
            f+=dur+4
    scene['stop']=f/12
    opening=round((float(probe(src)['duration'])-(f+96)/12)*24)/24
    if not 8<opening<90:raise SystemExit(f'The video and cached takes do not match (opening duration {opening:.2f}s).')
    for scene in scenes.values():
        for key in ('start','stop'):scene[key]+=opening
        for l in scene['lines']:
            for key in ('at','end'):l[key]+=opening
    return scenes

@lru_cache(None)
def font(sz,kind='SpaceGrotesk_700Bold'):
    return ImageFont.truetype(str(ROOT/'fonts'/f'{kind}.ttf'),sz)

def txt(d,x,y,s,sz,color=INK,anchor='lm',kind='SpaceGrotesk_700Bold'):
    d.text((x,y),s,font=font(sz,kind),fill=color,anchor=anchor)
def pill(d,box,fill,r=24,outline=None,width=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)
def wrap(s,width,sz,kind='Manrope_700Bold'):
    lines=[''];f=font(sz,kind)
    for word in s.split():
        v=(lines[-1]+' '+word).strip()
        if lines[-1] and f.getlength(v)>width:lines.append(word)
        else:lines[-1]=v
    return lines

def background():
    y=np.arange(H)[:,None,None]/H
    a=np.array([251,248,255]);b=np.array([226,213,249])
    im=Image.fromarray(np.uint8(np.broadcast_to(a+(b-a)*y,(H,W,3))).copy())
    d=ImageDraw.Draw(im)
    d.ellipse((810,-425,1490,325),fill='#ebdffa')
    d.ellipse((-520,1450,520,2410),fill='#d9c8f3')
    d.line((X,100,X+CW,100),fill='#d5c3ee',width=2)
    return im
BASE=background()

def source_bg(w,h):
    # Original episode background. Recover silhouettes and shadows without
    # scaling the landscape caption card or losing their speaking animation.
    sc=h/720
    im=Image.new('RGB',(1,h));im.putdata([tuple(round(i+(j-i)*y/h) for i,j in zip((250,248,255),(229,219,248))) for y in range(h)])
    im=im.resize((w,h));d=ImageDraw.Draw(im)
    def oval(x,y,a,b,c):d.ellipse(tuple(round(v*sc) for v in (x-a,y-b,x+a,y+b)),fill=c)
    oval(1160,54,240,234,'#eee7fc');oval(280,710,600,172,'#dfd2f1')
    for i in range(25):oval(39+i%5*16,138+i//5*16,2,2,'#bda5df')
    return im

def region(box,w,h):return tuple(round(v*(w/1280 if i%2==0 else h/720)) for i,v in enumerate(box))

def actor_crop(im,bg,box,ww):
    # Keep interior whites and softer edges as well as the dark outline.
    r=region(box,*im.size);rgb=np.asarray(im.crop(r));ref=np.asarray(bg.crop(r))
    diff=np.max(abs(rgb.astype(np.int16)-ref.astype(np.int16)),axis=2)
    solid=binary_fill_holes(binary_closing(diff>28,iterations=2))
    alpha=np.maximum(np.clip((diff-8)/25,0,1),solid*.99)
    alpha=gaussian_filter(alpha,.5)
    out=Image.fromarray(rgb).convert('RGBA');out.putalpha(Image.fromarray(np.uint8(alpha*255)))
    return out.resize((ww,round(ww*out.height/out.width)),Image.Resampling.LANCZOS)

def title_base(story):
    im=BASE.copy();d=ImageDraw.Draw(im)
    txt(d,X,61,'LEARN WITH OBSCURE',29,PURPLE)
    txt(d,X+CW,61,'GPT-6.3 ASTRA',25,PURPLE,'rm')
    pill(d,(X,130,X+font(27).getlength(story['context'])+37,180),'#ddcaf9',25)
    txt(d,X+18,155,story['context'],27,PURPLE)
    for i,s in enumerate(story['hook']):
        sz=min(79,int(79*CW/max(font(79).getlength(s),CW)))
        txt(d,X,236+87*i,s,sz,INK)
    return im

def caption_parts(line):
    # Break long sentences into concise phrases while preserving every word.
    words=line['text'].split()
    if len(words)<=12:return [line['text']]
    parts=[];chunk=[]
    for i,w in enumerate(words):
        chunk.append(w)
        if len(chunk)>=12 or (len(chunk)>=6 and re.search(r'[,.?!;:]$',w) and len(words)-i-1>=4):
            parts.append(' '.join(chunk));chunk=[]
    if chunk:
        if len(chunk)<=3 and parts:parts[-1]+=' '+' '.join(chunk)
        else:parts.append(' '.join(chunk))
    return parts

def caption(line,t):
    parts=caption_parts(line);lengths=[len(p.split()) for p in parts]
    u=max(0,min(.9999,(t-line['at'])/max(.01,line['end']-line['at'])))
    pos=u*sum(lengths);n=0
    for part,nwords in zip(parts,lengths):
        n+=nwords
        if pos<n:return part
    return parts[-1]

def portrait(im,bg,scene,line,t,base,elapsed,duration):
    out=base.copy();d=ImageDraw.Draw(out)
    # Preserve the whole illustrated replay at its original aspect ratio.
    art=im.crop(region((230,131,1050,491),*im.size)).resize((CW,397),Image.Resampling.LANCZOS)
    pill(d,(X-3,402,X+CW+3,807),'#baa2df',29)
    out.paste(art,(X,405))
    d=ImageDraw.Draw(out)
    # Source and illustration note sit just under the clip.
    title=scene['source'].replace('  /  ',' · ')
    rr=wrap(title,CW-22,26,'SpaceGrotesk_400Regular')
    if len(rr)>2:rr=wrap(title,CW-22,23,'SpaceGrotesk_400Regular')
    for i,r in enumerate(rr):txt(d,CX,837+i*28,r,25,PURPLE,'mm','SpaceGrotesk_400Regular')
    # In both shots the hosts move in sync with the original dialogue.
    for who,box,ww,cx in [('O',(0,258,227,516),378,265),('Z',(1052,258,1280,516),362,743)]:
        actor=actor_crop(im,bg,box,ww);ay=895 if who=='O' else 905
        if line['speaker']==who:
            d.ellipse((cx-193,ay-10,cx+193,ay+385),fill='#e0d1fa')
        out.paste(actor,(cx-ww//2,ay),actor)
        label='Obscure' if who=='O' else 'Zeno Sensei'
        d=ImageDraw.Draw(out)
        txt(d,cx,1323,label,25,PURPLE,'mm')
    txt(d,X,1379,'NOW SPEAKING',22,PURPLE)
    speaker='Obscure' if line['speaker']=='O' else 'Zeno Sensei'
    pill(d,(X+212,1353,X+212+font(24).getlength(speaker)+35,1405),PURPLE,25)
    txt(d,X+229,1379,speaker,24,WHITE)
    # Responsive large captions. No landscape captions occupy the phone UI.
    text=caption(line,t);sz=54
    rows=wrap(text,CW-36,sz)
    while len(rows)>3:sz-=2;rows=wrap(text,CW-36,sz)
    for i,r in enumerate(rows):txt(d,X+2,1452+i*(sz+13),r,sz,INK,kind='Manrope_700Bold')
    d.line((X,1690,X+CW,1690),fill='#d1c0ec',width=5)
    d.line((X,1690,X+CW*min(1,elapsed/duration),1690),fill=PURPLE,width=5)
    return out

@lru_cache(8)
def cta_zeno(level):
    im=Image.open(ROOT/'zeno84.webp').convert('RGBA')
    # Replace just the luminous mouth; preserve the original 3D render.
    bounds=(438,416,522,464)
    a=np.array(im.crop(bounds))
    mask=maximum_filter((a[:,:,0]>125)&(a[:,:,0]>a[:,:,1]*1.25),size=5)
    a[mask,:3]=[47,35,67]
    im.paste(Image.fromarray(a),bounds)
    pen=ImageDraw.Draw(im)
    if level==0:
        points=[(480+i,round(433+8*(1-(i/24)**2))) for i in range(-24,25)]
        pen.line(points,fill='#ff54cf',width=8,joint='curve')
    else:
        w=[0,22,28,27,35][level];h=[0,12,19,29,36][level]
        y=431-h//3
        pen.ellipse((480-w,y,480+w,y+h),fill='#ff54cf')
        if level>=3:pen.ellipse((461,y+h-11,499,y+h-3),fill='#ffb0e7')
    return im.resize((414,414),Image.Resampling.LANCZOS)

@lru_cache(1)
def cta_obscure():
    return Image.open(ROOT/'student46.webp').convert('RGBA').resize((454,454),Image.Resampling.LANCZOS)

def card(level=0,t=0):

    out=BASE.copy();d=ImageDraw.Draw(out)
    txt(d,CX,202,'LEARN WITH OBSCURE',36,PURPLE,'mm')
    txt(d,CX,302,'See what else people',56,INK,'mm')
    txt(d,CX,374,'have created with',56,INK,'mm')
    txt(d,CX,453,'GPT-6.3 Astra',68,PURPLE,'mm')
    pill(d,(X+24,537,X+CW-24,1048),'#ebe0fa',48)
    o=cta_obscure()
    out.paste(o,(314-o.width//2,562),o)
    a=cta_zeno(level)
    out.paste(a,(735-a.width//2,562+round(7*sin(t*2*pi/1.65))),a)
    d=ImageDraw.Draw(out)
    pill(d,(635,981,835,1021),PURPLE,20)
    txt(d,735,1001,'Zeno Sensei',24,WHITE,'mm')
    txt(d,CX,1126,'Check out the full episode',44,INK,'mm',kind='Manrope_700Bold')
    pill(d,(X+14,1206,X+CW-14,1342),PURPLE,47)
    d.polygon([(X+52,1247),(X+52,1302),(X+96,1274)],fill=WHITE)
    txt(d,CX+25,1274,'WATCH THE FULL VIDEO',44,WHITE,'mm')
    txt(d,CX,1434,'On our YouTube channel',37,PURPLE,'mm')
    return out
def make_outro(folder,project,use_gemini,wav_override=None):
    raw=folder/'cta_raw.wav'
    if wav_override:
        raw=wav_override.resolve()
    elif use_gemini:
        spec=importlib.util.spec_from_file_location('original_narration',project/'narration.py')
        n=importlib.util.module_from_spec(spec);spec.loader.exec_module(n)
        cwd=Path.cwd()
        try:
            os.chdir(project)
            # One newly voiced sentence, cached by the original Astra voice
            # engine. Subsequent builds and all five Shorts reuse it.
            raw=n.take(n.VOICES['Z'],CTA_TEXT).resolve()
        finally:os.chdir(cwd)
    else:
        from local_voice import flite, windows_voice
        line=folder/'cta.txt';line.write_text(CTA_TEXT.replace('GPT-6.3 Astra','G P T six point three Astra'),encoding='utf8')
        if flite:
            sp.run(ff('-f','lavfi','-i',f'flite=textfile=cta.txt:voice=slt','-af','atempo=1.045',raw),cwd=folder,check=True)
        else:windows_voice('Z',line,raw)
    sr,data=wavfile.read(raw)
    v=data.astype(float)
    if v.ndim>1:v=v.mean(axis=1)
    peak=np.max(abs(v))
    if peak==0:raise ValueError('Empty outro WAV')
    active=np.flatnonzero(abs(v)>peak*.012)
    v=v[max(0,active[0]-round(sr*.06)):min(len(v),active[-1]+round(sr*.09))]
    g=gcd(SAMPLE_RATE,sr);v=resample_poly(v,SAMPLE_RATE//g,sr//g);v*=.78/max(abs(v))
    v=np.concatenate([np.zeros(round(.13*SAMPLE_RATE)),v,np.zeros(round(.43*SAMPLE_RATE))])
    frame_samples=SAMPLE_RATE//FPS
    v=np.pad(v,(0,(-len(v))%frame_samples))
    path=folder/'outro.wav'
    wavfile.write(path,SAMPLE_RATE,np.int16(np.clip(v,-1,1)*32767))
    loud=np.sqrt(np.mean(v.reshape(-1,frame_samples)**2,axis=1))
    scale=max(.025,np.percentile(loud,90))
    levels=np.searchsorted([.10,.33,.62,.90],loud/scale)
    return path,levels

def render_story(src,scenes,story,dest,outro):
    ks=story['keys'];first=scenes[ks[0]]['lines'][story['first']]
    start=round((first['at']-.13)*FPS)/FPS
    stop=round(scenes[ks[-1]]['stop']*FPS)/FPS
    dur=stop-start;n=round(dur*FPS);cta,levels=outro;post=len(levels)
    meta=probe(src);iw=min(1920,int(meta['width']));ih=round(iw*int(meta['height'])/int(meta['width']))
    s_bg=source_bg(iw,ih);base=title_base(story)
    # Decode source frames and audio separately. The original sound is kept.
    dec=sp.Popen(ff('-ss',f'{start:.6f}','-i',src,'-an','-vf',f'fps={FPS},scale={iw}:{ih}:flags=lanczos','-frames:v',n,'-f','rawvideo','-pix_fmt','rgb24','-'),stdout=sp.PIPE)
    out=dest/(story['name']+'.mp4');temp=out.with_suffix('.partial.mp4')
    # Lock the original segment and the spoken CTA to frame-aligned audio
    # lengths. No overlap with the last narration line.
    audiofilter=(f'[1:a:0]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono,'
                 f'apad,atrim=duration={dur:.6f},asetpts=PTS-STARTPTS,'
                 f'afade=t=out:st={max(0,dur-.15):.6f}:d=0.15[body];'
                 f'[2:a:0]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono,'
                 f'atrim=duration={post/FPS:.6f},asetpts=PTS-STARTPTS[end];'
                 '[body][end]concat=n=2:v=0:a=1[a]')
    enc=sp.Popen(ff('-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',FPS,'-i','-','-ss',f'{start:.6f}','-t',f'{dur:.6f}','-i',src,'-i',cta,'-filter_complex',audiofilter,'-map','0:v','-map','[a]','-vf','fps=24,format=yuv420p','-t',f'{(n+post)/FPS:.6f}','-c:v','libx264','-threads','4','-preset','veryfast','-crf','18','-c:a','aac','-b:a','160k','-movflags','+faststart',temp),stdin=sp.PIPE)
    fsize=iw*ih*3;last=None;starts=[scenes[k]['start'] for k in ks]
    try:
        for i in range(n):
            data=dec.stdout.read(fsize)
            if len(data)==fsize:last=Image.frombytes('RGB',(iw,ih),data)
            if last is None:raise RuntimeError('Video frame missing')
            t=start+i/FPS
            s=scenes[ks[max(0,bisect_right(starts,t+1e-5)-1)]]
            lines=s['lines'];line=lines[max(0,bisect_right([l['at'] for l in lines],t+1e-5)-1)]
            enc.stdin.write(portrait(last,s_bg,s,line,t,base,i/FPS,dur).tobytes())
        for i,level in enumerate(levels):enc.stdin.write(card(int(level),i/FPS).tobytes())
    finally:
        enc.stdin.close();dec.stdout.close()
    if dec.wait()!=0 or enc.wait()!=0:raise RuntimeError('FFmpeg failed')
    temp.replace(out)
    print(f'{out.name}: {(n+post)/FPS:.2f} s',flush=True)

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--project',type=Path,help='Folder of original Astra project, including voices for final video')
    p.add_argument('--output',type=Path,default=ROOT/'exports')
    p.add_argument('--timings',type=Path,help='Optional matching scene timing JSON')
    p.add_argument('--only',type=int,choices=range(1,6))
    p.add_argument('--cta-wav',type=Path,help='Optional prerecorded outro WAV, bypassing TTS')
    p.add_argument('--offline-cta',action='store_true',help='Use free speech for outro even on a final source')
    a=p.parse_args();src=a.source.resolve();a.output.mkdir(parents=True,exist_ok=True)
    final='final' in src.name.lower();project=(a.project or src.parent).resolve()
    if a.timings:scenes=json.loads(a.timings.read_text(encoding='utf8'))
    elif final:scenes=final_timing(src,project)
    else:
        if abs(float(probe(src)['duration'])-515.25)>.16:raise SystemExit('This is not the 515.25-second Astra v7 preview. Use the matching final video or pass --timings.')
        scenes=json.loads((ROOT/'preview_timing.json').read_text(encoding='utf8'))
    with TemporaryDirectory(prefix='astra-shorts-') as folder:
        outro=make_outro(Path(folder),project,final and not a.offline_cta,a.cta_wav)
        print(f'Outro: {len(outro[1])/FPS:.2f} s; shared across all Shorts',flush=True)
        for i,story in enumerate(STORIES,1):
            if a.only and i!=a.only:continue
            render_story(src,scenes,story,a.output,outro)
if __name__=='__main__':main()
