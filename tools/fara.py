"""The snake on a sealing from Fara: a grid five and a half loops wide and three high.
On an a x b rectangle of half-steps with a odd, a line that leaves one corner ends in another."""
from math import gcd
def parts(a,b):
    """Lines on the lattice points of one parity class with corner (0,0): (open, closed), first open path."""
    seen=set();opened=[];closed=0
    def run(x,y,dx,dy):
        p=[(x,y)]
        while True:
            nx,ny=x+dx,y+dy;e=(x+nx,y+ny)
            if e in seen: return p
            seen.add(e);x,y=nx,ny;p.append((x,y))
            if x in(0,a) and y in(0,b): return p
            if x in(0,a): dx=-dx
            if y in(0,b): dy=-dy
    for x,y in((0,0),(a,0),(0,b),(a,b)):
        dx,dy=(1 if x==0 else -1),(1 if y==0 else -1)
        if (x+y)%2==0 and (2*x+dx,2*y+dy) not in seen: opened.append(run(x,y,dx,dy))
    for x in range(a+1):
        for y in range(b+1):
            for dx in(1,-1):
                for dy in(1,-1):
                    if (x+y)%2==0 and 0<=x+dx<=a and 0<=y+dy<=b and (2*x+dx,2*y+dy) not in seen: run(x,y,dx,dy);closed+=1
    return opened,closed
if __name__=='__main__':
    bad=[(a,b) for a in range(1,40,2) for b in range(2,40) if (lambda r:(len(r[0]),r[1])!=(1,(gcd(a,b)-1)//2))(parts(a,b))]
    print('exceptions to "one snake plus (gcd-1)/2 closed rings":',bad)
    o,c=parts(11,6);p=o[0]
    print('Fara 11 x 6: open',len(o),'closed',c,'from',p[0],'to',p[-1],'steps',len(p)-1,'crossings',sum(1 for q in set(p) if 0<q[0]<11 and 0<q[1]<6))
    # my own drawing; the pale part is lost on the sealing and calculated here
    from PIL import Image,ImageDraw
    import random
    S,u=3,62;ox,oy=250,95;W,H=int((11*u+ox+75)*S),int((6*u+2*oy)*S)
    im=Image.new('RGB',(W,H),'#6b3f2a');d=ImageDraw.Draw(im);rnd=random.Random(5)
    for _ in range(1500):
        x,y=rnd.random()*W,rnd.random()*H;r=rnd.choice([1,2,3])*S*.5
        d.ellipse((x-r,y-r,x+r,y+r),fill=rnd.choice(['#744632','#623825','#7b4c37']))
    at=lambda x,y:((ox+x*u)*S,(oy+y*u)*S)
    V=[at(*q) for q in p];pts=[];pos={}
    def quad(a,b,c,n): return [((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in(i/n for i in range(n))]
    mid=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
    pts+=quad(at(-1.05,-.12),at(-.1,-.15),mid(V[0],V[1]),300)
    for i in range(1,len(V)-1):
        pos[i]=len(pts)+80;pts+=quad(mid(V[i-1],V[i]),V[i],mid(V[i],V[i+1]),160)
    pts+=quad(mid(V[-2],V[-1]),at(-.1,6.1),at(-1.5,6.2),300);N=len(pts)
    lost=lambda x,y:(x/S-ox)/u+(6-(y/S-oy)/u)*1.25<3.3 and (y/S-oy)/u>3.9
    def band(i0,i1,trim=0):
        for w,c,f in((38,'#2c1710','#53301f'),(32,'#e2c39a','#94694c'),(25,'#8c5a3a','#7a5039'),(20,'#e2c39a','#94694c'),(11,'#8c5a3a','#7a5039'),(6,'#e2c39a','#94694c')):
            k=trim if w==38 else 0
            for j in range(max(0,i0+k),min(N,i1-k)):
                t=min(1,max(.15,(N-j)/280));r=w*t*S/2;x,y=pts[j];d.ellipse((x-r,y-r,x+r,y+r),fill=f if lost(x,y) else c)
    band(0,N)
    for i in range(1,len(p)-1):
        q=p[i]
        if 0<q[0]<11 and 0<q[1]<6:
            down=(p[i+1][0]-p[i-1][0])*(p[i+1][1]-p[i-1][1])>0
            if down==(q[1]%2==1): band(pos[i]-78,pos[i]+78,32)
    dk='#2c1710';lt='#e2c39a';hx,hy=at(-1.05,-.12);s=S
    P=lambda l:[(hx+x*s,hy+y*s) for x,y in l]
    d.polygon(P([(6,-20),(-26,-23),(-47,-14),(-60,26),(-46,34),(-26,24),(-8,21),(6,19)]),fill=dk);d.polygon(P([(6,-16),(-25,-19),(-43,-11),(-55,24),(-46,29),(-26,19),(-8,17),(6,16)]),fill=lt)
    d.ellipse((hx-29*s,hy-7*s,hx-19*s,hy+3*s),fill=dk)
    tx,ty=hx-42*s,hy+150*s                       # the tortoise
    d.line(P([(-46,30),(-49,48),(-42,72)]),fill=dk,width=3*s)
    for a,b in((-1,-1),(1,-1),(-1,1),(1,1)): d.line([(tx+a*22*s,ty+b*28*s),(tx+a*46*s,ty+b*50*s),(tx+a*50*s,ty+b*28*s)],fill=lt,width=10*s,joint='curve')
    d.ellipse((tx-14*s,ty+46*s,tx+14*s,ty+80*s),fill=dk);d.ellipse((tx-11*s,ty+48*s,tx+11*s,ty+77*s),fill=lt);d.ellipse((tx-3*s,ty+58*s,tx+3*s,ty+64*s),fill=dk)
    d.ellipse((tx-37*s,ty-52*s,tx+37*s,ty+52*s),fill=dk);d.ellipse((tx-33*s,ty-48*s,tx+33*s,ty+48*s),fill=lt)
    for k in(-20,-10,0,10,20): d.line((tx+k*s,ty-(40-abs(k)*.6)*s,tx+k*s,ty+(40-abs(k)*.6)*s),fill='#8c5a3a',width=2*s)
    im.resize((W//2,H//2),Image.LANCZOS).save('fara.png')
