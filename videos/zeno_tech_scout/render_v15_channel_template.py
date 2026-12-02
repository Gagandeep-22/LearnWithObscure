#!/usr/bin/env python3
"""Use Learn With Obscure's established AI Universe/DSA look for Tech Scout.

Run from repository root with original private footage and reference audio:
 uv run --with pillow python videos/zeno_tech_scout/render_v15_channel_template.py \
   --source original.mp4 --reference v10.mp4 \
   --map videos/zeno_tech_scout/v14_shot_map.csv \
   --obscure assets/characters/student_chibi.png \
   --zeno assets/characters/robot_mentor.png --output v15_review.mp4

Uses render_v14's cue/frame handling; replaces only visuals. Existing V10 audio
is provisional and must be replaced/approved before uploading to YouTube.
"""
from functools import lru_cache
from pathlib import Path
import os
import sys

from PIL import Image, ImageDraw, ImageFont
import render_v14 as v14

@lru_cache(maxsize=128)
def channel_font(size, bold=False):
    """Always use a scalable TrueType face, including in Windows/PowerShell.

    The former Linux-only font lookup silently fell back to Pillow's tiny
    bitmap font on Windows, shrinking headings and dialogue to illegibility.
    """
    fonts_dir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    names = (("segoeuib.ttf", "arialbd.ttf", "calibrib.ttf") if bold else
             ("segoeui.ttf", "arial.ttf", "calibri.ttf"))
    candidates = [fonts_dir / name for name in names]
    candidates += [
        Path("/usr/share/fonts/truetype/lato/") /
        ("Lato-Bold.ttf" if bold else "Lato-Regular.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/") /
        ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
        Path("/System/Library/Fonts/") / "Helvetica.ttc",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(str(path), int(size))
        except (OSError, ValueError):
            pass
    raise RuntimeError(
        "No scalable font available. Install Segoe UI or Arial; "
        "the renderer will not silently use Pillow's tiny default font."
    )

# Replace V14's Linux-specific font lookup before building any V15 cards.
v14.font = channel_font

W,H=1920,1080
BG,DARK,PURPLE,LAVENDER,PINK,WHITE=('#E6D9F2','#352044','#7B3FA1',
                                   '#A987C5','#FF75AC','#FFFFFF')
v14.SCREEN=(173,113,1747,908)
v14.CW=v14.SCREEN[2]-v14.SCREEN[0]
v14.CH=v14.SCREEN[3]-v14.SCREEN[1]

def text_fit(draw,text,x,y,max_width,max_height,initial=33,bold=True,
             color=DARK,max_lines=3):
    """Keep every heading/caption within its card, including long dialogue."""
    for size in range(initial,17,-1):
        f=v14.font(size,bold)
        lines=[];line=''
        for word in text.strip().split():
            test=(line+' '+word).strip()
            if line and draw.textbbox((0,0),test,font=f)[2]>max_width:
                lines.append(line);line=word
            else:line=test
        if line:lines.append(line)
        if len(lines)<=max_lines and len(lines)*(size+7)<=max_height:break
    if len(lines)>max_lines:
        raise ValueError('Dialogue exceeds caption card: '+text[:70])
    y0=y+(max_height-len(lines)*(size+7))//2
    for j,line in enumerate(lines):
        draw.text((x,y0+j*(size+7)),line,font=f,fill=color)

def make_base():
    pic=Image.new('RGBA',(W,H),BG);d=ImageDraw.Draw(pic)
    d.ellipse((1550,-360,2300,390),fill='#F1E8FA')
    d.arc((-280,550,450,1250),20,290,fill='#C7AFE4',width=6)
    d.rounded_rectangle((165,15,1755,99),22,fill='#FFFFFFF2')
    d.text((205,27),'LEARN WITH OBSCURE',font=v14.font(27,True),fill=PURPLE)
    d.text((1040,26),'ZENO TECH SCOUT',font=v14.font(32,True),fill=DARK)
    d.rounded_rectangle((204,77,550,84),3,fill=PINK)
    d.rounded_rectangle((162,102,1758,918),23,fill=WHITE,outline=PURPLE,width=4)
    d.rounded_rectangle((177,920,1743,1065),20,fill=WHITE,outline='#C4ADE1',width=3)
    return pic

v14.BASE_BG=make_base()

def note_overlay(pic,row):
    idx=int(row['i'])
    if idx in (1,2):name,body='SETUP','uv: install with winget; verify using uv --version'
    elif idx in (22,23,24,25):name,body='REUSE','fetch_news(feed_url, source_name)'
    elif idx in (26,27,28,29):name,body='DEDUPE','seen_links = set()  •  keep each URL once'
    elif idx in (30,31,32,33,34):name,body='UTC DATES','calendar.timegm(...) for newest-first sorting'
    elif idx in (42,43,44,45):name,body='SECURITY','Store API credentials in local .env'
    elif idx in (54,55,56,57):name,body='AI TEST','Keyword prefilter is temporarily commented out'
    elif idx in (58,59,60,61,70):name,body='REAL FEED','Black Friday shopping deals ≠ AI development'
    elif idx in (62,63,64):name,body='BEFORE','OpenAI–Apple classified Relevant: False'
    elif idx in (65,66,67,68):name,body='FIX','Pass title + summary, handle a missing summary'
    elif idx in (76,77,78,79):name,body='AFTER','More context brings lawsuit into shortlist'
    else:return
    d=ImageDraw.Draw(pic)
    x0,y0,x1,y1=1210,141,1719,254
    d.rounded_rectangle((x0,y0,x1,y1),18,fill='#FFFFFFF4',outline=LAVENDER,width=3)
    d.rounded_rectangle((x0+12,y0+13,x0+159,y0+44),9,fill='#F3E6FA')
    d.text((x0+25,y0+17),name,font=v14.font(19,True),fill=PURPLE)
    text_fit(d,body,x0+18,y0+51,x1-x0-37,54,initial=21,max_lines=2)

def card(row,ob,ze,dest):
    pic=v14.BASE_BG.copy();d=ImageDraw.Draw(pic)
    d.rectangle(v14.SCREEN,fill=(0,0,0,0))
    note_overlay(pic,row)
    d=ImageDraw.Draw(pic)
    speaker,_,spoken=row['narration'].partition(':')
    is_ob=speaker.strip().casefold()=='obscure'
    accent=PURPLE if is_ob else PINK
    d.rounded_rectangle((190,936,431,1049),18,
       fill='#EEE2F6' if is_ob else '#FFE4F1',outline=accent,width=3)
    d.text((310,994),'OBSCURE' if is_ob else 'ZENO SENSEI',
           font=v14.font(26,True),fill=DARK,anchor='mm')
    text_fit(d,spoken,464,936,1260,113,initial=33,max_lines=3)
    v14.paste_sprite(pic,ob,5,793,maxw=165,maxh=255)
    v14.paste_sprite(pic,ze,1755,797,maxw=155,maxh=250)
    pic.save(dest,optimize=True)

def frame_with_full_pic(title,subtitle,ob,ze,extra=None):
    pic=make_base();d=ImageDraw.Draw(pic)
    d.rounded_rectangle((270,164,1649,881),32,fill='#FFFFFFF7',
                        outline='#BB9AD9',width=3)
    d.rounded_rectangle((330,220,1580,292),18,fill='#F2E5FA')
    d.text((957,255),'LEARN WITH OBSCURE  •  ZENO SENSEI',
           font=v14.font(27,True),fill=PURPLE,anchor='mm')
    text_fit(d,title,375,345,1150,120,initial=51,max_lines=2)
    d.rounded_rectangle((385,523,1535,635),22,fill='#F6EFFB')
    text_fit(d,subtitle,423,538,1080,75,initial=31,bold=False,max_lines=2)
    if extra:
        k=min(len(extra),3);width=330;gap=30
        left=(W-k*width-(k-1)*gap)//2
        for i,item in enumerate(extra[:3]):
            x=left+i*(width+gap)
            d.rounded_rectangle((x,725,x+width,793),18,fill=WHITE,
                                outline=PINK if i==1 else LAVENDER,width=3)
            d.text((x+width//2,760),item,font=v14.font(23,True),fill=PURPLE,anchor='mm')
    v14.paste_sprite(pic,ob,45,743,maxw=215,maxh=300)
    v14.paste_sprite(pic,ze,1668,745,maxw=202,maxh=296)
    return pic

v14.card=card
v14.note_overlay=note_overlay
v14.frame_with_full_pic=frame_with_full_pic

if __name__=='__main__':
    # Do not reuse stale V15 cards / rendered scene cache after visual or
    # synchronization changes. Honor --workdir if the creator supplied one.
    if '--workdir' not in sys.argv:
        sys.argv.extend([
            '--workdir',
            str(Path('media/zeno_tech_scout/v15_font_dedup_fix_work'))
        ])
    v14.main()
