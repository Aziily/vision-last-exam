import os
from pathlib import Path
root=Path(os.environ.get("VLE_WORKSPACE_DIR","/workspace"))
import cv2 as c,numpy as np,glob,itertools
v=c.VideoCapture(str(root/'input.mp4'))
w=c.imread(str(root/'curves.png'))
curves=[]
for j in range(5):
 b=w[j*180:(j+1)*180,53:724].astype(float)
 y,x=np.where(b[:,:,1]-b[:,:,2]>55);q=np.bincount(x,weights=y)/np.bincount(x)
 curves.append(-np.interp(np.linspace(0,670,90),np.arange(671),q))
scores=[]
for j in range(3):
 v.set(1,105*j+15)
 f=np.stack([c.resize(v.read()[1][40:],(320,180)).astype(float)for _ in range(90)])
 bg=np.median(f[:10],0)
 y=[]
 for b in f:
  delta=np.max(abs(b[:,85:235]-bg[:,85:235]),2)
  rows=np.where((delta>50).sum(1)>=4)[0]
  y.append(-max(rows[-1] if rows.size else 0,30))
 xx=np.arange(36,78)
 scores.append([np.corrcoef(np.array(y)[xx],g[xx])[0,1] for g in curves])
best=max(itertools.permutations(range(5),3),key=lambda p:sum(scores[i][j] for i,j in enumerate(p)))
import json
print(json.dumps({"matches":["ABCDE"[i]for i in best]}))
