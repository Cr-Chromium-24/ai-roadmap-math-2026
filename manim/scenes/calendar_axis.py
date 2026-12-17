"""One fixed calendar and one annual trend for the three shots in both formats."""
from datetime import date
import math
import cairo
import numpy as np
from scipy.interpolate import PchipInterpolator
from motifs import CJK,LAT,G,P,B,M,word,path,ink,ease,dot,circ
from lightning import halo

START=date(2026,1,1)
STOP=date(2026,12,16)
SPAN=(STOP-START).days
MONTHS=np.array([(date(2026,i,1)-START).days for i in range(1,13)])

# In each tuple the first item is an event number. The other two are the
# label centre (fraction of plot width) and its baseline above the origin.
FLAGS=[
    (1,.082,69),(6,.208,122),(8,.318,206),(10,.462,146),
    (12,.508,242),(18,.594,307),(19,.639,372),(35,.734,452),
    (37,.730,507),(43,.744,562),(45,.734,617),(46,.756,672),(51,.778,727)]
WIDE_FLAGS=[
    (1,.057,56),(6,.200,91),(8,.326,160),(10,.466,114),
    (12,.530,183),(18,.613,233),(19,.663,286),(35,.765,363),
    (37,.766,411),(43,.767,459),(45,.752,507),(46,.778,555),(51,.788,603)]

class Ruler:
    def __init__(self,rows,weights,wide=False):
        self.rows=rows
        self.wide=wide
        self.left,self.width,self.base,self.rise,self.height=(738.,1088.,874.,530.,941.) if wide else (76.,924.,1508.,616.,1581.)
        self.size=24 if wide else 26
        self.flags=WIDE_FLAGS if wide else FLAGS
        self.days=np.array([0]+[(b['day']-START).days for b in rows])
        self.month_x=self.x(MONTHS)
        self.unique=np.unique(self.days[1:])
        self.groups={int(d):tuple(np.flatnonzero(self.days==d)) for d in self.unique}
        self.ticks=np.arange(0,SPAN+1)
        # Sum the original editorial weights at regular 60-day observation
        # dates. Draw a shape-preserving trend through the resulting totals.
        # It is not a fitted growth law. Scatter dates remain exact.
        self.knots=np.r_[np.arange(0,SPAN,60),SPAN]
        self.totals=np.array(weights)[np.searchsorted(self.days,self.knots,side='right')-1]
        self.trend=PchipInterpolator(self.knots,self.totals/self.totals[-1])
        self.line=list(zip(self.x(self.ticks),self.y(self.ticks)))
        self.anchors=list(zip(self.x(self.days),self.y(self.days)))

    def x(self,d):return self.left+self.width*(np.asarray(d)/SPAN)
    def y(self,d):return self.base-self.rise*self.trend(d)
    def day(self,cur):
        i=min(int(cur),len(self.rows))
        if i==len(self.rows):return self.days[-1]+(SPAN-self.days[-1])*(cur-i)
        return self.days[i]+(self.days[i+1]-self.days[i])*(cur-i)

    def grid(self,c,day,a=1):
        head=self.x(day)
        y=self.height
        for j,x in enumerate(self.month_x):
            w=.56+.44*ease((head-x+10)/22)
            path(c,[(x,self.base-self.rise+14),(x,y)],P,(.095 if j%3==0 else .052)*a,1.35)
            path(c,[(x,y-6),(x,y+10)],P,a*.67*w,1.55)
            word(c,str(j+1)+'月',x,y+44,self.size,G if day>=MONTHS[j] else P,w*a,CJK,62)
        path(c,[(self.left,y),(self.left+self.width,y)],P,.4*a,1.5)
        path(c,[(self.left,y),(head,y)],G,.84*a,2)
        for d in range(7,SPAN,7):
            if np.min(abs(MONTHS-d))<2:continue
            x=self.x(d)
            path(c,[(x,y),(x,y+5)],P,.37*a,1)
        dot(c,head,y,4.1,G,a,.83)
        c.save();c.set_dash([4,7])
        path(c,[(head,self.y(day)+8),(head,y-7)],G,.56*a,1.6)
        c.restore()

    def draw(self,c,t,day,cur,labels=True,alpha=1):
        day=min(SPAN,max(0,day))
        self.grid(c,day,alpha)
        x,y=self.x(day),self.y(day)
        pts=self.line[:int(day)+1]+[(x,y)]
        # A translucent wash emphasizes the slope without hiding the dates.
        c.move_to(self.left,self.height)
        for xx,yy in pts:c.line_to(xx,yy)
        c.line_to(x,self.height);c.close_path()
        fill=cairo.LinearGradient(0,self.base-self.rise,0,self.height)
        for stop,opacity in ((0,.146),(.55,.084),(1,.005)):
            fill.add_color_stop_rgba(stop,*G,opacity*alpha)
        c.set_source(fill);c.fill()
        c.new_path()
        for xx,yy in pts:c.line_to(xx,yy)
        for width,op,col in ((49,.024,G),(25,.058,G),(13,.112,G),(8,.19,G),(3.8,.95,G),(1.55,1,P)):
            ink(c,col,op*alpha);c.set_line_width(width);c.stroke_preserve()
        c.new_path()
        for d in self.unique:
            if d>day:break
            ids=self.groups[d]
            weight=max((self.rows[k-1]['power'] for k in ids if k<=cur),default=0)
            px,py=self.anchors[ids[0]]
            r=2.7+min(4.55,weight*.015)
            col=G if weight>=140 else (B if weight==0 else P)
            dot(c,px,py,r,col,.98*alpha,.74)
            if weight>=210:circ(c,px,py,r+4,col,.54*alpha,1.45)
        if labels:
            for k,u,lift in self.flags:
                b=self.rows[k-1]
                a=ease((t-b['out'])/.58)
                if not a:continue
                xx,yy=self.anchors[k]
                tx=self.left+u*self.width;ty=self.base-lift
                col=G if b['power']>=210 else P
                # Leftward calls run outside the rising line. Two discoveries
                # on 12 December share a pin but keep separate text.
                if k>=18:
                    elbow=min(xx-22,tx+min(len(b['label'])*13,86)+13)
                    pts0=[(xx-4,yy-3),(elbow+10,ty-9),(elbow,ty-9)]
                else:pts0=[(xx,yy-6),(tx,ty+13)]
                path(c,pts0,col,.52*a,1.4)
                word(c,b['label'],tx,ty,24 if self.wide else 26,col,(.97 if col==G else .85)*a,CJK,165)
        halo(c,x,y,109+11*math.sin(2*t),G,.83*alpha);halo(c,x,y,37,P,.97*alpha)
        dot(c,x,y,7.3,P,alpha)
        return x,y

    def focus(self,c,t,b,x,y,a):
        """A fixed caption zone and a ring that fills for same-day releases."""
        if a<.005:return
        left=self.left
        yy=456 if self.wide else 912
        ids=self.groups[self.days[b['i']+1]]
        length=len(ids)
        no=b['i']+2-ids[0]
        col=G if b['power'] else B
        def left_word(txt,tx,ty,size,col,opacity,font=CJK,bold=False):
            c.select_font_face(font,0,int(bold));c.set_font_size(size)
            ink(c,col,a*opacity);c.move_to(tx,ty);c.show_text(txt)
        left_word(b['date'].replace('-','.'),left,yy,31,col,1,LAT)
        if length>1:
            left_word(f'同日  {no:02} / {length:02}',left+113,yy,25,P,.76)
        else:
            left_word(b['area'],left+113,yy,25,P,.73)
        left_word(b['label'],left,yy+64,41 if self.wide else 42, P,1,CJK,True)
        if length>1:
            f=ease((t-b['start'])/(b['hit']-b['start']))
            for j in range(length):
                px=left+7+26*j
                path(c,[(px-6,yy+99),(px+7,yy+99)],P,.33*a,3.3)
                if j<no:path(c,[(px-6,yy+99),(px+7,yy+99)],col,a*(f if j==no-1 else 1),4.2)
            r=35
            for j in range(length):
                theta=j*math.tau/length-math.pi*.5
                dot(c,x+r*math.cos(theta),y+r*math.sin(theta),2.75,col if j<no else P,a*(.92 if j<no else .37),.32)
        else:path(c,[(left,yy+98),(left+186,yy+98)],col,.52*a,1.6)
