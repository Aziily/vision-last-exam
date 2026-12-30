from pathlib import Path
import sys,csv
import numpy as np
import cv2 as cv
root=Path(sys.argv[1])
v=cv.VideoCapture(sys.argv[2])
records=[]
for j,(label,n,h) in enumerate([('A',181,10),('B',131,23),('C',248,32),('D',138,15),('cal1',147,0),('cal2',250,0)]):

 raw=np.memmap(root/'rgb'/('RGB%d.RAW'%n),dtype='<u2',mode='r');r=raw[:len(raw)//307204*307204].reshape(-1,307204);rt=r[:,:4].copy().view('<u8').ravel()/1e8
 rows=list(csv.DictReader((root/'vicon'/('VICON_IMU%d.csv'%n)).read_text().splitlines()))
 k=max(range(len(rows)),key=lambda j:float(rows[j]['ball_TX[mm]']or '-inf'));tm=float(rows[k]['FPGATime[s]']);fr=int(np.argmin(abs(rt-tm)))
 if j<4:
  v.set(1,j*102+12);b=np.stack([cv.resize(v.read()[1][40:],(320,240),interpolation=cv.INTER_AREA)[:,:,1] for _ in range(90)])
 else:
  b=np.stack([cv.resize((p[4:].reshape(480,640)/4).astype('uint8'),(320,240),interpolation=cv.INTER_AREA) for p in r[:fr+12]])
 first=[]
 for width in (55,70,85):
  d=np.abs(np.diff(b[:,:,:width].astype(float),axis=0)).mean((1,2))
  for threshold in (1.5,1.8,2.1):
   first.append(int(np.flatnonzero(d>threshold)[0])+1)
 print(label,fr-h,first,'delta',first[4]-(fr-h))
 records.append([label,n,h,round(tm,7),fr,round(1000*(rt[fr]-tm),4),fr-h,first[4],min(first),max(first),first[4]-(fr-h)])
w=csv.writer(open('evidence.csv','w'),lineterminator='\n');w.writerow('clip source trim fpga_peak_s nearest_rgb rounding_ms local_peak motion_onset first_min first_max lag_frames proxy_prediction abs_error'.split())
delay=round(np.mean([row[10] for row in records[4:]]))
for row in records:w.writerow(row+[row[7]-delay,abs(row[10]-delay)])
