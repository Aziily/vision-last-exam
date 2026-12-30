import fs from 'node:fs'
const rig=JSON.parse(fs.readFileSync('motion.json')),bank=JSON.parse(fs.readFileSync('bank.json'))
let seed=317041
function rand(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
function shuffle(a){for(let i=a.length-1;i;i--){let j=Math.floor(rand()*(i+1));[a[j],a[i]]=[a[i],a[j]]}return a}
let degrees=[0,2,4,5,7,9,11],possible=[]
for(let m=48;m<=85;m++)if(degrees.includes(m%12))possible.push({m,f:440*2**((m-69)/12)})
let counts={},table=bank.responses.map(({values},i)=>{
 let opts=shuffle(possible.filter(({f})=>f>values.at(-1)[1]+6&&f<values[0][1]-6)).sort((a,b)=>(counts[a.m]||0)-(counts[b.m]||0))
 let {m,f}=opts[0];counts[m]=(counts[m]||0)+1
 let j=values.findIndex(v=>v[1]<=f),[x,y]=values[j-1],[xx,yy]=values[j]
 let length=x+(xx-x)*(f-y)/(yy-y);rig.rack.staple.values[i]=length
 return {slot:i,key:i<14?'F'+(14-i):i<19?'R'+(19-i):'L'+(24-i),m,f,length}
})
const left=[7,9,10,11,13,19,20,22,23],right=[0,1,3,4,6,14,15,17,18]
let a=[]
for(let cycle=0;cycle<2;cycle++){
 let l=shuffle([...left]),r=shuffle([...right])
 for(let j=0;j<9;j++){
 let t=.21+cycle*5.5+j*.56
 for(let hand=0;hand<2;hand++){
 let slot=hand?r[j]:l[j],offset=hand?([2,6].includes(j)?0:.24+.05*rand()):0
 a.push({at:+(t+offset).toFixed(5),hold:.078,hand,kind:'staple',slot,strength:+(.52+.45*rand()).toFixed(4)})
 }
 }}
rig.actions=a.sort((a,b)=>a.at-b.at);rig.title='Offset study · 317041';rig.duration=11.1
fs.writeFileSync('motion.json',JSON.stringify(rig,null,2))
fs.writeFileSync('layout.json',JSON.stringify(table,null,2))
