"""Analytic miniatures shared by both cuts. The coordinate square is [-1,1]^2."""
from math import *
import random,cairo
from lightning import halo
G=(1.,.79,.39); P=(1,.95,.81); B=(.48,.81,1); M=(.77,.69,.51)
CJK='Noto Serif CJK SC'
LAT='DejaVu Serif'
TAU=2*pi
def ease(v):
    v=min(1,max(0,v));return v*v*(3-2*v)
def ink(c,col,a=1):c.set_source_rgba(*col,min(1,max(0,a)))
def path(c,pts,col=G,a=.8,w=.006,close=False,fill=False):
    c.new_path();c.set_line_width(w)
    for p in pts:c.line_to(*p)
    if close:c.close_path()
    ink(c,col,a)
    if fill:c.fill()
    else:c.stroke()
def dot(c,x,y,r,col=P,a=1,glow=0):
    if glow:halo(c,x,y,r*6,col,a*glow)
    c.new_path();c.arc(x,y,r,0,TAU);ink(c,col,a);c.fill()
def circ(c,x,y,r,col=P,a=.5,w=.005):
    c.new_path();c.set_line_width(w);c.arc(x,y,r,0,TAU);ink(c,col,a);c.stroke()
def word(c,s,x,y,size,col=P,a=1,face=LAT,maxw=1.96):
    c.select_font_face(face);c.set_font_size(size);e=c.text_extents(s)
    if e.x_advance>maxw:
        c.set_font_size(size*maxw/e.x_advance);e=c.text_extents(s)
    c.move_to(x-e.x_advance/2,y);ink(c,col,a);c.show_text(s)
def project(x,y,z,t):
    a=t*.44+.52;b=.48+.18*sin(t*.55)
    i,k=x*cos(a)-z*sin(a),x*sin(a)+z*cos(a)
    j,d=y*cos(b)-k*sin(b),k*cos(b)+y*sin(b)
    return i*3.45/(4-d),j*3.45/(4-d),d
def matrix(c,t,p,kind):
    n=4 if kind!='arith' else 5
    # Layers separated by a changing basis and touched by a scanning diagonal.
    nodes={}
    for k in range(n):
        for j in range(n):
            for i in range(n):
                x,y,z=[(q/(n-1)-.5)*1.12 for q in (i,j,k)]
                if kind=='arith':
                    phi=.85*y*sin(t*.77)
                    x,z=x*cos(phi)-z*sin(phi),x*sin(phi)+z*cos(phi)
                nodes[i,j,k]=project(x,y,z,t)
    for q,(x,y,d) in nodes.items():
        for axis in range(3):
            k=list(q);k[axis]+=1
            if tuple(k) not in nodes:continue
            xx,yy,_=nodes[tuple(k)]
            path(c,[(x,y),(xx,yy)],(G,B,P)[axis],.19+.15*(d+.9),.0037)
    for q,(x,y,d) in sorted(nodes.items(),key=lambda a:a[1][2]):
        s=max(0,cos(sum(q)*1.4-t*3.1))**4
        col=G if q[0]==q[-1] else (B if kind=='arith' else P)
        dot(c,x,y,(.011+.004*d+.013*s),col,.63+.32*s,.63*s)
    if kind=='arith':
        for a in range(3):
            pts=[]
            for j in range(120):
                phi=TAU*j/120
                pts.append(project(.94*cos(phi),.94*sin(phi)*sin(a*1.05+t*.28),.94*sin(phi)*cos(a*1.05+t*.28),t)[:2])
            path(c,pts,B if a==2 else G,.53,.0035,True)
ZEROS=[14.134725,21.022040,25.010858,30.424876,32.935062,37.586178,40.918719,43.327073,48.005151,49.773832,52.970321,56.446248,59.347044,60.831779,65.112544,67.079811,69.546402,72.067158,75.704691,77.14484,79.337375,82.910381,84.735493,87.425275,88.809111,92.491899,94.651344,95.870634,98.831194]
def critical(c,t,p,kind):
    for j in range(-4,5):
        path(c,[(j*.183,-.89),(j*.183,.74)],M,.23 if j else .84,.003 if j else .006)
    for j in range(11):
        y=.74-j*.16;path(c,[(-.86,y),(.86,y)],M,.23,.003)
    path(c,[(-.9,.74),(.9,.74)],P,.66,.004)
    if kind=='quasi':
        ink(c,B,.27);c.rectangle(.549,-.89,.183,1.63);c.fill()
        word(c,'7/8',.55,-.91,.08,B)
    else:
        path(c,[(0,-.89),(0,.74)],G,.99,.009)
    word(c,'0',-.732,.865,.103);word(c,'1',.732,.865,.103);word(c,'1/2',0,.89,.135,G)
    word(c,'Im',-.87,-.79,.08,M);word(c,'Re',.9,.85,.08,M)
    for k,z in enumerate(ZEROS[:12]):
        a=ease((p*1.6-.072*k)*4)
        y=.74-.028*z
        dot(c,0,y,.017+.004*sin(t*4-.3*k),P,a,.98)
        if k in (0,1,3,6,9):word(c,f'{z:.3f}',-.25,y+.021,.074,M,.94*a)
def flow(c,t,p):
    for i in range(25):
        y=(i-12)*.067
        def f(x):
            r=x*x+y*y
            a=.33*cos(t*.9)+(.8+p*1.65)*exp(-r*3.1)
            return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
        points=[f(j/62.) for j in range(-67,68)]
        col=G if i%4==0 else (P if i>12 else B)
        path(c,points,col,.28+.28*abs(cos(i*.32+t)),.004)
        for k in range(2):
            q=(k*.5+.096*i+t*.27)%1
            pt=f(2*q-1)
            dot(c,*pt,.008+(.009 if i%5==0 else 0),col,.8,.66)
def sphere(c,t,p,kind):
    for j in range(13):
        v=pi*j/12
        a=[]
        for i in range(90):
            u=TAU*i/90
            r=.78 if kind!='exotic' else .73+.14*sin(3*u+t)*sin(v*4+t)
            x,y,z=r*cos(u)*sin(v),r*cos(v),r*sin(u)*sin(v)
            if kind=='exotic':
                x+=.22*sin(y*4+t);y+=.19*sin(5*z-t)
            a.append(project(x,y,z,t)[:2])
        path(c,a,(B if j%2 else G),.5,.004,True)
    for j in range(10):
        u=pi*j/10
        a=[]
        for i in range(90):
            v=TAU*i/90
            r=.78 if kind!='exotic' else .73+.14*sin(3*u+t)*sin(v*4+t)
            x,y,z=r*cos(u)*sin(v),r*cos(v),r*sin(u)*sin(v)
            if kind=='exotic':x+=.22*sin(y*4+t);y+=.19*sin(5*z-t)
            a.append(project(x,y,z,t)[:2])
        path(c,a,P,.44,.004,True);dot(c,*a[int(t*14+7*j)%90],.017,G,.88,.8)
def solar(c,t):
    halo(c,0,0,.36,G,.8);dot(c,0,0,.073,P)
    for i in range(5):
        r=.23+i*.17
        f=lambda a:(r*cos(a),r*.63*sin(a))
        path(c,[f(j*TAU/96) for j in range(96)],P,.4,.004,True)
        dot(c,*f(1.3*i+t*(1.42-.22*i)),.019+.004*i,G if i%2 else B,1,.93)
def unit(c,t,p):
    for k in range(2):
        x0=-.47+.94*k
        pts=[(x0+(i-1.5)*.205+(j%2-.5)*.1025*k,(j-1.5)*.205*(sqrt(.75) if k else 1)) for j in range(4) for i in range(4)]
        edges=[(a,b) for i,a in enumerate(pts) for b in pts[:i] if abs(dist(a,b)-.205)<1e-6]
        for j,(a,b) in enumerate(edges):
            f=ease(p*4-j/16)
            path(c,[a,tuple(x+f*(y-x) for x,y in zip(a,b))],(G if k else B),.9,.008)
        for a in pts:dot(c,*a,.017,P,1,.68)
        word(c,str(len(edges)),x0,.65,.16,G if k else B)
    word(c,'n = 16',0,-.58,.13,P)
def expo(c,t,p):
    for k in range(1,6):circ(c,0,0,k*.145,M,.28,.004)
    for k in range(12):
        a=k*pi/6; path(c,[(0,0),(.76*cos(a),.76*sin(a))],M,.35,.003)
    for k in [0,1]:
        f=lambda q:(.74*(.24+.76*q)*cos(2.5*TAU*q+t*.71+k*pi),.74*(.24+.76*q)*sin(2.5*TAU*q+t*.71+k*pi))
        a=G if k else B;pts=[f(i/160) for i in range(161)]
        path(c,pts,a,.9,.007)
        dot(c,*pts[-1],.027,a,1,.92)
    word(c,'z  →  exp(z)',0,.94,.135)
def generic(c,t,p,kind):
    if kind in ('zeros','quasi'):critical(c,t,p,kind)
    elif kind in ('tensor','arith','matrix'):matrix(c,t,p,kind)
    elif kind in ('sphere','exotic'):sphere(c,t,p,kind)
    elif kind=='flow':flow(c,t,p)
    elif kind=='unit':unit(c,t,p)
    elif kind=='sky':solar(c,t)
    elif kind=='exp':expo(c,t,p)
    elif kind=='kakeya':
        for j in range(66):
            a=(j+t*3)*pi/66
            x,y=cos(2*a)*.24,-sin(2*a)*.24
            path(c,[(x-.69*cos(a),y-.69*sin(a)),(x+.69*cos(a),y+.69*sin(a))],P if j%5 else G,.18+.5*(j/66)**3,.005)
            if j==65:dot(c,x+.69*cos(a),y+.69*sin(a),.028,G,1,1)
    elif kind in ['vp','graph','tree','logic','chain']:
        pts=[]
        for j in range(5):
            n=[2,4,6,4,2][j] if kind!='chain' else [1,2,4,4,5][j]
            row=[((j-2)*.39,(i-(n-1)*.5)*.264) for i in range(n)]
            if pts:
                for i,v in enumerate(row):
                    for m,w in enumerate(pts[-1]):
                        if abs(w[1]-v[1])>.41:continue
                        wgt=(cos(t*3+i+m*.7-j*1.7)+1)*.5
                        path(c,[v,w],B if m%2 else G,.16+.76*wgt,.003+.005*wgt)
            pts.append(row)
        for j,row in enumerate(pts):
            for i,(x,y) in enumerate(row):
                a=.6+.4*sin(t*3-j*.8+i*.5)
                dot(c,x,y,.022+.012*a,P,.7+.3*a,a)
                circ(c,x,y,.047,G,.7*a,.003)
    elif kind in ['wave','ai','fft']:
        for j in range(20):
            pts=[]
            for k in range(-70,71):
                x=k/74;y=(j-10)*.064+(.16+.11*sin(j*.36))*cos(x*6-2*t+.31*j)*exp(-2*x*x)
                pts.append((x,y))
            path(c,pts,G if j%2 else B,.58,.004)
            if j%3==1:dot(c,*pts[int((t*.29+j*.09)%1*141)],.017,P,1,.86)
    elif kind in ['proof','paper']:
        for j in range(4):
            c.save();c.translate((j-1.5)*.148,-(j-1.5)*.071)
            ink(c,(.07,.058,.04));c.rectangle(-.49,-.607,.98,1.255);c.fill_preserve()
            ink(c,G,.7);c.set_line_width(.008);c.stroke()
            for i in range(14):
                x=-.41; y=-.505+i*.076;w=.36+((i*7)%9)*.05
                path(c,[(x,y),(x+w*ease(2.1*p-i*.07),y)],B if i%5==0 else P,.57,.014)
            c.restore()
        a=ease(p*1.8-.55)
        dot(c,.48,.39,.247,(.08,.07,.05),a)
        circ(c,.48,.39,.24,G,.88*a,.016)
        path(c,[(.35,.38),(.438,.48),(.62,.29)],G,a,.032)
    elif kind=='pack':
        for j in range(-2,3):
            for i in range(-2,3):
                x=(i+.5*(j%2))*.31; y=j*.31*sqrt(.75)
                r=.155*ease(p*2.65-.22*hypot(x,y))
                circ(c,x,y,r,G,.88,.008)
                halo(c,x,y,r*1.23+.01,B,.2+.2*sin(t+i+j))
    else:
        for i in range(3):
            pts=[(.69*cos(q*.034*(i+1)+t*.42),.68*sin(q*.034*(i+2)+t*.53)) for q in range(186)]
            path(c,pts,[B,G,P][i],.66,.004);dot(c,*pts[int(t*25)%186],.021,P,1,.83)
def draw(c,k,x,y,r,t,p):
    c.save();c.translate(x,y);c.scale(r,r);c.rectangle(-1,-1,2,2);c.clip()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    generic(c,t,min(1,p),k)
    c.restore()
