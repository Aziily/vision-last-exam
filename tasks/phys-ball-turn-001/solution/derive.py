import cv2 as cv
import numpy as np
import os,json
from pathlib import Path
v=cv.VideoCapture(str(Path(os.environ.get('VLE_WORKSPACE_DIR','/workspace'))/'input.mp4'))
out=[]
for i in range(4):
    v.set(cv.CAP_PROP_POS_FRAMES,102*i+12)
    b=np.stack([cv.resize(v.read()[1][40:],(320,240),interpolation=cv.INTER_AREA)[:,:70,1] for j in range(90)])
    changes=np.abs(np.diff(b.astype(float),axis=0)).mean((1,2))
    first=int(np.flatnonzero(changes>1.8)[0])+1
    out.append(first-round(np.mean([2,4])))
print(json.dumps({'frames':out}))
