#!/usr/bin/env python3
"""Zeno Tech Scout V13 selective review patch. Requires source recording and V12.

Preserves V12 narration, captions, canonical mascots, and all unaffected scenes.
Actual original editor frames are retimed to the fixed 30fps narration cues.
This is not a publication master until the final character voices are approved.
"""
from pathlib import Path
import subprocess,argparse

FPS=30
# (number of narration-locked frames, source start, source end, hold/move, purpose)
EARLY=[
 (155,102,114,'move','RSS and publisher feed URL'),
 (94,114,114,'hold','RSS website knock joke'),
 (57,85,101,'move','HTTPX and feedparser imports'),
 (75,101,101,'hold','Read imported module names'),
 (80,120,134,'move','HTTPX request and feedparser parse'),
 (96,128,128,'hold','Website nap joke next to timeout'),
 (120,129,129,'hold','Timeout and HTTP status check'),
 (126,135,135,'hold','Maintain HTTP status code through dialogue')]
ARGS=[
 (176,411,411,'hold','Prevent premature argument reveal in prior narration'),
 (95,429,440,'move','Refactor function signature'),
 (167,440,440,'hold','Hold fetch_news(feed_url, source_name) and call while explaining'),
 (208,440,440,'hold','Java analogy while parameters and call are both visible'),
 (182,480,480,'hold','Display both named feed sources and their reusable function call'),
 (141,480,480,'hold','Hold sources instead of multi-feed results')]
EARLY_BEGIN=1625 # frame, 54.1667 seconds
ARGS_BEGIN=3378 # frame, 112.6 seconds
assert sum(x[0] for x in EARLY)==803
assert sum(x[0] for x in ARGS)==969

def run(cmd):
 r=subprocess.run([str(x) for x in cmd],capture_output=True)
 if r.returncode: raise RuntimeError(r.stderr.decode(errors='replace')[-3500:])

def shot(source,output,n,start,end,mode):
 if output.exists() and output.stat().st_size>3000:return
 crop='crop=1280:720:275:35,scale=1600:900:flags=bicubic'
 if mode=='hold':
  vf=f'trim=end_frame=1,loop=loop={n-1}:size=1:start=0,setpts=N/(30*TB),{crop}'
  cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',start,'-i',source]
 else:
  span=end-start
  vf=f'setpts=(PTS-STARTPTS)*{n/(30*span):.10f},fps=30,{crop},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n},setpts=N/(30*TB)'
  cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',start,'-t',span+.15,'-i',source]
 cmd+=['-vf',vf,'-an','-frames:v',n,'-r',30,'-c:v','libx264','-preset','veryfast','-crf',24,'-pix_fmt','yuv420p','-threads',2,output]
 run(cmd)

def make_patch(source,work,name,shots):
 folder=work/name;folder.mkdir(parents=True,exist_ok=True)
 for i,(n,start,end,mode,purpose) in enumerate(shots):
  print(name,i+1,'/',len(shots),purpose,flush=True)
  shot(source,folder/f'{i:02d}.mp4',n,start,end,mode)
 manifest=folder/'files.txt'
 manifest.write_text(''.join("file '"+str((folder/f'{i:02d}.mp4').resolve())+"'\n" for i in range(len(shots))))
 dest=work/f'{name}.mp4'
 run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe',0,'-i',manifest,'-c:v','copy','-bsf:v','setts=pts=N*512:dts=N*512:duration=512',dest])
 return dest

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--source',required=True,type=Path)
 p.add_argument('--v12',required=True,type=Path)
 p.add_argument('--output',required=True,type=Path)
 p.add_argument('--workdir',type=Path)
 a=p.parse_args()
 for f in (a.source,a.v12):
  if not f.exists():p.error(f'Missing {f}')
 work=a.workdir or a.output.with_suffix('')
 work.mkdir(parents=True,exist_ok=True)
 early=make_patch(a.source,work,'imports_timeout',EARLY)
 args=make_patch(a.source,work,'function_arguments',ARGS)
 flt=(f'[1:v]setpts=PTS+({EARLY_BEGIN}/30)/TB[p1];'
      f'[2:v]setpts=PTS+({ARGS_BEGIN}/30)/TB[p2];'
      '[0:v][p1]overlay=160:70:eof_action=pass:repeatlast=0[tmp];'
      '[tmp][p2]overlay=160:70:eof_action=pass:repeatlast=0,'
      'fps=30,format=yuv420p[v]')
 a.output.parent.mkdir(parents=True,exist_ok=True)
 print('Compositing V13 onto V12...',flush=True)
 run(['ffmpeg','-hide_banner','-loglevel','error','-y',
  '-i',a.v12,'-i',early,'-i',args,'-filter_complex',flt,
  '-map','[v]','-map','0:a:0','-c:v','libx264','-preset','veryfast',
  '-crf',24,'-pix_fmt','yuv420p','-r',30,'-fps_mode','cfr',
  '-c:a','copy','-movflags','+faststart','-threads',3,a.output])
 print('Created:',a.output,flush=True)
if __name__=='__main__':main()
