"""The lamp lid from Tello (Louvre AO 12843): a 4 x 2 grid, so two lines. One is opened into two heads."""
from sona import trace,cross
from PIL import Image,ImageDraw
import random
R,C=2,4
ls=trace(R,C);cr=cross(R,C)
snake=next(l for l in ls if (1,0) in l and (0,1) in l);ring=next(l for l in ls if l is not snake)
k=snake.index((1,0));snake=snake[k:]+snake[:k]
if snake[1]!=(2,1): snake=[snake[0]]+snake[1:][::-1]
print('lines',len(ls),'crossings',len(cr));print('head to head:',snake);print('ring:',ring)
# what I read on the photograph: from the left head to the right head
read=[(1,0),(2,1),(3,2),(4,3),(5,4),(6,3),(7,2),(8,1),(7,0),(6,1),(5,2),(4,3),(3,4),(2,3),(1,2),(0,1)]
print('same path as read on the photo:',snake==read or [snake,read])
S,u=3,78;ox,oy=150,175;W,H=int((8*u+ox+90)*S),int((4*u+oy+85)*S)
im=Image.new('RGB',(W,H),'#e9e4d8');d=ImageDraw.Draw(im)
at=lambda x,y:((ox+x*u)*S,(oy+y*u)*S)
d.rounded_rectangle((ox*S-62*S,oy*S-58*S,W-42*S,H-38*S),90*S,fill='#4b544c')
def quad(a,b,c,n=160): return [((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in(i/n for i in range(n))]
mid=lambda a,b:((a[0]+b[0])/2,(a[1]+b[1])/2)
G=('#1c2a22','#7fa386','#4d7257');O=('#1c2a22','#d6a24a','#9a6c23')
def band(pts,i0,i1,col,trim=0):
    for w,c in((48,col[0]),(41,col[2]),(33,col[1])):
        k=trim if w==48 else 0
        for j in range(max(0,i0+k),min(len(pts),i1-k)):
            x,y=pts[j];r=w*S/2;d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    for j in range(max(0,i0),min(len(pts),i1)):
        if j%26==0: x,y=pts[j];d.ellipse((x-5*S,y-5*S,x+5*S,y+5*S),fill=col[2])
for y in(1,3):
    for x in(1,3,5,7): cx,cy=at(x,y);d.ellipse((cx-24*S,cy-24*S,cx+24*S,cy+24*S),fill='#2f3731')
V=[at(*q) for q in snake];a=[];pa={}
a+=quad(at(-.45,-1.25),at(-.3,.35),mid(at(1,0),at(0.1,.5)),260);a+=quad(mid(at(1,0),at(.1,.5)),V[0],mid(V[0],V[1]))
nk=300
for i in range(1,len(V)-1): pa[i]=len(a)+80;a+=quad(mid(V[i-1],V[i]),V[i],mid(V[i],V[i+1]))
a+=quad(mid(V[-2],V[-1]),at(-.05,1.1),at(.55,.4));a+=quad(at(.55,.4),at(1.25,-.4),at(1.2,-1.4),260)
V2=[at(*q) for q in ring];b=[];n=len(V2);pb={}
for i in range(n): pb[i]=len(b)+80;b+=quad(mid(V2[i-1],V2[i]),V2[i],mid(V2[i],V2[(i+1)%n]))
band(a,0,len(a),G);band(b,0,len(b),O)
def tops(path,pts,pos,col):
    for i in pos:
        q=path[i]
        if q in cr:
            p0,p1=path[i-1],path[(i+1)%len(path)];down=(p1[0]-p0[0])*(p1[1]-p0[1])>0
            if down==(q[1]==2): band(pts,pos[i]-72,pos[i]+72,col,30)
tops(snake,a,pa,G);tops(ring,b,pb,O)
band(a,130,430,G,20)
k=ring.index((2,1));band(b,pb[k]-72,pb[k]+72,O,30)
for h,s in((a[0],1),(a[-1],1)):
    x,y=h;d.ellipse((x-31*S,y-38*S,x+31*S,y+36*S),fill=G[0]);d.ellipse((x-27*S,y-34*S,x+27*S,y+32*S),fill=G[1])
    for e in(-1,1): d.ellipse((x+e*17*S-5*S,y-1*S,x+e*17*S+5*S,y+9*S),fill=G[0])
    for q in(0,7,14): d.arc((x-15*S,y-27*S+q*S,x+15*S,y-9*S+q*S),200,340,fill=G[2],width=2*S)
im.resize((W//2,H//2),Image.LANCZOS).save('lamp.png')
