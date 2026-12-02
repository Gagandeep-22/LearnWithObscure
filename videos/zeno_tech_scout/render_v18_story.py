#!/usr/bin/env python3
"""Tech Scout V18: source-accurate picture edit + *real* replacement narration.

Required inputs: ORIGINAL full V16 1080p render (not already-trimmed V17),
original 60fps recording, and the 80-cue source map. V18 retains the approved
lavender/white channel visuals and original characters embedded in V16.

First generate missing revised dialogue, resuming under Gemini quotas:
    uv run --env-file .env --with pillow python videos/zeno_tech_scout/render_v18_story.py \
       --input media/zeno_tech_scout/Zeno_Tech_Scout_V16_Review.mp4 \
       --source "$HOME\\Videos\\2026-11-29 18-33-47.mp4" \
       --map videos/zeno_tech_scout/v14_shot_map.csv \
       --output media/zeno_tech_scout/Zeno_Tech_Scout_V18_Review.mp4 \
       --prepare-audio --max-new 6
Repeat the preparation command until no missing clips remain, then omit
--prepare-audio to render; revised audio and picture are re-timed as a unit.
Never add a real Gemini API key to source code or an exported video.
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
import sys
import wave

from PIL import Image, ImageDraw
import render_v17_recut as v17

FPS=30
HZ=48000
SAMPLES_PER_FRAME=HZ//FPS
INTRO=632
OUTRO=1136
SKIP={58,59,60,61,66,67,68,70}
MOVING=[14,15]
ORDER=(list(range(0,14))+list(range(16,25))+MOVING+
       list(range(25,58))+list(range(62,66))+
       [69]+list(range(71,80)))
assert sorted(ORDER)==sorted(set(range(80))-SKIP)

# Actual new spoken lines; speaker, text. Do not merely swap caption text:
# --prepare-audio must generate both approved voice tracks before export.
REPLACEMENTS={
  43:('robot',"We keep the Gemini API key in a local dot-env file. Then our classifier calls Gemini three point eight Flash. Share the model name, never the secret key."),
  51:('robot',"One positive headline is encouraging, but that isn't a test suite. Let's connect our classifier to the real news feed and see how it behaves."),
  52:('student',"It worked once. So, naturally, we ship it to production?"),
  53:('robot',"Nice try. We test real stories first."),
  54:('robot',"First, we import classify article from our AI classifier module into news fetcher. Now the news collector can ask Gemini to judge the headlines it receives."),
  55:('student',"Our headlines get their own code review? That's a very demanding editor."),
  56:('robot',"For each article, we send its title to Gemini and print the relevance decision and reason. We temporarily disable the keyword filter, so even general technology stories get tested."),
  57:('student',"Our scout is basically a very confident intern. I'd like to see the evidence before we give it a promotion."),
  69:('robot',"Now we also store each article's summary from the RSS feed and pass the title and summary together to Gemini. More context, same news scout. Let's rerun it."),
}

# Small, context-specific channel notes replace outdated V16 notes during
# re-ordered scenes. Each label refers to code genuinely visible in the capture.
FOCUS_NOTES={
 43:('GEMINI MODEL','gemini-3.8-flash · API key stays private'),
 46:('AI CLASSIFIER','Boolean relevance + a human-readable reason'),
 54:('IMPORT','from ai_classifier import classify_article'),
 55:('USE','classify_article(article["title"])'),
 56:('RESULT','is_relevant + reason for each news item'),
 57:('REVIEW','Trust the evidence, not just the Boolean'),
 65:('CLASSIFIER UPDATE','Send title + summary to Gemini'),
 69:('RSS UPDATE','Store article["summary"] when fetching'),
}

# Use only genuine source footage, never reconstructed/fake Python source.
# The original function is fully visible at source time 1400s.
STILLS={46:1400.0,54:1502.0,55:1585.0,56:1615.0,57:1630.0,
        65:2010.0,69:2197.0}
# Original source crop rectangles and their capture time; large popup style is
# inherited from creator-approved V17. These crops magnify *actual* pixels.
v17.POPUPS.update({
    54:('Import the classifier', (329,145,900,219),1502.0),
    55:('Pass the headline', (380,198,1055,310),1585.0),
    56:('Relevance and reason', (281,660,1270,833),1630.0),
    69:('RSS includes summary', (395,343,890,425),2197.0),
})
v17.POPUPS.pop(66,None)
v17.POPUPS.pop(67,None)

ROOT=Path(__file__).resolve().parents[2]


def cmd(args: list[str|Path]):
    return v17.run(args)


def audio_module():
    sys.path.insert(0,str(ROOT/'src'))
    from learnwithobscure.scenes import ai_universe_audio as tts
    return tts


def audio_path(directory:Path,idx:int,who:str,line:str,model:str)->Path:
    key=hashlib.sha256(f'{model}|{who}|{line}'.encode('utf-8')).hexdigest()[:20]
    return directory/f'{idx:03d}_{key}.wav'


def clip_paths(directory:Path):
    # Match the configured TTS model without requiring API imports in previews.
    model=os.environ.get('LWO_GEMINI_TTS_MODEL','gemini-3.8-flash-lite-tts')
    return {i:audio_path(directory,i,who,line,model) for i,(who,line) in REPLACEMENTS.items()}


def wav_duration(path:Path)->float:
    with wave.open(str(path),'rb') as f:
        if f.getnframes()==0 or f.getframerate()==0:
            raise ValueError(f'Invalid narration audio: {path}')
        return f.getnframes()/f.getframerate()


def prepare(directory:Path,max_new:int):
    tts=audio_module()
    paths=clip_paths(directory)
    missing=[(i,REPLACEMENTS[i][0],REPLACEMENTS[i][1],path)
             for i,path in paths.items() if not path.is_file() or path.stat().st_size<1000]
    print(f'TTS model: {tts.MODEL}; voice mapping: Obscure=Achird, Zeno=Leda')
    print(f'{len(REPLACEMENTS)} revised lines, {len(missing)} to generate.')
    if not missing:return
    if not os.environ.get('GEMINI_API_KEY'):
        raise RuntimeError('Missing GEMINI_API_KEY: load the private root .env with uv run --env-file .env')
    directory.mkdir(parents=True,exist_ok=True)
    if max_new<1:raise ValueError('--max-new must be at least 1')
    for i,who,line,path in missing[:max_new]:
        print(f'Generating V18 cue {i}: {who}...',flush=True)
        tts.request_audio(line,who,path)
        print(f'  Saved {path.name} ({wav_duration(path):.2f}s)',flush=True)
    print('Rerun --prepare-audio if missing clips remain; cached clips are reused.')


def font(size:int,bold:bool=False):
    # Uses scalable fonts even on Windows (never Pillow's tiny bitmap default).
    candidates=[Path('C:/Windows/Fonts')/x for x in
                (('segoeuib.ttf','arialbd.ttf') if bold else ('segoeui.ttf','arial.ttf'))]
    candidates += [Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')]
    from PIL import ImageFont
    for p in candidates:
        if p.is_file():return ImageFont.truetype(str(p),size)
    raise RuntimeError('Install a scalable font (Segoe UI or DejaVu Sans)')


def draw_fit(d:ImageDraw.ImageDraw,txt:str,xy:tuple[int,int],maxw:int,maxh:int):
    for pts in range(34,18,-1):
        f=font(pts,True);lines=[];now=''
        for w in txt.split():
            trial=(now+' '+w).strip()
            if now and d.textbbox((0,0),trial,font=f)[2]>maxw:
                lines.append(now);now=w
            else:now=trial
        if now:lines.append(now)
        if len(lines)<=3 and len(lines)*(pts+5)<maxh:break
    if len(lines)>3:raise ValueError('Replacement caption will overflow: '+txt[:100])
    y=xy[1]+(maxh-(pts+5)*len(lines))//2
    for j,line in enumerate(lines):
        d.text((xy[0],y+j*(pts+5)),line,font=f,fill='#352044')


def overlay_for(idx:int,source:Path,work:Path)->Path|None:
    """Create transparent patches only for edited scenes; preserve original mascots."""
    path=work/'overlays'/f'{idx:03d}.png'
    if path.is_file() and path.stat().st_size>1000:return path
    if idx not in REPLACEMENTS and idx not in STILLS and idx not in v17.POPUPS and idx not in FOCUS_NOTES:
        return None
    pic=Image.new('RGBA',(1920,1080),(0,0,0,0)); d=ImageDraw.Draw(pic)
    if idx in STILLS:
        t=STILLS[idx]
        src=v17.source_image(source,t,work/'stills'/f'v18_{t:.1f}.png')
        # Match source frame placement of approved V16 screen recorder area.
        shot=src.crop((0,63,1920,1031)).resize((1574,795),Image.Resampling.LANCZOS)
        pic.paste(shot,(173,113))
    if idx in FOCUS_NOTES:
        title,detail=FOCUS_NOTES[idx]
        d=ImageDraw.Draw(pic)
        x0,y0,x1,y1=1209,139,1720,260
        d.rounded_rectangle((x0,y0,x1,y1),18,fill='#FFFFFFF8',
                            outline='#A987C5',width=3)
        d.rounded_rectangle((x0+12,y0+13,x0+215,y0+45),11,fill='#F3E6FA')
        d.text((x0+24,y0+18),title,font=font(20,True),fill='#7B3FA1')
        draw_fit(d,detail,(x0+20,y0+57),x1-x0-38,54)
    if idx in v17.POPUPS:
        po=work/'popups'/f'{idx:03d}.png'
        v17.popup(source,idx,po,work/'stills')
        mag=Image.open(po).convert('RGBA')
        pic.alpha_composite(mag)
    if idx in REPLACEMENTS:
        who,line=REPLACEMENTS[idx]
        d=ImageDraw.Draw(pic)
        # Replace obsolete caption with newly generated spoken words only.
        # Bound all replacement graphics inside center region; no mascot crop.
        d.rounded_rectangle((178,919,1745,1070),19,
                            fill='#FFFFFF',outline='#C4ADE1',width=3)
        accent='#7B3FA1' if who=='student' else '#FF75AC'
        light='#EEE2F6' if who=='student' else '#FFE4F1'
        d.rounded_rectangle((190,934,429,1057),18,fill=light,outline=accent,width=3)
        d.text((308,997),'OBSCURE' if who=='student' else 'ZENO SENSEI',
               font=font(26,True),fill='#352044',anchor='mm')
        draw_fit(d,line,(454,936),1275,122)
    pic.save(path,optimize=True)
    return path


def length_in_frames(idx:int,old_frames:int,paths:dict[int,Path])->int:
    if idx not in REPLACEMENTS:return old_frames
    # Each replacement is spoken at natural pace; we hold the matching picture
    # rather than cutting off speech to fit V10's old fixed cue length.
    return max(30,math.ceil((wav_duration(paths[idx])+.19)*FPS))


def render_scene(idx:int,row:dict[str,str],source:Path,original:Path,output:Path,
                 old_offset:int,target_frames:int,work:Path):
    if output.is_file() and output.stat().st_size>5000:return
    n_old=int(row['n'])
    ov=overlay_for(idx,source,work)
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',f'{old_offset/FPS:.6f}',
          '-i',original]
    # Trim before the following original cue; extend only by freezing this cue.
    # Prevent accidental leakage of later footage into extended narration.
    vf=(f'fps=30,trim=end_frame={n_old},setpts=N/(30*TB),'
        f'tpad=stop_mode=clone:stop_duration={target_frames/FPS+1:.5f},'
        f'trim=end_frame={target_frames},setpts=N/(30*TB)')
    if ov:
        args+=['-loop','1','-framerate','30','-i',ov]
        flt=f'[0:v]{vf}[base];[base][1:v]overlay=0:0:format=auto,format=yuv420p[v]'
        args+=['-filter_complex',flt,'-map','[v]']
    else:
        args+=['-vf',vf,'-map','0:v:0']
    args+=['-frames:v',str(target_frames),'-r','30','-an','-c:v','libx264',
           '-preset','ultrafast','-crf','24','-pix_fmt','yuv420p','-threads','2',
           '-x264-params','keyint=60:min-keyint=60:scenecut=0',output]
    cmd(args)


def original_audio(input_file:Path,work:Path)->bytes:
    wav=work/'original_pcm_48k.wav'
    if not wav.is_file():
        cmd(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',input_file,
             '-vn','-ar',HZ,'-ac','1','-c:a','pcm_s16le',wav])
    with wave.open(str(wav),'rb') as f:
        assert f.getframerate()==HZ and f.getsampwidth()==2 and f.getnchannels()==1
        return f.readframes(f.getnframes())


def build_audio(input_file:Path,rows:list[dict[str,str]],offsets:dict[int,int],
                nframes:dict[int,int],paths:dict[int,Path],work:Path)->Path:
    raw=original_audio(input_file,work)
    target=work/'v18_audio.wav'
    def from_old(frame:int,n:int):
        start=frame*SAMPLES_PER_FRAME*2
        piece=raw[start:start+n*SAMPLES_PER_FRAME*2]
        if len(piece)<n*SAMPLES_PER_FRAME*2:piece+=b'\0'*(n*SAMPLES_PER_FRAME*2-len(piece))
        return piece
    with wave.open(str(target),'wb') as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(HZ)
        out.writeframesraw(from_old(0,INTRO))
        for i in ORDER:
            n=nframes[i]
            if i in REPLACEMENTS:
                pcm=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error',
                   '-i',str(paths[i]),'-ac','1','-ar',str(HZ),'-f','s16le','-acodec','pcm_s16le','-'],
                   stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout
                size=n*SAMPLES_PER_FRAME*2
                out.writeframesraw(pcm[:size].ljust(size,b'\0'))
            else:out.writeframesraw(from_old(offsets[i],int(rows[i]['n'])))
        outro_start=INTRO+sum(int(row['n']) for row in rows)
        out.writeframesraw(from_old(outro_start,OUTRO))
    return target


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,required=True,help='V16 complete 1920x1080 MP4 (NOT V17)')
    ap.add_argument('--source',type=Path,required=True,help='Original 60fps recording')
    ap.add_argument('--map',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--workdir',type=Path)
    ap.add_argument('--prepare-audio',action='store_true')
    ap.add_argument('--max-new',type=int,default=6)
    ap.add_argument('--only',type=int,nargs='*',help='Preview these cue videos, no narration required')
    args=ap.parse_args()
    for f in (args.input,args.source,args.map):
        if not f.is_file():ap.error('Missing: '+str(f))
    rows=list(csv.DictReader(args.map.open(encoding='utf-8-sig',newline='')))
    if len(rows)!=80 or sum(int(r['n']) for r in rows)!=15071:
        raise ValueError('Expected original 80-cue 30fps V16 map, no retiming')
    wd=args.workdir or args.output.parent/'v18_story_work'
    for name in ('overlays','stills','popups','scenes','narration'):(wd/name).mkdir(parents=True,exist_ok=True)
    audiodir=wd/'narration'; paths=clip_paths(audiodir)
    if args.prepare_audio:
        prepare(audiodir,args.max_new);return
    # Need only a representative scene preview? Avoid wasting paid TTS requests.
    if args.only:
        frames={i:int(rows[i]['n']) for i in range(80)}
    else:
        missing=[i for i,p in paths.items() if not p.is_file() or p.stat().st_size<1000]
        if missing:
            raise RuntimeError(f'Need voice clips {missing}. Run --prepare-audio first. '
                               'No new captions or synthetic speech will be faked.')
        frames={i:length_in_frames(i,int(r['n']),paths) for i,r in enumerate(rows)}
    offsets={};old=INTRO
    for i,row in enumerate(rows):offsets[i]=old;old+=int(row['n'])
    if not args.only:
        info=v17.ffprobe(args.input)
        video=next((x for x in info['streams'] if x.get('codec_type')=='video'),None)
        if video is None or (video.get('width'),video.get('height'))!=(1920,1080):
            raise ValueError('Expected the original 1920x1080 V16 review video')
        if int(video.get('nb_read_frames') or video.get('nb_frames') or 0)!=16839:
            raise ValueError('Expected exact original V16 frame count 16839')
    indices=args.only if args.only else ORDER
    for i in indices:
        if i not in range(80):ap.error(f'Invalid scene {i}')
        outfile=wd/'scenes'/f'{i:03d}.mp4'
        render_scene(i,rows[i],args.source,args.input,outfile,offsets[i],frames[i],wd)
        print('RENDERED',i,'of 80',flush=True)
    if args.only:
        print('PREVIEW: ',wd/'scenes');return
    # Rebuild opening/outro from untrimmed V16, preserve canonical characters.
    bookends=[]
    for label,start,num in [('intro',0,INTRO),('outro',old,OUTRO)]:
        p=wd/f'{label}.mp4'
        if not p.is_file():
            cmd(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',f'{start/FPS:.6f}',
                 '-i',args.input,'-vf',f'fps=30,trim=end_frame={num},setpts=N/(30*TB)',
                 '-frames:v',str(num),'-an','-c:v','libx264','-preset','ultrafast',
                 '-crf','24','-r','30','-pix_fmt','yuv420p',p])
        bookends.append(p)
    seq=[bookends[0]]+[wd/'scenes'/f'{i:03d}.mp4' for i in ORDER]+[bookends[1]]
    manifest=wd/'concat.txt'
    manifest.write_text(''.join("file '"+str(q.resolve()).replace("'","'\\''")+"'\n" for q in seq),encoding='utf8')
    combined_audio=build_audio(args.input,rows,offsets,frames,paths,wd)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    cmd(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0',
         '-i',manifest,'-i',combined_audio,'-map','0:v:0','-map','1:a:0','-c:v','copy',
         '-bsf:v','setts=pts=N*512:dts=N*512:duration=512','-c:a','aac',
         '-b:a','192k','-movflags','+faststart',args.output])
    total=INTRO+sum(frames[i] for i in ORDER)+OUTRO
    print('EXPORT:',args.output,'FRAME COUNT:',total,'DURATION:',total/FPS,'seconds')
    print('Removed bug cues 66–68 and obsolete retail joke; regenerated voices:',sorted(REPLACEMENTS))
    # Don't silently declare publication-ready: final human watch is required.

if __name__=='__main__':main()