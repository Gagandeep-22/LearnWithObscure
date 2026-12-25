"""Recover the original episode's chapter and subtitle timing from a finished MP4.

The original renderer changes the header only between chapters and changes the
burned-in caption once per spoken turn. We use those visual boundaries rather
than estimating the time from text or requiring the private speech WAVs.
"""
import json
import subprocess as sp
from pathlib import Path
import numpy as np

FPS=12
WIDTH,HEIGHT=640,360

def changed(a,b):
    # Relative Hamming distance rejects small differences caused by encoding.
    diff=np.count_nonzero(a!=b)
    return diff>=18 and diff>0.18*max(1,np.count_nonzero(a|b))

def read_exact(stream,n):
    data=stream.read(n)
    if len(data)!=n:
        if data:raise RuntimeError('Truncated frame while scanning the source video.')
        return None
    return data

def scan(src):
    proc=sp.Popen(['ffmpeg','-v','error','-i',str(src),'-map','0:v:0','-an',
                   '-vf',f'fps={FPS},scale={WIDTH}:{HEIGHT}:flags=area,format=gray',
                   '-f','rawvideo','-pix_fmt','gray','-'],stdout=sp.PIPE)
    groups=[];head=cap=None;i=0
    try:
        while True:
            data=read_exact(proc.stdout,WIDTH*HEIGHT)
            if data is None:break
            p=np.frombuffer(data,dtype=np.uint8).reshape(HEIGHT,WIDTH)
            h=(p[9:65,28:612]<140)
            # Exclude the speaker tag and bottom progress bar.
            c=(p[294:342,48:592]<140)
            if head is None or changed(h,head):
                if groups:groups[-1]['stop']=i
                groups.append({'start':i,'stop':None,'turns':[i]})
                head=h.copy();cap=c.copy()
            elif changed(c,cap):
                groups[-1]['turns'].append(i);cap=c.copy()
            i+=1
        if groups:groups[-1]['stop']=i
    finally:proc.stdout.close()
    if proc.wait()!=0:raise RuntimeError('FFmpeg could not scan the MP4.')
    return groups

def recover(src,reference):
    groups=scan(src)
    # Ignore short unstable introductory shots, then match the complete
    # 23-chapter ordering and every caption count. Require a unique match.
    keys=list(reference)
    count=[len(reference[k]['lines']) for k in keys]
    possible=[]
    for idx in range(len(groups)-len(keys)+1):
        g=groups[idx:idx+len(keys)]
        if [len(r['turns']) for r in g]==count and all(r['stop']-r['start']>=12 for r in g):
            possible.append(g)
    if len(possible)!=1:
        observed=[(round(r['start']/FPS,2),len(r['turns'])) for r in groups if r['stop']-r['start']>12]
        raise ValueError('Could not uniquely identify the original Astra caption sequence. '
                         'Make sure this is the original, untrimmed full episode. '
                         f'Found {len(possible)} matching sequences. Observed caption counts: {observed}')
    out={}
    for k,g in zip(keys,possible[0]):
        ref=reference[k]
        at=list(g['turns']);at[0]+=5
        stop=g['stop']
        end=[x-4 for x in at[1:]]+[stop-4]
        if any(b<=a for a,b in zip(at,end)):
            raise ValueError(f'Invalid caption timing in {k}.')
        out[k]={'title':ref['title'],'source':ref['source'],'start':g['start']/FPS,'stop':stop/FPS,
                'lines':[dict(l,at=a/FPS,end=b/FPS) for l,a,b in zip(ref['lines'],at,end)]}
    return out

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('video',type=Path);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    ref=json.loads(Path(__file__).with_name('preview_timing.json').read_text(encoding='utf8'))
    a.output.write_text(json.dumps(recover(a.video,ref),indent=2),encoding='utf8')
