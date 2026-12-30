import numpy as np,subprocess,sys
from scipy.signal import find_peaks
x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',"../environment/assets/input.mp4",'-ac','1','-ar','24000','-f','f32le','-']),'<f4')
a=np.sqrt((x[:len(x)//120*120].reshape(-1,120)**2).mean(1))
p=find_peaks(a,distance=38,prominence=.015)[0]
print(len(p),p/200);print(a[p].round(2))
import json
positions='L1 F13 F4 F10 F7+R1 L5 F11 F3 R2 L4 F8 F5+R4 L2 R5 F1 F14 F4 F8 L4 F14 L5+R4 F1 R2 L1 F10 F3 F13 L2+R5 F5 F11 F7 R1 F7 R1 R4'.split()
out={r+str(i+1):0 for r,n in [('L',5),('R',5),('F',14)] for i in range(n)}
for k,i in zip(positions,p,strict=True):
 if '+' in k:continue
 seg=x[i*120:i*120+1560]
 hz=(490+abs(np.fft.rfft(seg*np.hanning(len(seg)),48000))[490:2280].argmax())/2
 val=[0,2,4,5,7,9,11].index(round(69+12*np.log2(hz/440))%12)+1
 assert out[k] in (0,val)
 out[k]=val
print(list(out.values()))
assert (list(out.values())==json.load(open("../tests/gt.json"))['keys'])
