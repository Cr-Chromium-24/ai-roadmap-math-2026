"""Deterministic electric corona, multiple shocks and pinprick embers."""
import cairo,math,random,functools
from math import cos,sin,pi,exp
def tint(c,color,a):
    c.set_source_rgba(*color,max(0,min(1,a)))
def halo(c,x,y,r,col,alpha=1):
    g=cairo.RadialGradient(x,y,0,x,y,r)
    for d,q in [(0,1),(.08,.77),(.24,.34),(.52,.085),(1,0)]:g.add_color_stop_rgba(d,*col,alpha*q)
    c.set_source(g);c.rectangle(x-r,y-r,2*r,2*r);c.fill()
@functools.lru_cache(32)
def ions(seed,m):
    u=random.Random(seed)
    return [(u.random()*2*pi,u.uniform(.25,1),u.uniform(1,3.8),u.random()) for i in range(int(m*.84))]
def nova(c,x,y,t,m,seed=5):
    if t<-.56 or t>2.5:return
    c.save();c.set_operator(cairo.OPERATOR_ADD)
    big=m>=360
    col=(.5,.78,1) if m>=450 else ((.68,.88,1) if big else (1,.73,.34))
    r=140+1.92*m
    if t<0:
        f=-t/.56
        a=(1-f)**.7
        halo(c,x,y,r*(.15+.12*a),col,.36*a)
        for ang,k,w,k2 in ions(seed,m)[::6]:
            rad= r*k*f**1.7
            tint(c,col,.9*a);c.set_line_width(w*.6)
            c.move_to(x+rad*cos(ang),y+rad*sin(ang));c.rel_line_to(rad*.12*cos(ang),rad*.12*sin(ang));c.stroke()
        c.restore();return
    p=1-exp(-t*3.45)
    u=max(0,1-t/(1.28+.00195*m))
    halo(c,x,y,r*(.21+.57*p),col,min(1,2*exp(-4*t)))
    for j in range(1+int(m/160)):
        dt=t-j*.095
        if dt<0:continue
        rr=25+r*(1-exp(-dt*2.9))*(1-j*.09)
        tint(c,col,.61*max(0,1-dt/1.32)**2);c.set_line_width(2.1+.003*m)
        c.arc(x,y,rr,0,math.tau);c.stroke()
    if t<1.12:
        rnd=random.Random(seed+int(t*14))
        for j in range(int(m/42)):
            ang=j*math.tau/int(m/42)+rnd.random()*.22
            k=r*p*rnd.uniform(.46,.96);a=(1-t/1.12)**2
            c.move_to(x,y)
            for q in range(1,22):
                z=q/21;d=(rnd.random()-.5)*.155*k*z**.46
                px=x+z*k*cos(ang)-d*sin(ang);py=y+z*k*sin(ang)+d*cos(ang)
                c.line_to(px,py)
                if q%7==3:
                    c.rel_line_to(.086*k*cos(ang+.53),.086*k*sin(ang+.53));c.move_to(px,py)
            for w,b in ((13,.05),(5,.16),(1.65,.92)):
                tint(c,col,a*b); c.set_line_width(w);c.stroke_preserve()
            c.new_path()
    x0,y0,x1,y1=c.clip_extents()
    for i,(ang,k,w,k2) in enumerate(ions(seed,m)):
        dist=r*(1.15*p+.14*t)*k
        dx=cos(ang);dy=sin(ang)
        px=x+dist*dx;py=y+dist*dy+105*t*t*(.2+k2)
        if px<x0 or py<y0 or px>x1 or py>y1:continue
        a=min(1,u*(.66+.5*sin(25*t+ang*16)+k2))
        if i%4==0:halo(c,px,py,8*w,col,.56*a)
        tint(c,(1,.96,.85) if i%3 else col,a)
        l=(5+(.2+k2)*r*.115*exp(-5*t))
        c.set_line_width(w*u+.4);c.move_to(px,py);c.rel_line_to(-dx*l,-dy*l);c.stroke()
    if t<.65:
        for j in range(2 if big else 1):
            c.save();c.translate(x,y);c.rotate(j*pi/2+.03);c.scale(1,.013)
            halo(c,0,0,r*1.55,col,.93*(1-t/.65));c.restore()
    c.restore()
