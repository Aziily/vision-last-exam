"""Run from the task directory with python authoring/stress.py."""
import itertools,json
from pathlib import Path
import cv2 as cv
import numpy as np

assets=Path('environment/assets')
v=cv.VideoCapture(str(assets/'input.mp4'))
w=cv.imread(str(assets/'curves.png'))
curves=[]
for j in range(5):
    b=w[j*180:(j+1)*180,53:724].astype(float)
    y,x=np.where(b[:,:,1]-b[:,:,2]>55)
    curves.append(-np.interp(np.linspace(0,670,90),np.arange(671),np.bincount(x,weights=y)/np.bincount(x)))
clips=[]
for j in range(3):
    v.set(1,105*j+15)
    clips.append(np.stack([cv.resize(v.read()[1][40:],(320,180)).astype(np.float32) for _ in range(90)]))
def assign(y,idx):
    scores=np.corrcoef(np.vstack([y,curves])[:,idx])[:3,3:]
    return ''.join('ABCDE'[i] for i in max(itertools.permutations(range(5),3),key=lambda p:sum(scores[i,j] for i,j in enumerate(p))))
def track(f,threshold,width):
    delta=np.max(abs(f-np.median(f[:10],0))[:,:,85:235],axis=3)
    rows=(delta>threshold).sum(axis=2)>=width
    return -np.maximum(30,(rows*np.arange(180)).max(axis=1))
settings=list(itertools.product([30,40,50,60,70],[2,4,8],[0,1,2]))
windows=[(0,90),(30,75),(36,78),(45,75)]
out={}
for shift in [0,1,2]:
    fs=[]
    for clip in clips:
        # Mild deterministic horizontal camera motion, pixels at 320x180.
        fs.append(np.stack([np.roll(f,round(shift*np.sin(i*.31)),axis=1) for i,f in enumerate(clip)]))
    for t,n,s in settings:
        if s!=shift:continue
        y=[track(f,t,n) for f in fs]
        out[f'{shift}/{t}/{n}']=[assign(y,slice(a,b)) for a,b in windows]
base=[track(f,50,4) for f in clips]
sample={str(step):[assign(base,slice(k,None,step)) for k in range(step)] for step in [2,3,4,5,6,8,10]}
ref=''.join(json.loads(Path('tests/gt.json').read_text())['matches'])
print(json.dumps(dict(windows=windows,by_shift={str(s):sum(a==ref for k,ls in out.items() if k.startswith(str(s)+'/') for a in ls) for s in range(3)},predictions=out,temporal=sample)))
