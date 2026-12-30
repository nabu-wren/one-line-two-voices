"""The snake on the Ur seal: one line on a 9 x 5 grid, cut at the middle of the right side."""
import sys,math
from sona import trace,cross,canon
from sympy import Matrix
from sympy.polys.matrices import DomainMatrix
from sympy import ZZ
from PIL import Image,ImageDraw
R,C=5,9
ls=trace(R,C);assert len(ls)==1
p=ls[0];cr=cross(R,C)
k=p.index((18,5));p=p[k:]+p[:k]
if p[1]!=(17,6): p=[p[0]]+p[1:][::-1]
assert p[1]==(17,6) and p[-1]==(17,4)
def slash(i,path):  # direction through vertex i: '/' or '\\'
    a,b=path[i-1],path[(i+1)%len(path)];return '/' if (b[0]-a[0])*(b[1]-a[1])<0 else '\\'
def over(c,flips): # which strand is on top
    n='/' if c[0]%2==0 else '\\'
    return {'/':'\\','\\':'/'}[n] if c in flips else n
def det(flips):
    seq=[(q,slash(i,p)==over(q,flips)) for i,q in enumerate(p) if q in cr]
    n=len(cr);cid={c:i for i,c in enumerate(sorted(cr))};arc=0;rows=[[0]*n for _ in range(n)]
    for q,o in seq:
        if o: rows[cid[q]][arc%n]+=2
        else:
            rows[cid[q]][arc%n]-=1;arc+=1;rows[cid[q]][arc%n]-=1
    assert arc==n
    return abs(int(DomainMatrix([r[:-1] for r in rows[:-1]],(n-1,n-1),ZZ).charpoly()[-1])) if n<20 else abs(int(DomainMatrix([[ZZ(v) for v in r[:-1]] for r in rows[:-1]],(n-1,n-1),ZZ).convert_to(__import__('sympy').QQ).det()))
def runs(flips):
    s=[slash(i,p)==over(q,flips) for i,q in enumerate(p) if q in cr];return sum(s[i]==s[i-1] for i in range(len(s)))
E2={(13,8),(14,9)};E3=E2|{(17,8)}
for name,f in(('regular',set()),('two swapped',E2),('three swapped',E3)): print(name,'determinant',det(f),'non-alternating steps',runs(f),flush=True)
# ---- drawing
def draw(flips,fn,S=3,u=46):
    ox,oy=95,150;W,H=int((18*u+2*ox+130)*S),int((10*u+oy+95)*S)
    im=Image.new('RGB',(W,H),'#1b2f5e');d=ImageDraw.Draw(im)
    at=lambda x,y:((ox+x*u)*S,(oy+y*u)*S)
    import random;rnd=random.Random(3)
    for _ in range(900):
        x,y=rnd.random()*W,rnd.random()*H;r=rnd.choice([1,1,2,3])*S*.5
        d.ellipse((x-r,y-r,x+r,y+r),fill=rnd.choice(['#223a70','#17284f','#2a447d','#8f7d3f']))
    V=[at(*q) for q in p];pts=[];pos={}
    def quad(a,b,c,n=40): return [((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in(i/n for i in range(n))]
    mid=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
    head=quad(at(19.35,-.2),at(19.55,3.4),at(18,5),90)
    pts+=head;pos['neck']=len(pts);pts+=quad(at(18,5),mid(at(18,5),V[1]),mid(V[0],V[1]),20)
    for i in range(1,len(V)):
        a=mid(V[i-1],V[i]);nxt=V[(i+1)%len(V)];b=mid(V[i],nxt)
        pos[i]=len(pts)+20;pts+=quad(a,V[i],b)
    pos['tail']=len(pts);tail=quad(mid(V[-1],V[0]),at(19.7,6.7),at(19.4,8.6),70)+quad(at(19.4,8.6),at(19.25,9.7),at(18.1,10.4),40);pts+=tail
    N=len(pts)
    def band(i0,i1,trim=0):
        for w,c in((23,'#101c3a'),(18,'#d9b45b'),(11,'#8a6424'),(7,'#efd58a')):
            k=trim if c=='#101c3a' else 0
            for j in range(max(0,i0+k),min(N,i1-k)):
                t=1 if j<N-70 else max(.18,(N-j)/70);r=w*t*S/2;x,y=pts[j];d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    # denser points for smoothness
    dense=[]
    for j in range(N-1):
        for t in(0,.25,.5,.75): dense.append((pts[j][0]*(1-t)+pts[j+1][0]*t,pts[j][1]*(1-t)+pts[j+1][1]*t))
    pts[:]=dense;pos={k:v*4 for k,v in pos.items()};N=len(pts)
    band(0,N)
    for i in range(1,len(p)):
        if p[i] in cr and slash(i,p)==over(p[i],flips): band(pos[i]-62,pos[i]+62,26)
    band(pos['neck']-70,pos['neck']+40,22)
    # head, eye, tongue, and the bird that sits on it
    x,y=at(19.35,-.2);s=S
    d.line((x,y-14*s,x-2*s,y-26*s),fill='#c8553d',width=2*s)
    d.ellipse((x-15*s,y-17*s,x+15*s,y+17*s),fill='#101c3a');d.ellipse((x-12*s,y-14*s,x+12*s,y+14*s),fill='#d9b45b')
    for e in(-5,5): d.ellipse((x+e*s-2*s,y-6*s,x+e*s+2*s,y-2*s),fill='#101c3a')
    bx,by=x+1*s,y-46*s
    d.line((bx-4*s,by+10*s,bx-5*s,y-13*s),fill='#f0e2bd',width=2*s);d.line((bx+4*s,by+10*s,bx+5*s,y-13*s),fill='#f0e2bd',width=2*s)
    d.polygon([(bx+10*s,by-2*s),(bx+25*s,by-26*s),(bx+31*s,by-21*s),(bx+16*s,by+8*s)],fill='#b98a54')
    d.ellipse((bx-19*s,by-13*s,bx+19*s,by+13*s),fill='#c99a62');d.ellipse((bx-28*s,by-22*s,bx-7*s,by-1*s),fill='#c99a62')
    d.polygon([(bx-26*s,by-14*s),(bx-41*s,by-16*s),(bx-26*s,by-9*s)],fill='#f0e2bd')
    d.ellipse((bx-22*s,by-15*s,bx-18*s,by-11*s),fill='#101c3a')
    for q in range(3): d.arc((bx-8*s+q*5*s,by-8*s,bx+10*s+q*4*s,by+9*s),20,110,fill='#7d5930',width=2*s)
    for q in flips:
        x,y=at(*q);r=22*S;d.ellipse((x-r,y-r,x+r,y+r),outline='#ff7a59',width=int(2.5*S))
    im.resize((W//2,H//2),Image.LANCZOS).save(fn)
draw(E3,'snake.png')
