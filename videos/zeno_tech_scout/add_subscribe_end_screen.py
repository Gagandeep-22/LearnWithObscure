#!/usr/bin/env python3
"""Add the original Learn With Obscure Subscribe Moment to the V18 outro.

This is a *post-render* edit. It retains the existing audio unchanged and
replaces only the last 20 seconds of the finished video with an original-art
subscribe page, aligned to Zeno Sensei saying "subscribe".

From the repo root on Windows (after completing V18):
  uv run --with pillow python videos/zeno_tech_scout/add_subscribe_end_screen.py \
    --input media/zeno_tech_scout/Zeno_Tech_Scout_V18_Review.mp4 \
    --output media/zeno_tech_scout/Zeno_Tech_Scout_V18_Subscribe_Review.mp4

For a quick design preview:
  uv run --with pillow python videos/zeno_tech_scout/add_subscribe_end_screen.py --preview-only
"""
from __future__ import annotations
import argparse
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[2]
SUBSCRIBE_ART=ROOT/"assets"/"characters"/"Chibi Creator’s Subscribe Moment.png"
ZENO_ART=ROOT/"assets"/"characters"/"robot_mentor.png"
COLORS={"bg":"#E6D9F2","dark":"#352044","purple":"#7B3FA1",
        "pink":"#FF75AC","lavender":"#A987C5","white":"#FFFFFF"}

def font(size:int,bold:bool=True):
    names=(["segoeuib.ttf","arialbd.ttf"] if bold
           else ["segoeui.ttf","arial.ttf"])
    candidates=[Path("C:/Windows/Fonts")/n for n in names]
    candidates.extend([Path("/usr/share/fonts/truetype/dejavu")/
                       ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")])
    for item in candidates:
        if item.is_file():
            return ImageFont.truetype(str(item),size)
    raise RuntimeError("Please install a scalable font (Windows Segoe UI / Arial).")

def contain_original(base:Image.Image,path:Path,box):
    """Display ORIGINAL artwork in full, no screenshot crop or AI alteration."""
    if not path.is_file():
        raise FileNotFoundError(f"Approved original artwork not found: {path}")
    art=Image.open(path).convert("RGBA")
    width,height=box[2]-box[0],box[3]-box[1]
    art.thumbnail((width,height),Image.Resampling.LANCZOS)
    x=box[0]+(width-art.width)//2
    y=box[1]+(height-art.height)//2
    base.alpha_composite(art,(x,y))

def create_card(path:Path,obscure_art:Path,zeno_art:Path):
    bg,purple,pink,dark=(COLORS[k] for k in ("bg","purple","pink","dark"))
    page=Image.new("RGBA",(1920,1080),bg)
    d=ImageDraw.Draw(page)
    d.ellipse((-250,720,360,1330),fill="#D9C3EB")
    d.ellipse((1520,-380,2210,360),fill="#F5ECFC")
    d.rounded_rectangle((115,49,1805,143),26,fill="#FFFFFF")
    d.text((160,75),"LEARN WITH OBSCURE",font=font(31),fill=purple)
    d.text((1750,78),"ZENO TECH SCOUT",font=font(27),
           fill=dark,anchor="ra")
    d.rounded_rectangle((158,131,522,139),4,fill=pink)
    d.rounded_rectangle((117,173,1803,967),34,
                        fill="#FFFFFFFA",outline=purple,width=4)

    # The original, existing sign-holding Obscure illustration is the hero.
    d.rounded_rectangle((152,207,878,924),32,fill="#F5ECFC",
                        outline="#C7ACDE",width=3)
    d.ellipse((225,300,815,885),fill="#EDE0F7")
    contain_original(page,obscure_art,(175,220,860,898))
    d=ImageDraw.Draw(page)

    d.rounded_rectangle((933,230,1716,308),18,fill="#F1E5F8")
    d.text((966,249),"KEEP BUILDING WITH US",font=font(31),fill=purple)
    d.text((968,344),"ENJOYED OUR",font=font(54),fill=dark)
    d.text((968,418),"AI NEWS SCOUT?",font=font(58),fill=dark)

    # Visual CTA, not an interactive YouTube button.
    d.rounded_rectangle((953,548,1722,686),26,fill=pink)
    d.rounded_rectangle((990,575,1084,658),18,fill="#FFFFFF")
    d.polygon(((1025,590),(1025,644),(1067,616)),fill=pink)
    d.text((1135,586),"SUBSCRIBE",font=font(60),fill="#FFFFFF")
    d.text((968,716),"Learn together with Obscure and Zeno Sensei!",
           font=font(28,False),fill=dark)

    d.rounded_rectangle((947,790,1719,911),22,
                        fill="#F5EBFA",outline="#D3BAE9",width=3)
    d.text((981,803),"UP NEXT  •  PART TWO",font=font(24),fill=purple)
    d.text((981,852),"Fact-check and rank AI headlines",
           font=font(30),fill=dark)

    # Original Zeno mascot artwork, contained rather than screenshot-cropped.
    contain_original(page,zeno_art,(1693,845,1912,1076))
    path.parent.mkdir(parents=True,exist_ok=True)
    page.convert("RGB").save(path,optimize=True)

def run(argv):
    process=subprocess.run([str(a) for a in argv],capture_output=True,text=True)
    if process.returncode:
        raise RuntimeError("FFmpeg error: "+process.stderr[-3000:])
    return process.stdout

def video_frames(path:Path)->int:
    raw=run(["ffprobe","-v","error","-count_frames","-select_streams",
             "v:0","-show_entries","stream=nb_read_frames,nb_frames,r_frame_rate",
             "-of","json",path])
    streams=json.loads(raw)["streams"]
    if not streams:raise RuntimeError("No video stream found.")
    v=streams[0]
    if v.get("r_frame_rate")!="30/1":
        raise ValueError("Expected the V18 30 FPS video.")
    return int(v.get("nb_read_frames") or v["nb_frames"])

def apply(input_video:Path,output:Path,card:Path):
    if not input_video.is_file():
        raise FileNotFoundError(f"Render V18 first: {input_video}")
    if input_video.resolve()==output.resolve():
        raise ValueError("Use a different --output to avoid overwriting the source.")
    frames=video_frames(input_video)
    # Original outro is 1136 frames. Zeno's subscribe line begins ~535
    # frames into that outro (original V10 09:01.279 vs 08:43.433).
    # Thus a CTA in the last 601 frames stays aligned after V18's retiming.
    callout_frames=601
    if frames<1800:raise ValueError("Input video is too short.")
    start=frames-callout_frames
    output.parent.mkdir(parents=True,exist_ok=True)
    run(["ffmpeg","-hide_banner","-loglevel","error","-y",
         "-i",input_video,
         "-loop","1","-framerate","30","-i",card,
         "-filter_complex",
         f"[0:v][1:v]overlay=0:0:enable='gte(n,{start})':"
         "eof_action=repeat:shortest=1,format=yuv420p[v]",
         "-map","[v]","-map","0:a:0",
         "-c:v","libx264","-preset","veryfast","-crf","20",
         "-r","30","-c:a","copy","-movflags","+faststart",
         "-frames:v",str(frames),output])
    print("EXPORT:",output)
    print("Subscribe image begins with the original spoken CTA,",
          round(start/30,3),"seconds into this edit.")
    print("Audio copied unchanged. Final playback review still required.")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--subscribe-art",type=Path,default=SUBSCRIBE_ART)
    parser.add_argument("--zeno-art",type=Path,default=ZENO_ART)
    parser.add_argument("--preview-only",action="store_true")
    args=parser.parse_args()
    preview=(args.output.parent if args.output else ROOT/"media"/"zeno_tech_scout")/"subscribe_page_preview.png"
    create_card(preview,args.subscribe_art,args.zeno_art)
    print("SUBSCRIBE PAGE:",preview)
    if args.preview_only:return
    if args.input is None or args.output is None:
        parser.error("--input and --output required except with --preview-only")
    apply(args.input,args.output,preview)

if __name__=="__main__":
    main()
