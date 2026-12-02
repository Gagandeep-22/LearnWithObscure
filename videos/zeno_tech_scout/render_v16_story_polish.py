#!/usr/bin/env python3
"""Use approved V15 style with Gemini-key/summary story corrections and richer bookends.

Run from repository root with original private footage and reference audio:
 uv run --with pillow python videos/zeno_tech_scout/render_v16_story_polish.py \
   --source original.mp4 --reference v10.mp4 \
   --map videos/zeno_tech_scout/v14_shot_map.csv \
   --obscure assets/characters/student_chibi.png \
   --zeno assets/characters/robot_mentor.png --output v16_review.mp4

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
    elif idx in (42,43,44):name,body='LOCAL SETUP','GEMINI_API_KEY=your_api_key_here  •  sample placeholder only'
    elif idx==45:name,body='NEXT','Keep the key out of Git; next open ai_classifier.py'
    elif idx in (50,51,52,53):name,body='FIRST TEST','A model response is not the same as an editorial decision'
    elif idx in (54,55,56,57):name,body='BROAD TEST','Keyword filter is commented out: Gemini sees general tech news'
    elif idx in (58,59,60,61):name,body='REAL EXAMPLE','Black Friday shopping offers are not AI-news stories'
    elif idx in (58,59,60,61,70):name,body='REAL FEED','Black Friday shopping deals ≠ AI development'
    elif idx in (62,63,64):name,body='BEFORE','OpenAI–Apple classified Relevant: False'
    elif idx==65:name,body='CLASSIFIER FIX','Update classify_article(title, summary) and prompt fields'
    elif idx==66:name,body='ERROR FOUND','KeyError: summary — article dictionary was missing a field'
    elif idx in (67,68):name,body='RSS DATA FIX','Include entry.get("summary", "No Summary") in article'
    elif idx in (69,70,71,72,73):name,body='RETEST','Pass title + summary; shortlist, then review decisions'
    elif idx in (76,77,78,79):name,body='AFTER','Added context brings lawsuit into shortlist'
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
    """Enriched channel-style cover: key visual demonstration, not blank cards."""
    pic=make_base();d=ImageDraw.Draw(pic)
    d.rounded_rectangle((260,144,1660,891),32,fill='#FFFFFFFA',
                        outline='#BB9AD9',width=3)
    d.rounded_rectangle((310,184,1610,257),18,fill='#F2E5FA')
    d.text((960,220),'LEARN WITH OBSCURE  •  ZENO SENSEI',
           font=v14.font(28,True),fill=PURPLE,anchor='mm')
    text_fit(d,title,350,291,1220,105,initial=55,max_lines=2)
    # Three actionable stages with connectors make the screen more energetic.
    if extra:
        labels=extra[:3]
        box_w,box_h=350,112
        gap=48
        total=len(labels)*box_w+(len(labels)-1)*gap
        x0=(W-total)//2
        for i,label in enumerate(labels):
            x=x0+i*(box_w+gap);y=477
            fill=('#EFE6F8' if i==0 else '#FCE6F0' if i==1 else '#F5EDFC')
            color=PURPLE if i!=1 else PINK
            d.rounded_rectangle((x,y,x+box_w,y+box_h),21,fill=fill,outline=color,width=3)
            d.ellipse((x+19,y+26,x+78,y+85),fill=color)
            d.text((x+49,y+55),str(i+1),font=v14.font(31,True),
                   fill=WHITE,anchor='mm')
            label_size=23 if len(label)>11 else 29
            text_fit(d,label,x+92,y+18,box_w-110,78,
                     initial=label_size,max_lines=2)
            if i<len(labels)-1:
                sx=x+box_w+10;ex=x+box_w+gap-13
                d.line((sx,y+56,ex,y+56),fill=PURPLE,width=5)
                d.polygon([(ex-4,y+48),(ex+7,y+56),(ex-4,y+64)],fill=PURPLE)
    # Give context a separate prominent takeaway: no empty presentation slide.
    d.rounded_rectangle((345,666,1575,774),24,fill='#F8F0FC',
                        outline='#D8C5EB',width=2)
    text_fit(d,subtitle,392,676,1136,89,initial=35,bold=False,max_lines=2)
    d.rounded_rectangle((450,823,1470,833),5,fill='#E7D9F3')
    d.rounded_rectangle((450,823,875,833),5,fill=PINK)
    v14.paste_sprite(pic,ob,30,735,maxw=220,maxh=306)
    v14.paste_sprite(pic,ze,1675,734,maxw=200,maxh=304)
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
            str(Path('media/zeno_tech_scout/v16_story_polish_work'))
        ])
    v14.main()
