"""A 1920 by 1080 stage for the mathematics film. Shared timings and diagrams."""
import bisect,math,random
from functools import lru_cache
import cairo
import numpy as np
import mathematics as v
import ai_history_film as h
import motifs as m
from motifs import CJK,LAT,P,G,B,M,path,dot,ink,ease,word,circ
from mathematics import glow,caption,CREAM,AZURE,GOLD,DATA,n
from calendar_axis import Ruler
from lightning import halo,nova
from math import sin,cos,pi
from wide_history import glow as title

W,H=1920,1080
axis=Ruler(DATA,740.,793.,1040.,23)
@lru_cache(2)
def ground(cold):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H)
    c=cairo.Context(s)
    c.set_source_surface(h.background('cold' if cold else 'warm'),0,0)
    c.paint()
    rng=random.Random(47)
    for i in range(399):
        dot(c,rng.uniform(0,W),rng.uniform(0,H),rng.uniform(.37,2.18),B if cold or i%3==0 else P,rng.uniform(.1,.56))
    c.translate(960,540);c.rotate(-.32)
    for i in range(-18,19):
        path(c,[(i*66+89*cos(.08*j-.17*i),j*22) for j in range(-49,50)],P,.041,1.5)
    for i in range(-15,16):
        path(c,[(j*20,74*i+85*sin(.071*j+.22*i)) for j in range(-60,61)],B if cold else P,.043,1.42)
    return s

def sky(c,t,blue=False):
    c.set_source_surface(ground(blue),0,0);c.paint()
    for j in range(54):
        x=(1561.53*j+23*sin(t*.24+j))%W
        y=(137.41*j-(5+j%5*5)*t)%H
        dot(c,x,y,.77*(1+j%3),B if blue or j%5==0 else G,.19+.16*cos(t*1.2+j*103),.73)
    for j in range(14):
        x=(1431.2*j-(135+43*(j%9))*t)%(W+260)-260
        y=131+(j*407.9)%921
        path(c,[(x,y),(x+73+22*(j%8),y)],P,.068,1.1)

def project(indices,cur,ov):
    xx=axis.project(indices,cur,ov)
    den=max(485,v.ps(cur),v.peak[math.floor(cur)])
    yy=870-(448+203*ov)*(np.maximum(v.ps(indices),0)/den)**(1.12+.08*ov)
    return xx,yy

def curve(c,t,cur,ov=0):
    ids=np.arange(0,cur,1/12)
    points=list(zip(*project(np.append(ids,cur),cur,ov)))
    v.line_glow(c,points)
    x,y=points[-1]
    axis.draw(c,cur,ov,940)
    pts=list(zip(*project(np.arange(int(cur)+1),cur,ov)))
    for b,(bx,by) in zip(DATA,pts[1:]):
        col=AZURE if b['power']==0 else G if b['power']>=140 else P
        dot(c,bx,by,3.3+min(6.5,b['power']*.016),col,.99,.71)
    halo(c,x,y,128+11*sin(t*2),G,.86);halo(c,x,y,39,P,.98)
    c.set_source_surface(h.streak_surface('#ffd978'),x-450,y-12);c.paint_with_alpha(.84)
    dot(c,x,y,7.3,P)
    return x,y,pts,points

key=[6,8,10,12,18,19,35,37,43,45,46,51]
def names(c,t,cur,ov,pts,points):
    # Leave room above the curve even for annotations on the crowded early months.
    xs,ys=zip(*points)
    selected=[k for k in key if k<=cur and t>=DATA[k-1]['out']]
    if cur<8:selected=[i for i in (1,3,6) if i<=cur and t>=DATA[i-1]['out']]
    boxes=[]
    for k in selected:
        b=DATA[k-1]
        x,y=pts[k]
        width=min(174,len(b['label'])*25)
        tx=max(719+width/2,x-width/2-44)
        ty=min(y-31,np.interp(tx+width/2+9,xs,ys)-32)
        for xx,yy,w in boxes:
            ty=min(yy-42*ease(((w+width)/2+64-abs(tx-xx))/44),ty)
        a=ease((t-b['out'])/.5)*ease((ty-352+ov*224)/56)
        boxes.append((tx,ty,width))
        if a<.003:continue
        col=G if b['power']>=210 else P
        elbow=min(max(x,tx-width/2+5),tx+width/2)
        path(c,[(x,y-6),(elbow,ty+10)],col,.52*a,1.42)
        word(c,b['label'],tx,ty,25,col,.9*a,CJK,width)

def page(c,b,t,x,y):
    local=t-b['start']
    a=ease(local/.42)*(1-ease((t-b['out']+.38)/.37))
    col=G if b['power'] else AZURE
    path(c,[(655,79),(655,999)],P,.25,1.2)
    i=b['i']
    caption(c,b['area'],78,120,29,col,a,True)
    caption(c,f'{i+1:02}   /   {n}',588,120,25,CREAM,.77*a,False,'right',LAT)
    path(c,[(78,151),(590,151)],col,.53*a,1.6)
    title(c,b['label'],75,233,50,a,'#fff2d7',True)
    fly=ease((t-b['hit']+.93)/.93)
    diminish=.93*ease(fly*16)*(1-ease((t-b['hit']-.09)/.55))
    # A copy of the diagram travels from the folio into the curve.
    def miniature(cx,cy,r,alpha):
        if alpha<.012:return
        c.save();c.rectangle(cx-r-3,cy-r-3,2*r+6,2*r+6);c.clip()
        if alpha<.996:c.push_group()
        m.draw(c,b['motif'],cx,cy,r,local,ease(local/(b['hit']-b['start'])))
        if alpha<.996:c.pop_group_to_source();c.paint_with_alpha(alpha)
        c.restore()
    miniature(334,479,198,a*(1-diminish))
    for j,line in enumerate(h.wrap(b['explanation'],16)):
        caption(c,line,77,747+j*48,32,CREAM,a)
    if i==0:duration='2026 年的第 6 天'
    elif b['day']==DATA[i-1]['day']:duration='同日公布'
    else:duration='相隔 '+str((b['day']-DATA[i-1]['day']).days)+' 天'
    caption(c,duration,78,973,27,CREAM,.71*a)
    path(c,[(335,964),(589,964)],P,.3*a,1.3)
    px=335+254*ease(local/b['span'])
    path(c,[(335,964),(px,964)],col,.88*a,2.3)
    dot(c,px,964,3,col,a,.67)
    title(c,'2026.'+b['date'].replace('-','.'),1841,166,92,a,'#f9e9cc',align='right')
    caption(c,'AI 数学  /  2026',1840,220,25,P,.67*a,False,'right')
    face=CJK if any('\u4e00'<=q<='\u9fff' for q in b['display']) else LAT
    word(c,b['display'],977,169,72,col,a,face,480)
    path(c,[(742,204),(1212,204)],col,.57*a,1.43)
    for j,line in enumerate(b['notes']):
        alpha=ease((local-.17*j-.27)/.4)*a
        word(c,line,977,258+48*j+(1-alpha)*12,30,col if j==0 else CREAM,alpha,CJK,495)
    if 0<fly<1:
        u=fly
        miniature(334*(1-u)+x*u,479*(1-u)+y*u-102*sin(pi*u),198-189*u,1-.58*u)
    if i>=3:
        for j,old in enumerate(reversed(DATA[i-3:i])):
            by=691+j*63
            alpha=.67*a*ease((by-y-155)/48)
            caption(c,old['date'].replace('-','.'),1571,by,22,G,alpha,False,'left',LAT)
            word(c,old['label'],1749,by,25,CREAM,alpha,CJK,202)
    return a

def node(c,t,b):
    sky(c,t,not b['power'])
    cur=b['i']+ease((t-b['start'])/(b['hit']-b['start']))
    x,y,pts,points=curve(c,t,cur)
    names(c,t,cur,0,pts,points)
    a=page(c,b,t,x,y)
    dt=t-b['hit']
    power=b['power']
    if power:nova(c,x,y,dt,power,43+b['i'])
    else:halo(c,x,y,144,AZURE,.61)
    if dt>=0:
        alpha=a*ease(dt/.52)
        col=G if power else AZURE
        if power:
            r=18+(91+power*.47)*(1-math.exp(-dt*2.47))
            circ(c,x,y,r,col,max(0,.85-dt*.63),2.8)
        path(c,[(x+8,y+7),(x+40,y+37),(x+89,y+37)],P,.81*alpha,1.6)
        word(c,b['label'],x+174,y+86,35,CREAM,alpha,CJK,293)
        if power>=140:word(c,'◆  '+b['area'],x+174,y+134,24,col,.95*alpha,CJK,283)

def cut(c,b,t):
    k=b['cut'];u=t-b['out'];q=ease(u/(b['hold']*.76))
    blue=k in ['rh','ns','arith','exotic']
    sky(c,t,blue)
    col=AZURE if blue else G
    a=ease(u/.56)
    head,expr,lead,tail,foot=v.CUTTEXT[k]
    caption(c,'2026.'+b['date'].replace('-','.')+'     /     '+b['area'],100,185,31,col,a)
    title(c,head,96,324,62,a,'#fff2d7',True)
    caption(c,expr,100,425,47,col,a,False,'left',CJK if '个' in expr or '组' in expr else LAT)
    path(c,[(101,487),(824,487)],col,.46*a,1.6)
    caption(c,lead,100,606,39,CREAM,ease((u-.3)/.67))
    for j,line in enumerate(h.wrap(tail,19)):
        caption(c,line,100,690+53*j,34,CREAM,ease((u-1.37)/.79))
    caption(c,foot,100,913,27,col,ease((u-2.25)/.82))
    c.save()
    if k in ('rh','ns','wall'):
        c.translate(1398,534);scale=.87 if k=='rh' else .88
        c.scale(scale,scale);c.translate(-540,-905 if k=='rh' else -871)
        dict(rh=v.zero_line,ns=v.swirls,wall=v.wall)[k](c,u,q)
    else:
        halo(c,1394,539,513,col,.105)
        m.draw(c,b['motif'],1394,539,457*(.87+.13*ease(u*.81)),u*1.13,ease(u/3.7))
    c.restore()

def intro(c,t):
    sky(c,t);a=ease(t/.7)
    title(c,'2026',92,368,157,a,'#fff2dc')
    title(c,'AI 数学这一年',90,505,88,a,'#ffd47e',True)
    path(c,[(94,579),(699,579)],G,.53*a,1.3)
    caption(c,'从一道整除题，到开创新的数学工具',96,677,36,P,ease((t-.88)/.72))
    caption(c,'曲线按事件推进，光点越亮，代表影响越大。',96,909,27,CREAM,.71*a)
    f=ease((t-.4)/3.6)
    pts=[]
    for j in range(int(480*f)+1):
        u=j/480
        pts.append((864+924*u,854-618*(.14*u+.86*(v.ps(u*n)/v.ps(n))**1.91)))
    v.line_glow(c,pts)
    for j in range(0,len(pts),9):dot(c,*pts[j],4,P,.87,.69)
    halo(c,*pts[-1],141,G,.97);dot(c,*pts[-1],7,P)
    path(c,[(863,883),(1788,883)],P,.45*a,1.1)
    caption(c,'01.01',864,941,31,P,.78*a,False,'left',LAT)
    caption(c,'12.16',1788,941,31,P,.78*a,False,'right',LAT)

def overview(c,t):
    sky(c,t)
    u=t-v.end;ov=ease(u/2.5)
    x,y,pts,points=curve(c,t,n,ov)
    names(c,t,n,ov,pts,points)
    a=ease((u-1.)/1.05)
    title(c,'2026.12.16',66,173,90,a,'#fff2d7')
    title(c,'数学，走了多远？',66,313,56,a,'#ffde9c',True)
    path(c,[(66,377),(632,377)],G,.52*a,1.5)
    for j,(l,r) in enumerate([('单位距离反例  →  千禧年难题','111 天'),('千禧年难题  →  黎曼猜想','73 天'),('黎曼猜想  →  欧氏张量几何','4 天'),('欧氏张量几何  →  算术张量几何','18 天')]):
        alpha=ease((u-3.4-1.89*j)/.52)
        caption(c,l,66,464+j*85,30,CREAM,alpha)
        title(c,r,629,464+j*85,40,alpha,'#ffcd73',True,'right')
    caption(c,'OpenAI 数学目录收录 752 份手稿，分为 380 组。',66,879,26,P,.95*a)
    caption(c,'机器核查、同行评议与授奖分别进行。',66,954,25,P,.7*a)

def frame(t):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H)
    c=cairo.Context(s);c.set_line_cap(cairo.LINE_CAP_ROUND)
    edge=1.
    if t<v.BASE:
        intro(c,t);edge=ease(t/.32)*ease((v.BASE-t)/.48)
    elif t>=v.end:
        overview(c,t);edge=ease((v.duration-t)/1.55)
    else:
        b=DATA[bisect.bisect_right(v.times,t)-1]
        if b['hold'] and t>=b['out']:
            cut(c,b,t)
            edge=.27+.73*min(ease((t-b['out'])/.32),ease((b['end']-t)/.32))
        else:
            node(c,t,b)
            if b['hold']:edge=.27+.73*ease((b['out']-t)/.32)
            if b['i']==0 or DATA[b['i']-1]['hold']:edge=min(edge,.27+.73*ease((t-b['start'])/.33))
    if edge<1:ink(c,(.023,.016,.01),1-edge);c.paint()
    return s
