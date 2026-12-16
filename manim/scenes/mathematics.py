"""The 2026 mathematics film. Discrete event positions decongest publication dates.
The vertical scale is an editorial weight, not a count or calibrated capability score.
"""
import bisect,csv,datetime,math,random,os
from functools import lru_cache
from pathlib import Path
import numpy as np,cairo
from scipy.interpolate import PchipInterpolator
import ai_history_film as h
import motifs as m
from lightning import halo,nova
from motifs import G,B,P,M,CJK,LAT,TAU,ease,word,path,ink,dot,circ
from math import sin,cos,pi,sqrt,exp
W,H=1080,1920
CREAM=(.951,.896,.789)
GOLD=(.99,.77,.35)
AZURE=(.59,.81,1.)
ROOT=Path(h.PROJ)
DATA=list(csv.DictReader((ROOT/'math_2026.psv').open(encoding='utf8'),delimiter='|'))
BASE=5.35
cues=[];turns=[];end=BASE;nodes=[0.]
for i,b in enumerate(DATA):
    b['i']=i
    power=int(b['impact']);b['power']=power
    b['notes']=b['details'].split('/')
    b['day']=datetime.date.fromisoformat('2026-'+b['date'])
    b['start']=end
    b['span']=max(5.9,min(8.25,3.5+len(b['explanation'])*.097))+(.48 if power>=150 else 0.)
    b['hit']=end+b['span']*.57
    b['out']=end+b['span']
    b['hold']=dict(unit=9.6,ns=9.1,rh=11.5,wall=6.75,tensor=8.25,exotic=6.7,arith=8.7,sch=7.8).get(b['cut'],0.)
    end=b['out']+b['hold']
    b['end']=end
    cues.append((b['hit'],power or -1))
    turns.append(b['start']+.16)
    if b['hold']:
        cues.append((b['out']+.63,105))
        turns.append(b['out']+b['hold']-.38)
    nodes.append(nodes[-1]+(8.+power**.92 if power else -31.))
n=len(DATA)
ps=PchipInterpolator(np.arange(n+1),nodes)
times=[b['start'] for b in DATA]
duration=round((end+18.1)*30)/30
cues+=[(2.1,65),(end+1.2,97)]
turns+=[end+3.75,end+5.62,end+7.6,end+9.6]
# Glowing typeset number, aligned to its baseline
def glow(c,txt,x,y,size,a=1,color='#f3d194',align='center',bold=False):
    if a<.006:return
    sf,w,hh,base=h.glow_text(txt,int(size),color,bold)
    left=x-w*.5 if align=='center' else (x-w+size*.5 if align=='right' else x-size*.5)
    c.set_source_surface(sf,left,y-base);c.paint_with_alpha(min(1,a))
def caption(c,txt,x,y,size,col=CREAM,a=1,bold=False,align='left',font=CJK):
    h.text(c,txt,x,y,size,col,a,font,bold,align)
@lru_cache(3)
def ground(cold):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s)
    tone='cold' if cold else 'warm'
    c.set_source_surface(h.background(tone),0,0);c.paint()
    rng=random.Random(82)
    for i in range(320):
        x,y=rng.uniform(0,W),rng.uniform(0,H)
        dot(c,x,y,rng.uniform(.3,2.1),B if cold or i%3==0 else P,rng.uniform(.12,.53))
    # Thin arcing geodesics replace server cabinets in the mathematics cut.
    c.save();c.translate(516,960);c.rotate(-.37)
    for k in range(-11,12):
        vec=[]
        for j in range(-60,61):
            t=j/60
            vec.append((k*57+95*cos(4*t-.16*k),1160*t-45*k))
        path(c,vec,AZURE if cold else P,.039,1.6)
    for k in range(-16,17):
        path(c,[(j*22,k*72+74*cos(j*.082+k*.19)) for j in range(-42,43)],P,.032,1.6)
    c.restore()
    return s
def sky(c,t,blue=False):
    c.set_source_surface(ground(blue),0,0);c.paint()
    for j in range(38):
        a=.16+.16*cos(t*1.2+j*103)
        x=(j*1079.19+j**2*11.9+17*sin(t*.28+j))%W
        y=(j*137.41-t*(5+(j%5)*6))%H
        dot(c,x,y,(j%3+1)*.81,B if j%5==0 else G,a,.62)
    if t<end:
        for j in range(18):
            x=(1661.53*j-(135+43*(j%9))*t)%(W+260)-260
            y=165+(j*407.9)%1550
            path(c,[(x,y),(x+63+22*(j%8),y)],P,.081,1.0)
def line_glow(c,points,col=G,w=3.4):
    for ww,alpha in ((55,.022),(30,.057),(16,.093),(9,.17),(w,.96)):
        path(c,points,col,alpha,ww)
    path(c,points,P,.89,w*.5)
def heading(c,b,t):
    local=t-b['start'];u=local/(b['hit']-b['start'])
    a=ease(local/.43)*(1-ease((t-b['out']+.37)/.36))
    a=max(a,.02)
    col=AZURE if b['power']==0 else G
    c.set_line_width(1.25);ink(c,CREAM,.24*a);c.rectangle(40,104,499,658);c.stroke()
    c.select_font_face(CJK);c.set_font_size(26);ew=c.text_extents(b['area']).x_advance+26
    ink(c,(.061,.047,.034),a);c.rectangle(60,84,ew,37);c.fill_preserve();ink(c,col,.9*a);c.set_line_width(1.45);c.stroke()
    caption(c,b['area'],73,112,26,col,a,True)
    word(c,b['label'],288,181,43,CREAM,a,CJK,460)
    f=ease((t-b['hit']+.88)/.88)
    dim=(.83*ease(f*3)*(1-ease((t-b['hit']-.08)/.55)))
    def mini(x,y,r,aa):
        c.save();c.translate(x,y);c.rectangle(-r-4,-r-4,2*r+8,2*r+8);c.clip()
        c.push_group()
        m.draw(c,b['motif'],0,0,r,local,min(1,u*1.13))
        c.pop_group_to_source();c.paint_with_alpha(aa);c.restore()
    mini(288,365,167,a*(1-dim))
    lines=h.wrap(b['explanation'],14)
    for i,line in enumerate(lines):word(c,line,289,591+44*i,31,CREAM,.98*a,CJK,450)
    # Large right clock with the date held throughout one result, even on shared release days.
    glow(c,'2026.'+b['date'].replace('-','.'),1030,219,88,a,'#f5e6ca','right')
    caption(c,'AI 数学  /  2026',1030,278,25,CREAM,.57*a,False,'right')
    x=800
    face=CJK if any('\u4e00'<=q<='\u9fff' for q in b['display']) else LAT
    word(c,b['display'],x,437,78,col,a,face,435)
    path(c,[(624,480),(976,480)],col,.55*a,1.5)
    for i,note in enumerate(b['notes']):
        aa=ease((local-.28-.21*i)/.45)*a
        word(c,note,x,548+61*i+(1-aa)*14,30,CREAM if i else col,aa,CJK,452)
    return f,mini
def coord(x,cur,ov=0):
    x=np.asarray(x)
    lam=6.7+ov*30
    left=73.;right=(left+600*min(1,cur/7.4))*(1-ov)+972*ov
    xx=right-(right-left)*np.log1p(np.maximum(cur-x,0)/lam)/math.log1p(max(cur,.01)/lam)
    yy=1504-(590+170*ov)*(np.maximum(ps(x),0)/max(485,ps(cur),ps(math.floor(cur))))**(1.12+.08*ov)
    return xx,yy
def linepos(k,cur,ov):
    x,y=coord(k,cur,ov)
    return float(x),float(y)
def curve(c,t,cur,ov=0):
    indices=np.linspace(0,max(cur,.0001),max(30,int(15*cur)))
    xy=list(zip(*coord(indices,cur,ov)))
    head=xy[-1];x,y=head
    line_glow(c,xy)
    radius=112+13*sin(t*2)
    halo(c,x,y,radius,G,.78);halo(c,x,y,40,P,.92);dot(c,x,y,7,P)
    c.set_source_surface(h.streak_surface('#ffd978'),x-450,y-12);c.paint_with_alpha(.88)
    ht=1581;path(c,[(66,ht),(x+27,ht)],CREAM,.45,1.)
    last=2000
    marks=[b for b in DATA if b['i']+1<cur+.0001]
    a=1-ov
    # Prioritize dates of special cuts, and never superpose calendar ticks.
    used=[]
    yy0=1550
    for b in reversed(marks):
        i=b['i']+1
        xx,yy=linepos(i,cur,ov)
        col=AZURE if b['power']==0 else G if b['power']>=125 else CREAM
        r=3.+min(7,b['power']*.016)
        dot(c,xx,yy,r,col,.98,.57)
        if (last-xx>103 and b['date'] not in used):
            path(c,[(xx,ht),(xx,ht+10)],CREAM,.56,1.38)
            caption(c,b['date'].replace('-','.'),xx,ht+42,25,CREAM,.77,False,'center',h.LATIN)
            last=xx;used.append(b['date'])
    if a>0:
        placed=[]
        ranked=sorted(marks,key=lambda b:(b['cut']!='-',b['power'],b['i']),reverse=True)
        for b in ranked:
            i=b['i']+1
            if t<b['hit']+2.15:continue
            if cur>10 and b['power']<115 and i<cur-3:continue
            xx,yy=linepos(i,cur,ov)
            size=27 if b['power']>=140 else 25
            width=min(216,len(b['label'])*size)
            # Align older annotations below and to the right of the line when the left margin runs out.
            right=xx<width+65
            if right:
                tx=xx+width/2+24;ty=yy+43
                if ty>1540:ty=1537
            else:tx=xx-width/2-23;ty=yy-18
            if any(abs(ty-py)<46 and abs(tx-px)<(width+w)*.5+12 for px,py,w in placed):continue
            if ty<928 and tx<165:continue
            aa=a*ease((t-b['hit']-2.15)/.46)
            col=G if b['power']>=195 else CREAM
            path(c,[(xx,yy),(xx+(21 if right else -21),ty-7)],col,.52*aa,1.5)
            word(c,b['label'],tx,ty,size,col,(.95 if b['power']>=150 else .76)*aa,CJK,width)
            placed.append((tx,ty,width))
    caption(c,'AI 数学',48,956,23,CREAM,.44*(1-ov))
    if cur<.97:caption(c,'01.01',73,ht+42,25,CREAM,.74,False,'center',h.LATIN)
    return x,y
def node(c,t,b):
    a=t-b['start']
    fly,mini=heading(c,b,t)
    q=min(1,a/(b['hit']-b['start']))
    cur=b['i']+ease(q)
    x,y=curve(c,t,cur)
    if 0<fly<1:
        u=fly
        mini(288*(1-u)+x*u-132*sin(pi*u),365*(1-u)+y*u-190*sin(pi*u),167*(1-u)+9*u,1-.5*u)
    dt=t-b['hit']
    power=b['power']
    if power:
        nova(c,x,y,dt,power,43+b['i'])
        if dt>=0:
            ring=18+(91+power*.47)*(1-exp(-dt*2.47))
            circ(c,x,y,ring,G,max(0,.85-dt*.63),2.8)
    else:halo(c,x,y,133,AZURE,.55)
    if dt>=0:
        al=ease(dt/.56)
        path(c,[(x+10,y+7),(x+42,y+42),(x+68,y+42)],P,.82*al,1.5)
        caption(c,b['label'],x+38,y+93,35 if power>=140 else 32,CREAM,al,True)
        if power>=140:caption(c,'◆  '+b['area'],x+41,y+144,25,G,al)
    if b['i']>=5 and b['power']!=0:
        # Only the last milestones, whispering below the live node. On crowded release days
        # this preserves a short, readable history of discoveries in the same branch.
        for k,old in enumerate(reversed(DATA[max(0,b['i']-3):b['i']])):
            if old['date']!=b['date'] and b['i']<16:continue
            yy=1174+69*k
            if y+187>yy:continue
            aa=.69*ease(a/.6)*(1-ease((t-b['out']+.41)/.4))
            caption(c,old['date'].replace('-','.'),728,yy,23,G,aa,False,'left',LAT)
            word(c,old['label'],904,yy,26,CREAM,aa,CJK,213)
    # A second series of events lifts from the foot of the chart, as in the original's formula track.
    alpha=ease(a/.64)*(1-ease((t-b['out']+.62)/.6))
    if b['i']>0 and b['day']==DATA[b['i']-1]['day']:
        left='同日公布'
    elif b['i']>0:left=f"相隔 {(b['day']-DATA[b['i']-1]['day']).days} 天"
    else:left='2026 年的第 6 天'
    caption(c,left,74,1745,31,CREAM,.57*alpha)
    hint='  ·  '.join((f"{b['i']+1:02}",b['area']))
    caption(c,hint,1004,1745,31,G,.8*alpha,False,'right')
    if b['cut']!='-':
        path(c,[(80,1800),(1000,1800)],G,.18*alpha,1.)
        path(c,[(80,1800),(80+920*ease(a/b['span']),1800)],G,.68*alpha,2.)
def swirls(c,t,q):
    # An illustrative incompressible swirl. The tightening core is schematic, not solver output.
    c.save();c.translate(540,884)
    for i in range(48):
        yy=(i-23.5)*18.3
        def vortex(xx):
            r2=xx*xx+yy*yy
            ang=.13*t+(1.1+2.2*q)*exp(-r2/(177000-88000*q))
            return xx*cos(ang)-yy*sin(ang),xx*sin(ang)+yy*cos(ang)
        line=[vortex(i*9.8) for i in range(-48,49)]
        col=(G if i%5==0 else B if i%5<3 else P)
        path(c,line,col,.36+.14*cos(t*.83+i/2),1.4)
        for j in range(4):
            v=(.25*j+t*(.107+.057*q)+i*.033)%1
            xx=-470+v*940
            x,y=vortex(xx);x1,y1=vortex(xx+5+18*exp(-(xx*xx+yy*yy)/16000)*q)
            path(c,[(x,y),(x1,y1)],col,.91,2.78)
            if i%4==0:dot(c,x,y,3.,P,.88,.75)
    halo(c,0,0,80+130*q,G,.3+.32*q)
    c.restore()
def zero_line(c,t,q):
    # First 29 positive ordinates of zeta, in increasing order, above the real axis.
    x=540;yt=440;yb=1340
    for i in range(11):
        y=yb-i*88
        path(c,[(180,y),(900,y)],M,.27,1)
        caption(c,str(i*10),145,y+9,29,CREAM,.76,False,'right',LAT)
    for i in range(9):
        xx=180+90*i
        path(c,[(xx,yt),(xx,yb)],M,.44 if i in (0,8) else .24,1.4)
    ink(c,B,.08*(1-q));c.rectangle(810,yt,90,yb-yt);c.fill()
    word(c,'0',180,1398,39);word(c,'1',900,1398,39)
    word(c,'Re',973,1398,31,M);word(c,'Im',144,429,31,M)
    word(c,'1/2',540,1403,50,G)
    f=ease(t/4.9);y=yb-(yb-yt)*f
    line_glow(c,[(x,yb),(x,y)],G,3.6)
    halo(c,x,y,125,G,.72)
    for j,v in enumerate(m.ZEROS):
        yi=yb-v*8.8
        a=ease((yi-y)/32)
        if a<=0:continue
        dot(c,x,yi,5.5+1.4*cos(.6*j+t*3),P,a,.95)
        if j in [0,1,4,6,10,14,19,24,28]:
            x1=661 if j%2 else 419
            path(c,[(x,yi),(x1,yi)],G,.57*a,1.2)
            word(c,f'{v:.6f}',x1+(91 if j%2 else -91),yi+9,27,CREAM,.95*a,LAT,182)
def wall(c,t,q):
    fams,_=h.math_titles()
    offset=(t/.55)
    c.save();c.rectangle(0,380,W,960);c.clip()
    for row in range(20):
        y=387+(row*63-t*122)%1260
        index=int(row+max(0,math.ceil((t*122-row*63)/1260))*20)
        id_,name=fams[index%len(fams)]
        x=48+(index%3)*19
        # Visible, typeset excerpts, plus the full list in the release index.
        a=min(1,max(0,min(y-380,1330-y)/164.))
        caption(c,id_,x,y,26,G,a,False,'left',LAT)
        word(c,name,569,y,25,P,.93*a,LAT,874)
    c.restore()
CUTTEXT={
'unit':('一段距离，恰好是 1','16 个点，24 对与 33 对','改变排列，单位距离点对就会增多。','反例给出无穷多组规模 n，点对数至少为 n 的 1+δ 次幂。','这里用小网格演示计数，δ 是固定的正数。'),
'ns':('平滑的开始，有限的时间','∂ₜu + (u · ∇)u = −∇p + νΔu + f','外力依旧光滑，流速却可以无界。','三维不可压流体的总能量仍然有限。','流线示意  ·  克雷研究所的评奖程序另行进行'),
'wall':('一天，722 份手稿','372 组成果','一道题，可以有几份不同的证明。','这些标题来自 10 月的研究目录。','次日三篇撤回，目录随研究持续更新。'),
'rh':('零点，一线','ζ(s) = 0     0 < Re s < 1','每一个非平凡零点，都在这条线上。','图中为前 29 个正虚部零点，纵轴标出虚部。','1859 — 2026    ·    从 NS 公告到黎曼证明，相隔 73 天。'),
'tensor':('从一道题，到一种工具','ω = 9/4','矩阵乘法的代价，可以用几何研究。','借助欧氏张量几何，手稿把上界变成等式。','11 月 20 日 → 11 月 24 日    ·    4 天'),
'exotic':('同一个球，两种光滑结构','S⁴','拓扑相同，微分结构却不同。','连续变换和光滑变换，能区分的东西并不一样。','网格为低维示意，不能直接描绘四维球面。'),
'arith':('几何走进数论','Arithmetic tensor geometry','18 天前，它还在研究算法。','算术张量几何把这套方法带到了超越数论。','欧氏张量几何 → 算术张量几何    ·    11.24 — 12.12'),
'sch':('两个熟悉的数','P(e, π) ≠ 0','把 e 和 π 放进同一个多项式。','只要系数是有理数，多项式本身非零，结果就不为零。','这是沙努尔猜想的一个推论。')}
def cut(c,b,t):
    k=b['cut'];u=t-b['out'];span=b['hold'];q=ease(u/(span*.76))
    blue=k in ['rh','ns','exotic','arith']
    sky(c,t,blue)
    a=ease(u/.56)
    title,expr,lead,tail,foot=CUTTEXT[k]
    col=AZURE if blue else GOLD
    word(c,'2026.'+b['date'].replace('-','.')+'     /     '+b['area'],540,155,29,col,a,CJK,820)
    glow(c,title,540,278,66,a,'#fff2d2',bold=True)
    word(c,expr,540,378,48 if len(expr)<12 else 43,col,a,CJK if '个' in expr or '组' in expr else LAT,954)
    if k=='ns':swirls(c,u,q)
    elif k=='rh':zero_line(c,u,q)
    elif k=='wall':wall(c,u,q)
    else:
        r=(451 if k in ['arith','exotic','tensor'] else 465)*(.88+.12*ease(u*.8))
        halo(c,540,866,485,col,.102)
        m.draw(c,b['motif'],540,875,r,u*1.13,ease(u/3.7))
    path(c,[(125,1462),(955,1462)],col,.54*a,1.4)
    word(c,lead,540,1550,47,CREAM,ease((u-.3)/.69),CJK,950)
    word(c,tail,540,1637,36,CREAM,ease((u-1.5)/.76),CJK,964)
    word(c,foot,540,1764,29,col,ease((u-2.5)/.74),CJK,971)
def prologue(c,t):
    sky(c,t)
    a=ease(t/.75)
    glow(c,'2026',540,416,167,a,'#fff5de')
    glow(c,'AI 数学这一年',540,597,89,a,'#f5cd74',bold=True)
    word(c,'从一道整除题，到开创新的数学工具',540,742,39,P,ease((t-.88)/.72),CJK,929)
    # Trace a compact overview, then zoom back to the first point.
    f=ease((t-.42)/3.52)
    pts=[]
    for i in range(1+int(480*f)):
        u=i/480
        pts.append((84+895*u,1484-514*(.14*u+.86*(ps(u*n)/ps(n))**1.91)))
    line_glow(c,pts)
    for i in range(0,len(pts),9):
        dot(c,*pts[i],3.8,P,.86,.71)
    halo(c,*pts[-1],140,G,.97);dot(c,*pts[-1],7,P)
    caption(c,'01.01',86,1576,33,P,.78*a,False,'left',LAT)
    caption(c,'12.16',982,1576,33,P,.78*a,False,'right',LAT)
    word(c,'曲线按事件推进，光点越亮，代表影响越大。',540,1766,27,CREAM,.65*a,CJK,971)
def overview(c,t):
    u=t-end;ov=ease(u/2.5)
    x,y=curve(c,t,n,ov)
    a=ease((u-1.2)/1.05)
    glow(c,'2026.12.16',1017,205,89,a,'#fff3da','right')
    glow(c,'数学，走了多远？',68,360,58,a,'#ffdea2','left',True)
    for j,(l,r) in enumerate([('单位距离反例  →  千禧年难题','111 天'),('千禧年难题  →  黎曼猜想','73 天'),('黎曼猜想  →  欧氏张量几何','4 天'),('欧氏张量几何  →  算术张量几何','18 天')]):
        aa=ease((u-3.4-1.89*j)/.52);yy=463+70*j
        caption(c,l,69,yy,34,CREAM,aa)
        glow(c,r,716,yy,47,aa,'#f7c96e','right',True)
    last=1518.
    for b in DATA:
        if b['label'] not in ['本原集','单位距离反例','雅可比猜想反例','高维球堆积','千禧年难题','数学手稿墙','黎曼猜想','欧氏张量几何','算术张量几何','沙努尔猜想','比尔猜想']:continue
        xx,yy=linepos(b['i']+1,n,ov)
        xx,yy=float(xx),float(yy)
        x1=max(200,xx-22); y1=min(last-46,yy-52)
        if b['label']=='本原集':y1-=22
        if b['label']=='单位距离反例':y1=last-49
        last=y1
        aa=ease((u-2-b['i']*.052)/.48)
        path(c,[(xx,yy),(x1,y1+9)],M,.6*aa,1.3)
        word(c,b['label'],x1-71,y1,25,G if b['power']>=210 else P,aa,CJK,170)
    word(c,'OpenAI 数学目录截至今日收录 752 份手稿，分为 380 组。',540,1735,31,P,a,CJK,955)
    word(c,'机器核查、同行评议与授奖分别进行。',540,1804,29,CREAM,.73*a,CJK,965)
def frame(t):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s);c.set_line_cap(cairo.LINE_CAP_ROUND)
    edge=1.
    if t<BASE:
        prologue(c,t);edge=ease(t/.32)*ease((BASE-t)/.48)
    elif t>=end:
        sky(c,t)
        overview(c,t)
        edge=ease((duration-t)/1.55)
    else:
        b=DATA[bisect.bisect_right(times,t)-1]
        if t>=b['out'] and b['hold']:
            cut(c,b,t)
            edge=min(ease((t-b['out'])/.32),ease((b['end']-t)/.32))*.73+.27
        else:
            sky(c,t,b['power']==0)
            node(c,t,b)
            if b['hold']:edge=.27+.73*ease((b['out']-t)/.32)
            if b['i']==0 or DATA[b['i']-1]['hold']:edge=min(edge,.27+.73*ease((t-b['start'])/.33))
    if edge<1:ink(c,(.023,.016,.01),1-edge);c.paint()
    return s
