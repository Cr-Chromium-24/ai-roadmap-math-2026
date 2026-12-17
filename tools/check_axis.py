"""Evaluate the two rulers at every chart frame, including the final camera move."""
import bisect,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'manim/scenes'))
import numpy as np
import mathematics as m
import wide_math
from motifs import ease,LAT
import cairo

def check(r):
    c=cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32,1,1))
    c.select_font_face(LAT);c.set_font_size(r.size)
    widths={k:c.text_extents(label).x_advance for k,label in r.names.items()}
    assert len(r.names)==len({b['date'] for b in m.DATA})+1
    for i,b in enumerate(m.DATA,1):
        k=next(k for k in r.names if r.names[k]==b['date'].replace('-','.'))
        assert k<=i<=r.run[k]
    prev=None;min_gap=1e6;max_step=0;count=0
    for j in range(round(m.duration*30)):
        t=j/30
        if t<m.BASE:continue
        ov=ease((t-m.end)/2.5)
        if t>=m.end:cur=m.n
        else:
            event=m.DATA[bisect.bisect_right(m.times,t)-1]
            if t>=event['out']:prev=None;continue
            cur=event['i']+ease((t-event['start'])/(event['hit']-event['start']))
        pos=r.project(np.minimum(cur,np.arange(m.n+1)),cur,ov)
        assert np.min(np.diff(pos))>=-1.e-5
        alpha=dict(r.labels(cur,ov))
        last=-1e6
        for k in alpha:
            gap=pos[k]-widths[k]*.5-last
            min_gap=min(min_gap,gap)
            assert gap>=8,(t,cur,k,gap)
            last=pos[k]+widths[k]*.5
        if prev is not None:
            step=max(abs(alpha.get(k,0)-prev.get(k,0)) for k in set(prev)|set(alpha))
            max_step=max(step,max_step)
            assert step<.22,(j,t,step)
        if ov>0.:
            assert np.min(pos-past)>=-1.e-5
        prev=alpha;past=pos;count+=1
    print(f'width={r.wide:.0f}, {count} frames, tick separation ≥ {min_gap:.2f}px, largest opacity step {max_step:.3f}')
if __name__=='__main__':
    for ruler in (m.ruler,wide_math.axis):check(ruler)
