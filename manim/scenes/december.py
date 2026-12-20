"""December current-affairs drawings for the wide roadmap."""
from math import cos,sin,sqrt,tau
from lightning import halo,nova
from motifs import G,P,LAT,word,path,dot,circ,ease

# A picture of a single example, not a depiction of a proof.
# y^2 = x^3 - 4x + 4. The parameter slows down near the leftmost point.
ROOT=-2.3829757679062373
POINTS=((-2,2),(-2,-2),(0,2),(0,-2),(1,1),(1,-1),(2,2),(2,-2))
def curve(c,t,small=False):
    def px(x):return 1300+186*x
    def py(y):return 525-104*y
    for i in range(-3,4):
        path(c,[(px(i),111),(px(i),939)],P,.34 if i==0 else .088,1.6)
    for i in range(-4,5):
        path(c,[(px(-3),py(i)),(px(3),py(i))],P,.34 if i==0 else .088,1.6)
    q=ease(t/1.33)
    for sign in (1,-1):
        pts=[]
        for j in range(421):
            x=ROOT+(2.84-ROOT)*(j/420)**2
            y=sign*sqrt(max(0,x**3-4*x+4))
            pts.append((px(x),py(y)))
        c.save();c.rectangle(px(-3),111,1116,828);c.clip()
        path(c,pts,G,.24,2.2)
        pts=pts[:int(q*420)+1]
        for col,w,a in [(G,40,.022),(G,19,.072),(G,8,.27),(G,4.6,1),(P,2.15,1)]:
            path(c,pts,col,a,w)
        halo(c,*pts[-1],91,G,.9)
        c.restore()
    for j,(x,y) in enumerate(POINTS):
        a=ease((t-.57-(j//2)*.275)/.31)
        if a<=0:continue
        X,Y=px(x),py(y)
        col=P if j%2 else G
        halo(c,X,Y,69,col,.84*a)
        dot(c,X,Y,8+1.7*sin(t*5+j),P,a)
        circ(c,X,Y,18+2*sin(5*t+j),G,.85*a,2.1)
        if small:continue
        dx=1 if x in (0,1) else -1
        dy=-1 if y>0 else 1
        yy=Y+dy*(75 if x!=1 else 63)
        xx=X+dx*(62 if x in (0,2) else 76)
        path(c,[(X+dx*9,Y+dy*12),(xx-dx*30,yy-dy*12)],col,a*.68,1.5)
        word(c,f'({x}, {y})'.replace('-','−'),xx,yy+8,27,col,.98*a,LAT,114)
    if not small:
        word(c,'y² = x³ − 4x + 4',1300,82,43,P,.96,LAT,500)
        word(c,'x',px(3)+20,532,28,P,.75,LAT,40)
        word(c,'y',1324,141,28,P,.75,LAT,40)

def inset(c,kind,S,p,t):
    if kind=='elliptic':
        c.save()
        c.translate(S/2,S/2)
        c.scale(.402,.402)
        c.translate(-1300,-525)
        curve(c,t*1.6,True)
        c.restore()
        word(c,'y² = x³ − 4x + 4',S/2,465,31,P,.94,LAT,400)
        return
    # Star clusters light up as candidate hypotheses enter the catalogue.
    c.save();c.translate(S/2,S/2)
    for k in range(4):
        circ(c,0,0,55+46*k,G,.2,1.3)
    for j in range(97):
        theta=j*2.39996+t*.14
        r=20*sqrt(j+1)
        x=r*cos(theta);y=r*sin(theta)
        a=ease(p*3-j/54)
        if j%8==0:
            path(c,[(x,y),(x*.74,y*.74)],G,.58*a,1.4)
            circ(c,x,y,12+3*sin(4*t+j),G,.81*a,1.5)
        dot(c,x,y,5.5 if j%8==0 else 2.75,G if j%8==0 else P,.94*a,.98)
    c.restore()

def bsd(c,dt):
    import ai_history_film as h
    from wide_history import glow
    curve(c,dt-.32)
    nova(c,1300,525,dt-3.52,373,386)
    a=ease((dt-.48)/.42)
    h.text(c,'2026.12.19    /    千禧年难题',102,247,33,G,a)
    path(c,[(102,292),(633,292)],G,.65*a,1.6)
    glow(c,'BSD 秩猜想',94,432,95,a,'#fff1cc',True)
    glow(c,'从有理点到零点',99,546,56,ease((dt-.69)/.47))
    for i,line in enumerate(('有理点群的秩，等于 L 函数','在 s = 1 处的消失阶数。')):
        h.text(c,line,103,660+i*61,39,P,ease((dt-.98-i*.14)/.39))
    a=ease((dt-1.42)/.52)
    word(c,'rank E(ℚ) = ord',251,847,42,G,a,LAT,318)
    word(c,'s = 1',448,862,26,G,a,LAT,69)
    word(c,'L(E, s)',566,847,42,G,a,LAT,150)
    h.text(c,'示例曲线上的部分有理点',1300,1008,29,P,.87*a,align='center')
