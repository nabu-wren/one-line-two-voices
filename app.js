'use strict';
const $=id=>document.getElementById(id);
const POEM=`I did not hear the rooster.
It was a long road.
You came alone.
I was hungry.
Is this all that is left?
Here is a feather.
Now you know the way.`;
// ---------- geometry: dots sit at odd,odd; the line passes through points with x+y odd
const key=(x,y)=>x+','+y;
function trace(R,C,mir){
  const W=2*C,H=2*R,seen=new Set(),lines=[];
  const turn=(x,y,dx,dy)=>{let m=mir[key(x,y)];if(x===0||x===W)m='v';if(y===0||y===H)m='h';
    return m==='v'?[-dx,dy]:m==='h'?[dx,-dy]:[dx,dy]};
  for(let y0=0;y0<=H;y0++)for(let x0=0;x0<=W;x0++){if(!((x0+y0)%2))continue;
    for(const[a,b]of[[1,1],[1,-1],[-1,1],[-1,-1]]){
      let x=x0,y=y0,dx=a,dy=b;const p=[];
      while(true){const nx=x+dx,ny=y+dy;if(nx<0||ny<0||nx>W||ny>H)break;
        const e=(x+nx)+':'+(y+ny); // each half-step has its own midpoint
        if(seen.has(e))break;seen.add(e);p.push([x,y]);x=nx;y=ny;[dx,dy]=turn(x,y,dx,dy)}
      if(p.length)lines.push(p)}}
  return lines}
const isCross=(p,R,C,mir)=>p[0]>0&&p[1]>0&&p[0]<2*C&&p[1]<2*R&&!mir[key(...p)];
function canon(w){const id={};let n=0;return w.map(p=>{const k=key(...p);if(!(k in id))id[k]=n++;return id[k]})}
const FORM='0,1,2,3,4,5,6,0,3,2,1,6,5,4'; // the reading of the 2x3 line used by the poem
function chooseStart(path,R,C,mir){
  if(R!==2||C!==3||Object.keys(mir).length)return path;
  for(const v of[path,path.slice().reverse()])for(let i=0;i<v.length;i++){
    const r=v.slice(i).concat(v.slice(0,i));
    if(canon(r.filter(p=>isCross(p,R,C,mir))).join()===FORM)return r}
  return path}
// ---------- sand: a height field lit from the upper left
const W=800,H=600,sc=$('sand').getContext('2d'),oc=$('over').getContext('2d');
let h=new Float32Array(W*H);const grain=new Float32Array(W*H),img=sc.createImageData(W,H);
{let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
 for(let i=0;i<W*H;i++)grain[i]=rnd()-.5;
 for(let i=0;i<W*H;i++)img.data[i*4+3]=255}
const flat=(x,y)=>.5*Math.sin(x*.012+1.3*Math.sin(y*.008))+.35*Math.sin(y*.021+x*.004);
function light(x0,y0,x1,y1){x0=Math.max(1,x0|0);y0=Math.max(1,y0|0);x1=Math.min(W-1,x1|0);y1=Math.min(H-1,y1|0);
  if(x1<=x0||y1<=y0)return;const d=img.data;
  for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){const i=y*W+x;
    const g=1.45*(h[i+1]-h[i-1])+.55*(h[i+W]-h[i-W])+(flat(x+4,y+4)-flat(x-4,y-4))*.5;
    let l=1+g*.115+grain[i]*.13+Math.min(0,h[i])*.028;l=Math.max(.3,Math.min(1.28,l));
    d[i*4]=214*l;d[i*4+1]=176*l;d[i*4+2]=124*l}
  sc.putImageData(img,0,0,x0,y0,x1-x0,y1-y0)}
function press(cx,cy,r,D){const q=r*1.9;
  const x0=Math.max(0,cx-q|0),x1=Math.min(W-1,cx+q+1|0),y0=Math.max(0,cy-q|0),y1=Math.min(H-1,cy+q+1|0);
  for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const d=Math.hypot(x-cx,y-cy)/r,i=y*W+x;
    if(d<1)h[i]=Math.min(h[i],-D*(1-d*d));
    else if(d<1.9&&h[i]>-.05)h[i]=Math.max(h[i],D*.3*Math.sin((d-1)/.9*Math.PI))}
  light(x0-1,y0-1,x1+2,y1+2)}
// ---------- sound: plucked tongues, the same pitches for both voices
let ac=null;
function pluck(f,voice,g=.22){if(!$('snd').checked)return;
  ac=ac||new(window.AudioContext||window.webkitAudioContext)();if(ac.state==='suspended')ac.resume();
  const t=ac.currentTime+.01,out=ac.createStereoPanner();out.pan.value=voice==='A'?-.45:voice==='B'?.45:0;out.connect(ac.destination);
  const parts=voice==='B'?[[1,1,2.2],[2,.35,.9],[3,.16,.5]]:[[1,1,1.7],[5.4,.16,.22],[2,.1,.8]];
  for(const[m,a,d]of parts){const o=ac.createOscillator(),v=ac.createGain();o.frequency.value=f*m;o.type=voice==='B'?'triangle':'sine';
    v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(g*a,t+.006);v.gain.exponentialRampToValueAtTime(.0004,t+d);
    o.connect(v).connect(out);o.start(t);o.stop(t+d+.05)}}
function tick(){pluck(110,'',.1)}
const SCALE=[0,2,4,7,9];
function pitches(list){const s=list.slice().sort((a,b)=>b[1]-a[1]||a[0]-b[0]),n=s.length,m=Math.min(n-1,16),o={};
  s.forEach((p,i)=>{const d=n>1?Math.round(i/(n-1)*m):0;o[key(...p)]=196*2**((SCALE[d%5]+12*(d/5|0))/12)});return o}
// ---------- state
let R=2,C=3,mir={},run=0,busy=false,marks=[],finger=null,lines,cross,uniq,events,own=$('own');
own.value=POEM;
for(const id of['R','C'])for(let i=2;i<=9;i++)$(id).add(new Option(i,i));
$('R').value=2;$('C').value=3;
const unit=()=>Math.min((W-110)/(2*C),(H-110)/(2*R));
const at=(x,y)=>{const u=unit();return[W/2+(x-C)*u,H/2+(y-R)*u]};
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const textLines=()=>own.value.split('\n').map(s=>s.trim()).filter(Boolean);
function overlay(){oc.clearRect(0,0,W,H);const u=unit();
  for(const k in mir){const[x,y]=at(...k.split(',').map(Number)),v=mir[k]==='v';oc.lineCap='round';
    for(const[c,w]of[['#4a2c12',Math.max(4,u*.13)],['#8a5a2c',Math.max(1.5,u*.05)]]){oc.strokeStyle=c;oc.lineWidth=w;oc.beginPath();
      oc.moveTo(x-(v?0:u*.62),y-(v?u*.62:0));oc.lineTo(x+(v?0:u*.62),y+(v?u*.62:0));oc.stroke()}}
  const r=Math.max(5,Math.min(13,u*.15));
  for(const m of marks){const[x,y]=at(...m.p);
    for(const v of m.v){oc.fillStyle=v==='A'?'#b3471b':v==='B'?'#22577a':'#3b2a1c';oc.beginPath();
      if(v==='A')oc.arc(x,y,r,Math.PI/2,Math.PI*1.5);else if(v==='B')oc.arc(x,y,r,-Math.PI/2,Math.PI/2);else oc.arc(x,y,r*.6,0,7);oc.fill()}}
  if(finger){oc.fillStyle='#2f211766';oc.beginPath();oc.arc(finger[0],finger[1],Math.max(6,u*.17),0,7);oc.fill()}}
function layout(){
  lines=trace(R,C,mir);const one=lines.length===1;
  if(one)lines[0]=chooseStart(lines[0],R,C,mir);
  const w=[];lines.forEach((l,li)=>l.forEach((p,pi)=>{if(isCross(p,R,C,mir))w.push({p,li,pi})}));
  const ids=canon(w.map(e=>e.p));events=w.map((e,i)=>({...e,id:ids[i],voice:one?(i%2?'B':'A'):''}));
  const s={};cross=w.map(e=>e.p).filter(p=>!s[key(...p)]&&(s[key(...p)]=1));
  const n=cross.length,t=textLines();uniq=pitches(cross);
  const box=$('poem');box.textContent='';
  const head=()=>{const d=document.createElement('div');d.className='who';d.innerHTML='<span class="A">First voice</span><span class="B">Second voice</span>';box.append(d)};
  let m=lines.length+(one?' line, ':' lines, ')+n+' crossings. ';
  if(!one)m+='No single story yet. Try other numbers, or lay a twig where two lines meet.';
  if(one&&n&&t.length===n){head();events.forEach(e=>{const d=document.createElement('div');d.className='ln '+e.voice;d.textContent=t[e.id];box.append(d);e.el=d})}
  else if(one&&n){m+='Write '+n+' lines of text below and it will weave them.';
    for(const v of['A','B']){const h2=document.createElement('div');h2.className=v;h2.textContent=v==='A'?'First voice':'Second voice';
      const d=document.createElement('div');d.className='order '+v;events.filter(e=>e.voice===v).forEach(e=>{const s=document.createElement('span');s.textContent=e.id+1;d.append(s,' ');e.el=s});box.append(h2,d)}}
  $('msg').textContent=m}
function curve(path){ // smooth closed line sampled evenly; remembers where each vertex falls
  const n=path.length,P=path.map(p=>at(...p)),out=[],idx=[];
  for(let i=0;i<n;i++){const a=P[(i+n-1)%n],b=P[i],c=P[(i+1)%n];
    const s=[(a[0]+b[0])/2,(a[1]+b[1])/2],e=[(b[0]+c[0])/2,(b[1]+c[1])/2],k=Math.max(8,Math.ceil(unit()*1.42/1.5));
    for(let j=0;j<k;j++){const t=j/k,q=1-t;if(j===(k>>1))idx[i]=out.length;
      out.push([q*q*s[0]+2*q*t*b[0]+t*t*e[0],q*q*s[1]+2*q*t*b[1]+t*t*e[1]])}}
  out.push(out[0]);return{out,idx}}
async function wind(my){ // sand drifts to the right and settles
  finger=null;let any=false;for(let i=0;i<h.length;i+=7)if(h[i]){any=true;break}
  if(!any&&!marks.length)return;
  for(let f=0;f<80&&run===my;f++){const g=new Float32Array(W*H);
    for(let y=1;y<H-1;y++)for(let x=3;x<W-1;x++){const i=y*W+x,s=i-1-((f+y*7)%3===0?1:0);
      g[i]=(h[i]*.42+h[s]*.3+h[s-W]*.12+h[s+W]*.12)*.985}
    h=g;light(1,1,W,H);oc.globalAlpha=1;if(f===10)marks=[];if(f<11)overlay();await wait(28)}
  if(run!==my)return;h.fill(0);marks=[];light(1,1,W,H);overlay()}
async function draw(){
  const my=++run;await wait(40);await wind(my);if(run!==my)return;layout();overlay();
  const u=unit(),rf=Math.max(3.2,Math.min(11,u*.105)),D=rf*.75;
  for(let r=0;r<R;r++)for(let c=0;c<C;c++){if(run!==my)return;const[x,y]=at(2*c+1,2*r+1);press(x,y,rf*1.15,D*1.1);tick();await wait(Math.min(130,1600/(R*C)))}
  await wait(350);
  const per=+$('pace').value*1000;
  for(let li=0;li<lines.length;li++){
    const{out,idx}=curve(lines[li]),ev={};events.filter(e=>e.li===li).forEach(e=>ev[idx[e.pi]]=e);
    const beats=Math.max(1,Object.keys(ev).length),total=per*beats;let i=0,t0=performance.now();
    while(i<out.length){if(run!==my)return;
      const to=Math.min(out.length,Math.ceil((performance.now()-t0)/total*out.length)+1);
      for(;i<to;i++){press(out[i][0],out[i][1],rf,D);finger=out[i];const e=ev[i];
        if(e){pluck(uniq[key(...e.p)],e.voice);let m=marks.find(m=>key(...m.p)===key(...e.p));if(!m)marks.push(m={p:e.p,v:[]});m.v.push(e.voice||'-');
          if(e.el){e.el.classList.add('on');events.forEach(q=>q.el&&q.el.classList.toggle('echo',q.id===e.id&&q.el.classList.contains('on')&&m.v.length===2))}}}
      overlay();await new Promise(r=>setTimeout(r,16))}}
  finger=null;events.forEach(q=>q.el&&q.el.classList.remove('echo'));overlay();
  if(lines.length===1)$('msg').textContent='One line, '+cross.length+' crossings. Each voice has said everything once.'}
async function reset(){const my=++run;await wait(40);layout();await wind(my);if(run===my){layout();overlay()}}
$('draw').onclick=draw;$('wind').onclick=reset;
for(const id of['R','C'])$(id).onchange=()=>{R=+$('R').value;C=+$('C').value;mir={};$('pace').value=cross&&(2*R*C-R-C)===textLines().length?'1.9':'.55';reset()};
own.oninput=()=>{if(!marks.length)layout()};
$('over').onclick=ev=>{const b=$('over').getBoundingClientRect(),px=(ev.clientX-b.left)*W/b.width,py=(ev.clientY-b.top)*H/b.height,u=unit();
  const fx=(px-W/2)/u+C,fy=(py-H/2)/u+R;let best=null,bd=.75;
  for(let x=1;x<2*C;x++)for(let y=1;y<2*R;y++)if((x+y)%2){const d=Math.hypot(x-fx,y-fy);if(d<bd){bd=d;best=key(x,y)}}
  if(!best)return;const m=mir[best];if(!m)mir[best]='v';else if(m==='v')mir[best]='h';else delete mir[best];reset()};
light(1,1,W,H);layout();overlay();
