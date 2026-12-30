import json,math
from pathlib import Path
out={r+str(i+1):0 for r,n in [('L',5),('R',5),('F',14)] for i in range(n)}
for e in json.loads(Path(__file__).with_name('releases.json').read_text()):
    note=69+12*math.log2(e['hz']/440)
    assert abs(note-round(note))<.01 and e['energy']>0
    degree=1+[0,2,4,5,7,9,11].index(round(note)%12)
    assert out[e['key']] in (0,degree)
    out[e['key']]=degree
print(json.dumps({'keys':list(out.values())}))
