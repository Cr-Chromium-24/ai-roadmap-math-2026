"""Shared event-time ruler. Each calendar date has one persistent coordinate.
Select labels at whole events, then animate visibility separately from projection.
"""
import math
from functools import lru_cache
import numpy as np
from motifs import path,word,ease,G,P,LAT

class Ruler:
    def __init__(self, rows, left, width, wide, size):
        self.left,self.width,self.wide,self.size=left,width,wide,size
        self.names={0:'01.01'}
        self.run={}
        self.n=len(rows)
        self.rank={0:1000}
        first=0
        for i,b in enumerate(rows,1):
            if not first or b['date']!=rows[first-1]['date']:
                first=i
                self.names[i]=b['date'].replace('-','.')
                self.rank[i]=b['power']
            self.run[first]=i
        # Reference dates retain priority when nearby ticks get too close.
        for i,lab in enumerate(['11.20','09.08','05.20','12.12','10.06','12.15','08.01','10.26']):
            k=next(k for k,v in self.names.items() if v==lab)
            self.rank[k]=960-i*50

    def project(self,x,cur,ov=0):
        dx=np.maximum(cur-np.asarray(x),0.)
        def scale(lam):
            return 1-np.log1p(dx/lam)/math.log1p(max(cur,1.e-7)/lam)
        w=self.width*min(1.,cur/7.4)
        xx=w*scale(6.7)
        # Interpolate the projected coordinates instead of interpolating the
        # log scale itself. No overshoot of far-away dates during the pullback.
        if ov:xx=(1-ov)*xx+ov*self.wide*scale(36.7)
        return self.left+xx

    @lru_cache(None)
    def chosen(self, stop, overview=False):
        xs=self.project(np.arange(stop+1),stop,int(overview))
        keep=[]
        for k in sorted(self.names,key=self.rank.get,reverse=True):
            if k<=stop and all(abs(xs[j]-xs[k])>=self.size*3.92 for j in keep):
                keep.append(k)
        return frozenset(keep)

    def labels(self,cur,ov):
        i=int(cur)
        if i>=self.n:
            before,after=self.chosen(self.n),self.chosen(self.n,True)
            p=ov
        else:
            before,after=self.chosen(i),self.chosen(i+1)
            p=cur-i
        # Clear space first. No old and new names overprinting one another.
        for k in sorted(before|after):
            if k in before and k in after:a=1.
            elif k in before:a=1-ease(p/.41)
            elif k>cur or ov:a=ease((p-.86)/.14)
            else:a=ease((p-.56)/.44)
            if a>.001:yield k,a

    def draw(self,c,cur,ov,y):
        xs=self.project(np.arange(int(cur)+1),cur,ov)
        right=self.project(cur,cur,ov)
        path(c,[(self.left-6,y),(right+20,y)],P,.42,1.3)
        for k,last in self.run.items():
            if k>cur:break
            if last>k:
                path(c,[(xs[k],y),(xs[min(int(cur),last)] if cur>=last else right,y)],G,.63,2.3)
            a=ease((cur-k)*3)
            path(c,[(xs[k],y),(xs[k],y+6)],P,.42*a,1.4)
        for k,a in self.labels(cur,ov):
            x=xs[k] if k<=cur else right
            col=G if self.rank[k] in range(760,990) else P
            path(c,[(x,y),(x,y+12)],col,.74*a,1.65)
            word(c,self.names[k],x,y+self.size+17,self.size,col,.87*a,LAT,3.05*self.size)
