#!/usr/bin/env python3
"""Zeno Tech Scout V14 picture edit. Source footage, canonical PNGs, existing dialogue.

Inputs are source and narration-master MP4. For the final release, replace temporary
narration using V14 dialogue revision notes before publishing.
No generated images or copyrighted media are committed to the repo.

python render_v14.py --source original.mp4 --reference v10_narration.mp4 \
  --map v14_shot_map.csv --obscure assets/characters/student_chibi.png \
  --zeno assets/characters/robot_mentor.png --output v14_review.mp4 --workers 2
"""
from pathlib import Path
import argparse, csv, concurrent.futures, subprocess, os, math, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W,H,FPS=1920,1080,30
INK='#F8F6FD'; MUTED='#C3B9D9'; BG='#101120'; WHITE='#FFFFFF'
PURPLE='#9870F5'; DEEP_PURPLE='#7B3FA1'; ZENO_PINK='#FF75AC'; DUSK='#252038'
SCREEN=(145,100,1775,920); CW=SCREEN[2]-SCREEN[0]; CH=SCREEN[3]-SCREEN[1]
SCRIPTDIR=Path(__file__).parent
BASE=Path('/mnt/data/techscout')

def ff(cmd):
 p=subprocess.run([str(v) for v in cmd],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 if p.returncode:
  raise RuntimeError('FFmpeg error: '+p.stderr.decode(errors='replace')[-2800:])

def font(s,bold=False):
 for x in [f'/usr/share/fonts/truetype/lato/Lato-{"Bold" if bold else "Regular"}.ttf',
           f'/usr/share/fonts/truetype/open-sans/OpenSans-{"Bold" if bold else "Regular"}.ttf',
           f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if bold else ""}.ttf']:
  if os.path.exists(x):return ImageFont.truetype(x,s)
 return ImageFont.load_default()

def txtbox(d,txt,x,y,width,high,size=31,maxlines=4,bold=True,color=INK,space=6):
 for pt in range(size,16,-1):
  f=font(pt,bold); lines=[];line=''
  for word in txt.split():
   test=(line+' '+word).strip()
   if line and d.textbbox((0,0),test,font=f)[2]>width:
    lines.append(line);line=word
   else:line=test
  if line:lines.append(line)
  if len(lines)<=maxlines and len(lines)*(pt+space)<=high:break
 for j,line in enumerate(lines[:maxlines]):d.text((x,y+j*(pt+space)),line,font=f,fill=color)
 return lines

def make_base():
 # Night-mode gradient, tiny bokeh texture, clean linework.
 image=Image.new('RGBA',(W,H),BG)
 pix=image.load()
 for y in range(H):
  fac=y/H
  for x in range(W):
   glow=max(0,1-abs(x/W-.53)*2)*max(0,1-fac)
   pix[x,y]=(int(14+12*fac+8*glow),int(14+6*fac+2*glow),int(26+19*fac+12*glow),255)
 d=ImageDraw.Draw(image)
 # brand line above screen and one cinematic mark
 d.rounded_rectangle((145,18,1775,87),14,fill='#1D1B2D',outline='#4D3B6A',width=2)
 d.rounded_rectangle((165,39,203,66),8,fill=DEEP_PURPLE)
 d.text((176,42),'L',font=font(20,True),fill=WHITE)
 d.text((217,36),'LEARN WITH OBSCURE',font=font(26,True),fill=INK)
 d.text((1178,40),'ZENO TECH SCOUT',font=font(22,True),fill=MUTED)
 d.rounded_rectangle((1556,37,1750,67),10,fill='#32253F')
 d.text((1590,42),'PART 01',font=font(20,True),fill='#FFB5D3')
 d.rounded_rectangle((140,95,1780,925),20,fill='#201D2D',outline='#61458B',width=3)
 d.rounded_rectangle((153,932,1767,1072),24,fill='#1F1C30',outline='#524268',width=2)
 return image

BASE_BG=make_base()

def sized_sprite(src,maxw,maxh):
 im=src.convert('RGBA')
 bbox=im.getchannel('A').getbbox()
 if bbox:im=im.crop(bbox)
 im.thumbnail((maxw,maxh),Image.Resampling.LANCZOS)
 return im

def paste_sprite(pic,src,x,y,maxw=134,maxh=237):
 sprite=sized_sprite(src,maxw,maxh)
 pic.alpha_composite(sprite,(x+(maxw-sprite.width)//2,y+maxh-sprite.height))

def info(cue):
 i=int(cue['i'])
 if i<=1:return ('SETUP','PYTHON + uv','Check versions; install uv using winget if needed')
 if i<=10:return ('PROJECT','DEPENDENCIES','uv init  /  uv add  /  uv run')
 if i<=15:return ('RSS','REQUEST SAFETY','httpx.get + timeout + raise_for_status')
 if 18<=i<=21:return ('DATA MODEL','ARTICLE RECORD','title  •  link  •  published  •  source')
 if 22<=i<=25:return ('MULTI-FEED','REUSABLE FUNCTION','fetch_news(feed_url, source_name)')
 if 26<=i<=29:return ('DEDUPLICATE','ONE URL, ONE ENTRY','seen_links = set() → keep unique article links')
 if 30<=i<=34:return ('DATE HANDLING','SORTABLE UTC TIME','calendar.timegm(entry.published_parsed)')
 if 35<=i<=37:return ('NEWEST FIRST','SORT DESCENDING','published_timestamp  |  reverse=True')
 if 38<=i<=41:return ('PRE-FILTER','KEYWORD SHORTLIST','Save API calls, but expect missed headlines')
 if 42<=i<=45:return ('CREDENTIALS','ENVIRONMENT FILE','.env is local  •  keep Gemini API keys private')
 if 46<=i<=53:return ('GEMINI','STRUCTURED OUTPUT','is_relevant: bool  +  reason: text')
 if 54<=i<=57:return ('WHY CONTEXT MATTERS','NOT JUST AI NAMES','Headline + summary matter; filter is off in this test')
 if 58<=i<=61:return ('REAL NON-AI RESULT','BLACK FRIDAY DEALS','Actual retail headline in the RSS output—not AI news')
 if 62<=i<=64:return ('BEFORE THE FIX','HEADLINE ONLY','OpenAI–Apple story → Relevant: False')
 if i==65:return ('FIX #1','INCLUDE THE SUMMARY','Gemini prompt ← title + article summary')
 if i==66:return ('BUG FOUND','MISSING SUMMARY','KeyError: summary — article did not store the field')
 if i in (67,68):return ('FIX #2','SAFE FIELD ACCESS','article.get("summary", "") + capture RSS summary')
 if i in (69,70):return ('FINAL SHORTLIST','RELEVANT NEWS FIRST','More candidates, keyword shortlist, then Gemini')
 if 71<=i<=75:return ('RE-RUN','CONTEXTUAL CLASSIFICATION','Multi-source → unique → recent → title + summary')
 if 76<=i:return ('AFTER THE FIX','LAW SUIT RECONSIDERED','OpenAI–Apple now appears among 3 shortlisted results')
 return ('DEMO','BUILDING AN AGENT','Watch the code and terminal output')

def note_overlay(pic,row):
 i=int(row['i']);section,title,note=info(row)
 d=ImageDraw.Draw(pic)
 # One small glass annotation near the unused Copilot panel, NOT a classroom sidebar.
 x0,y0,x1,y1=1360,136,1760,261
 d.rounded_rectangle((x0+4,y0+5,x1+4,y1+5),18,fill='#0000006B')
 d.rounded_rectangle((x0,y0,x1,y1),18,fill='#201B31EE',outline='#8D6BCC',width=2)
 d.rounded_rectangle((x0+13,y0+13,x0+105,y0+38),9,fill='#392650')
 d.text((x0+24,y0+18),section,font=font(13,True),fill='#E7D3FA')
 d.text((x0+14,y0+49),title,font=font(23,True),fill=WHITE)
 txtbox(d,note,x0+14,y0+83,x1-x0-25,34,size=17,maxlines=2,bold=False,color='#DDD4EA',space=3)
 # Tiny second strip indicating what exact evidence user sees.
 if i in (58,59,60,61):
  d.rounded_rectangle((1123,771,1760,866),14,fill='#161524EE',outline=ZENO_PINK,width=2)
  d.text((1141,784),'ACTUAL FEED EXAMPLE — REJECT',font=font(17,True),fill='#FFB8D6')
  d.text((1141,815),'“Almost every great Black Friday deal is still available”',font=font(18,True),fill=WHITE)
 if i in (54,55,56,57):
  d.rounded_rectangle((1200,765,1760,859),14,fill='#161524EE',outline=PURPLE,width=2)
  d.text((1217,780),'TEMPORARY TEST CONFIGURATION',font=font(17,True),fill='#C9B7FF')
  d.text((1217,813),'Keyword filter commented out → inspect raw headlines',font=font(18),fill=WHITE)
 if i in (62,63,64):
  d.rounded_rectangle((1220,771,1760,854),14,fill='#161524EE',outline='#FF8DB9',width=2)
  d.text((1238,782),'TITLE ONLY',font=font(17,True),fill='#FFB9D5')
  d.text((1238,810),'Relevant: False  •  missing legal context',font=font(19,True),fill=WHITE)
 if i in (65,66,67,68,76,77):
  d.rounded_rectangle((1170,770,1760,861),14,fill='#161524EE',outline='#B699FF',width=2)
  d.text((1188,780),'TITLE + SUMMARY → BETTER CONTEXT',font=font(18,True),fill='#D6CBFF')
  line='Read RSS summary; use .get() fallback' if i<=68 else 'Lawsuit reconsidered → in the final shortlist'
  d.text((1188,814),line,font=font(19),fill=WHITE)

def card(row,ob,ze,dest):
 idx=int(row['i']);narr=row['narration'];speaker,_,dialogue=narr.partition(':')
 is_ob=speaker.strip().lower()=='obscure'; accent=PURPLE if is_ob else ZENO_PINK
 pic=BASE_BG.copy(); d=ImageDraw.Draw(pic)
 d.rectangle((SCREEN[0],SCREEN[1],SCREEN[2],SCREEN[3]),fill=(0,0,0,0))
 # The full original explorer is shown; only status bars at screen extremities are trimmed.
 note_overlay(pic,row)
 d=ImageDraw.Draw(pic)
 # Active speaker arrow and compact lower-third with intentional breathing room.
 d.rounded_rectangle((184,948,430,1051),17,fill='#2B2343' if is_ob else '#42233E',outline=accent,width=3)
 d.text((307,993),'OBSCURE' if is_ob else 'ZENO SENSEI',font=font(23,True),fill=WHITE,anchor='mm')
 txtbox(d,dialogue.strip(),453,953,1282,103,size=33,maxlines=3,bold=True,color=INK,space=6)
 # FULL canonical character PNGs; transparent, NOT photo crops.
 paste_sprite(pic,ob,6,814,maxw=134,maxh=225)
 paste_sprite(pic,ze,1781,814,maxw=132,maxh=225)
 d=ImageDraw.Draw(pic)
 d.line((165,83,1739,83),fill=accent,width=3)
 pic.convert('RGB').save(dest,quality=95) if str(dest).lower().endswith('.jpg') else pic.save(dest,optimize=True)

def frame_with_full_pic(title,subtitle,ob,ze,extra=None):
 pic=make_base();d=ImageDraw.Draw(pic)
 d.rounded_rectangle((250,135,1669,880),32,fill='#191529',outline='#6A4B9A',width=3)
 d.rounded_rectangle((300,175,1619,260),20,fill='#2B2143')
 d.text((959,214),'ZENŌ TECH SCOUT  /  LEARN WITH OBSCURE',font=font(29,True),fill='#CDB8FE',anchor='mm')
 txtbox(d,title,385,306,1175,164,size=58,maxlines=2,bold=True,color=WHITE)
 d.rounded_rectangle((379,531,1548,630),22,fill='#3A2758')
 txtbox(d,subtitle,413,545,1100,65,size=32,maxlines=2,bold=False,color='#F1DAFD')
 if extra:
  for j,point in enumerate(extra[:3]):
   x=395+j*382
   d.rounded_rectangle((x,710,x+362,768),17,fill='#342947',outline='#A17BE2',width=2)
   d.text((x+181,738),point,font=font(22,True),fill=WHITE,anchor='mm')
 paste_sprite(pic,ob,20,762,maxw=184,maxh=276)
 paste_sprite(pic,ze,1724,762,maxw=173,maxh=276)
 return pic

def render_bookend(a,kind,ob,ze,n):
 path=a/f'{kind}.mp4';
 if path.exists() and path.stat().st_size>5000:return path
 base=a/'cards'; base.mkdir(parents=True,exist_ok=True)
 if kind=='intro':
  chunks=[(0,176,'WE’RE BUILDING AN AI NEWS SCOUT','From real RSS headlines to a smart AI shortlist', ['PYTHON','RSS','GEMINI']),
          (176,405,'MEET ZENO TECH SCOUT','Discover, classify, and explain AI news with Obscure', ['FETCH','FILTER','LEARN']),
          (405,632,'LET’S WRITE THE FIRST LINES','Python, uv and our first live coding walkthrough', ['BUILD','DEBUG','REVIEW'])]
 else:
  chunks=[(0,449,'OUR FIRST SCOUT WORKS','Three AI-relevant stories • human review still matters',['RSS FEEDS','AI CONTEXT','RESULTS']),
          (449,864,'NEXT: FACT-CHECK & RANK','Part Two takes us from shortlisting to editorial choices',['VERIFY','RANK','CHOOSE']),
          (864,1136,'CONTINUE LEARNING WITH OBSCURE','Like • Subscribe • Tell us what to build next',['PART TWO','COMING NEXT','THANK YOU'])]
 for j,(st,en,title,sub,pills) in enumerate(chunks):
  image_path=base/f'{kind}_{j}.png';frame_with_full_pic(title,sub,ob,ze,pills).save(image_path,optimize=True)
  seg=a/f'{kind}_{j}.mp4'
  if not seg.exists():
   ff(['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1','-framerate','30','-i',image_path,
       '-t',(en-st)/30,'-frames:v',en-st,'-pix_fmt','yuv420p','-r',30,'-c:v','libx264',
       '-preset','ultrafast','-crf',24,'-threads',2,seg])
 filelist=a/f'{kind}_list.txt';filelist.write_text(''.join(f"file '{(a/f'{kind}_{j}.mp4').resolve()}'\n" for j in range(len(chunks))))
 ff(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',filelist,
    '-c','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512',path])
 return path

def segment(row,source,overlay,output):
    if output.exists() and output.stat().st_size>5000:return
    i=int(row['i']);N=int(row['n']);T=N/FPS
    st=float(row['source_start']);en=float(row['source_end']);span=en-st
    y=22 if i<=45 else 63 if i<=57 else 93
    if 26<=i<=29:
        vf=f'fps=30,crop=1420:715:275:100,scale={CW}:{CH}:flags=fast_bilinear'
    else:
        vf=f'fps=30,crop=1920:968:0:{y},scale={CW}:{CH}:flags=fast_bilinear'
    # Work from short original capture windows instead of decoding a 100s typing run
    # at 60fps every time; the final action is held at speaking pace.
    ffbase=['ffmpeg','-hide_banner','-loglevel','error','-y']
    if row['mode']=='hold' or span<.15:
        inp=ffbase+['-ss',f'{st:.5f}','-t','0.12','-i',str(source)]
        filt=f'[0:v]{vf}[cut]';pngindex=1
    elif span>7:
        # Show first action and latest visible result, with a calm readable hold.
        win=min(2.2,span/3)
        tail=max(st+win+.05,en-win)
        inp=(ffbase+['-ss',f'{st:.5f}','-t',f'{win:.5f}','-i',str(source),
                 '-ss',f'{tail:.5f}','-t',f'{win:.5f}','-i',str(source)])
        filt=(f'[0:v]{vf},setpts=PTS-STARTPTS[a];'
              f'[1:v]{vf},setpts=PTS-STARTPTS[b];'
              f'[a][b]concat=n=2:v=1:a=0[cut]')
        pngindex=2
    else:
        inp=ffbase+['-ss',f'{st:.5f}','-t',f'{span+.08:.5f}','-i',str(source)]
        filt=f'[0:v]{vf},setpts=PTS-STARTPTS[cut]';pngindex=1
    inp+=['-loop','1','-framerate','30','-i',str(overlay)]
    graph=(filt+f';[cut]tpad=stop_mode=clone:stop_duration={T+1:.4f},'
           f'trim=end_frame={N},setpts=PTS-STARTPTS,'
           f'pad=1920:1080:{SCREEN[0]}:{SCREEN[1]}:color=0x101120[video];'
           f'[video][{pngindex}:v]overlay=0:0:format=auto,format=yuv420p[v]')
    ff(inp+['-filter_complex',graph,'-map','[v]','-frames:v',str(N),'-an',
            '-c:v','libx264','-preset','ultrafast','-crf','25',
            '-pix_fmt','yuv420p','-r','30','-threads','2',
            '-x264-params','keyint=60:min-keyint=60:scenecut=0',str(output)])

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--source',type=Path,required=True)
 ap.add_argument('--reference',type=Path,required=True)
 ap.add_argument('--map',type=Path,default=SCRIPTDIR/'v14_shot_map.csv')
 ap.add_argument('--obscure',type=Path,required=True)
 ap.add_argument('--zeno',type=Path,required=True)
 ap.add_argument('--output',type=Path,required=True)
 ap.add_argument('--workdir',type=Path)
 ap.add_argument('--workers',type=int,default=2)
 ap.add_argument('--only',type=int,nargs='*')
 a=ap.parse_args()
 for f in [a.source,a.reference,a.map,a.obscure,a.zeno]:
  if not f.is_file():ap.error(f'File missing: {f}')
 rows=list(csv.DictReader(a.map.open(encoding='utf-8-sig',newline='')))
 if len(rows)!=80 or sum(int(row['n']) for row in rows)!=15071:raise ValueError('Narration frame budget changed')
 wd=a.workdir or a.output.parent/'v14_work';cards=wd/'cards';parts=wd/'parts'
 for p in (cards,parts):p.mkdir(parents=True,exist_ok=True)
 ob=Image.open(a.obscure).convert('RGBA');ze=Image.open(a.zeno).convert('RGBA')
 selected=[r for r in rows if not a.only or int(r['i']) in a.only]
 pairs=[]
 for r in selected:
  i=int(r['i']);out=cards/f'{i:03d}.png'
  if not out.exists():card(r,ob,ze,out)
  pairs.append((r,out,parts/f'{i:03d}.mp4'))
 with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as ex:
  futures=[ex.submit(segment,r,a.source,png,mp4) for r,png,mp4 in pairs]
  for j,fut in enumerate(concurrent.futures.as_completed(futures),1):
   fut.result()
   if j%10==0 or j==len(futures):print('SCENES',j,'/',len(futures),flush=True)
 if a.only:return
 intro=render_bookend(wd,'intro',ob,ze,632)
 outro=render_bookend(wd,'outro',ob,ze,1136)
 seq=[intro]+[parts/f'{i:03}.mp4' for i in range(80)]+[outro]
 manifest=wd/'concat.txt';manifest.write_text(''.join(f"file '{x.resolve()}'\n" for x in seq))
 # Keep all exact integer frames across separate render segments.
 a.output.parent.mkdir(parents=True,exist_ok=True)
 ff(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0',
     '-i',manifest,'-i',a.reference,'-map','0:v:0','-map','1:a:0','-c:v','copy',
     '-bsf:v','setts=pts=N*512:dts=N*512:duration=512',
     '-c:a','copy','-movflags','+faststart',a.output])
 print('EXPORT',a.output,flush=True)

if __name__=='__main__':main()
