"""One extra bar for each landscape close-up. Screen positions are in pixels."""
from math import sin,cos,pi,exp,tau
from itertools import product
from random import Random
import cairo
import ai_history_film as h
from motifs import ZEROS,P,G,B,word,path,dot,ease,circ,LAT
from lightning import halo,nova
from wide_history import glow

rng=Random(722)
dust=[(rng.random()*tau,rng.random(),rng.uniform(.4,1.8)) for i in range(410)]

def critical(c,t):
    x=1330
    k=ease((t-.1)/1.5)
    for i in range(11):
        u=x+111*(i-5)
        path(c,[(u,102),(u,926)],G,.11 if i!=5 else .83,1.4 if i!=5 else 2.6)
    for i in range(11):
        y=926-i*8.12*10
        path(c,[(775,y),(1885,y)],G,.14,1)
    for xx,label in [(775,'0'),(x,'1/2'),(1885,'1')]:
        word(c,label,xx,982,34,G,.91,LAT,90)
    # The final heights use the first positive ordinates of the zeta zeros.
    for i,z in enumerate(ZEROS):
        y=926-z*8.12
        f=ease((t-.18-.028*i)/1.17)
        dx=(1-f)*(330+175*cos(7*i+t))*(-1)**i
        path(c,[(x+dx,y),(x+dx*(1+.42*f),y)],G,.82,2)
        halo(c,x+dx,y,62,P,.7)
        dot(c,x+dx,y,4.9,P,1)
        if i%4==0:
            sign=(-1)**(i//4)
            path(c,[(x+sign*10,y),(x+sign*92,y)],G,.75*f,1.4)
            word(c,f'{z:.6f}',x+sign*190,y+9,26,P,.95*f,LAT,181)
    halo(c,x,927-820*ease((t-1.48)/1.62),172,G,.81*k)
    for i in range(1,5):
        circ(c,x,520,i*117+18*t,G,.13*(1-k),1.8)

def tensor(c,t):
    cx,cy=1325,520
    a=.48+.46*t+.76*ease((t-1.65)/1.45)
    b=.32+.25*sin(1.6*t)
    coords={}
    scale=87+26*ease((t-.1)/.87)+23*ease((t-2.1)/.91)
    for key in product(range(-2,3),repeat=3):
        i,j,k=key
        x=i*cos(a)+k*sin(a)
        z=k*cos(a)-i*sin(a)
        y=j*cos(b)+z*sin(b)
        z=z*cos(b)-j*sin(b)
        m=scale*12/(12-z)
        coords[key]=(cx+m*x,cy+m*y,m/118)
    for r in range(3):
        circ(c,cx,cy,417+36*r,B,.19,1.5)
        for j in range(40):
            theta=j*tau/40+t*(.11+r*.07)*(-1)**r
            x,y=cos(theta),sin(theta)
            d=417+36*r
            path(c,[(cx+d*x,cy+d*y),(cx+(d+9)*x,cy+(d+9)*y)],G,.56,2)
    for key,(x,y,m) in sorted(coords.items(),key=lambda kv:kv[1][2]):
        for j in range(3):
            other=list(key);other[j]+=1
            if tuple(other) not in coords:continue
            u,v,_=coords[tuple(other)]
            f=ease((t-.25-.16*j)/.58)
            col=(G,B,P)[j]
            path(c,[(x,y),(x+(u-x)*f,y+(v-y)*f)],col,.48*m,1.6*m)
            q=(t*1.35+.31*sum(key))%1
            if j==int(t*2)%3:dot(c,x+(u-x)*q,y+(v-y)*q,2.5*m,P,f,1)
        light=exp(-((sum(key)-4*sin(t*2))*.69)**2)
        dot(c,x,y,(3.2+4*light)*m,G if light>.34 else P,.97,.9)
    halo(c,cx,cy,230,B,.49)

def overlay(s,t,bt):
    dt=t-bt['at']
    if not .31<dt<4.52:return
    big=bt['label']=='算术张量几何'
    col=B if big else G
    c=cairo.Context(s)
    fade=ease((dt-.31)/.38)*(1-ease((dt-3.72)/.8))
    c.push_group()
    c.set_source_surface(h.background('warm'),0,0);c.paint()
    halo(c,1330,520,885,col,.17)
    for a,r,w in dust:
        d=1440*((r+.035*dt)%1)**.76
        x=cos(a);y=sin(a)
        dr=1+9*ease((dt-2.8)/.66)
        path(c,[(1330+x*d,520+y*d),(1330+x*(d+dr),520+y*(d+dr))],col,.56,w)
    if bt["label"]=="BSD 秩猜想":
        from december import bsd
        bsd(c,dt)
        c.pop_group_to_source();c.paint_with_alpha(fade)
        return
    (tensor if big else critical)(c,dt-.32)
    nova(c,1330,520,dt-3.52,560 if big else 395,721 if big else 661)
    a=ease((dt-.48)/.42)
    h.text(c,'2026.12.12    /    数学工具' if big else '2026.11.20    /    数学',102,288,33,col,a)
    path(c,[(102,327),(635,327)],col,.59*a,1.6)
    glow(c,bt['label'],97,464,86 if big else 113,a,'#fff1cc',True)
    glow(c,'从张量到数论' if big else '零点，一线',100,596,61,ease((dt-.74)/.56))
    lines=['把研究矩阵乘法的几何工具，','用来研究数之间的代数关系。'] if big else ['黎曼 ζ 函数的非平凡零点，','都在实部为 ½ 的直线上。']
    for i,line in enumerate(lines):
        h.text(c,line,103,711+62*i,38,P,ease((dt-1.04-i*.16)/.4))
    c.pop_group_to_source();c.paint_with_alpha(fade)
