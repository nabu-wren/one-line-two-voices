"""Mirror curves on an R x C grid of dots -> closed lines, crossings, Gauss words."""
import sys, itertools
def trace(R,C,mir={}):
    # points (x,y): one odd one even; dots at odd,odd. mir: {(x,y): 'h'|'v'}
    W,H=2*C,2*R
    def refl(x,y,dx,dy):
        m=mir.get((x,y))
        if x in(0,W): m='v'
        if y in(0,H): m='h'
        if m=='v': return -dx,dy
        if m=='h': return dx,-dy
        return dx,dy
    pts=[(x,y) for x in range(W+1) for y in range(H+1) if (x+y)%2]
    seen=set(); lines=[]
    for p in pts:
        for d in((1,1),(1,-1),(-1,1),(-1,-1)):
            q=(p[0]+d[0],p[1]+d[1])
            if not(0<=q[0]<=W and 0<=q[1]<=H) or frozenset((p,q)) in seen: continue
            path=[];x,y=p;dx,dy=d
            while True:
                nx,ny=x+dx,y+dy
                e=frozenset(((x,y),(nx,ny)))
                if e in seen: break
                seen.add(e); path.append((x,y)); x,y=nx,ny; dx,dy=refl(x,y,dx,dy)
            lines.append(path)
    return lines
def cross(R,C,mir={}):
    return {(x,y) for x in range(1,2*C) for y in range(1,2*R) if (x+y)%2 and (x,y) not in mir}
def word(path,cr): return [p for p in path if p in cr]
def canon(w):
    ids={};return [ids.setdefault(p,len(ids)) for p in w]
if __name__=='__main__':
    import string
    L=string.ascii_uppercase+string.ascii_lowercase
    for R,C in((1,2),(1,3),(2,3),(2,5),(3,4),(3,5),(4,5)):
        ls=trace(R,C);cr=cross(R,C)
        w=canon(word(ls[0],cr))
        s=''.join(L[i] for i in w)
        par=all(sum(1 for i,c in enumerate(w) if c==k and i%2==0)==1 for k in set(w))
        print(R,C,len(ls),len(cr),s,'odd:',s[::2],'even:',s[1::2],par)
    # all distinct forms of 2x3 by start/direction
    w=word(trace(2,3)[0],cross(2,3)); S=set()
    for v in(w,w[::-1]):
        for i in range(14): S.add(''.join(L[k] for k in canon(v[i:]+v[:i])))
    print(sorted(S))
