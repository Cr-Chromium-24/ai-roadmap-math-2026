"""Check both films' curves, captions and date rulers in both orientations."""
import bisect
import os
from pathlib import Path
import subprocess
import sys
import cairo
import numpy as np

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'manim/scenes'))
import continuation
import history_axis as hist
import mathematics as math
import wide_math
from calendar_axis import MONTHS,SPAN
from motifs import ease,CJK

def label_gaps(ticks,size):
    c=cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32,1,1))
    c.select_font_face(CJK)
    c.set_font_size(size)
    left=-1.e6
    for x,title in ticks:
        width=c.text_extents(title).x_advance
        yield x-width/2-left
        left=x+width/2

def check_math(axis):
    # Calendar time advances at a variable playback rate, but all dates
    # are pinned to the same screen coordinates for the whole film.
    x=axis.x(np.arange(SPAN+1))
    assert np.allclose(np.diff(x),axis.width/SPAN)
    assert np.allclose(x[MONTHS],axis.month_x)
    assert len(axis.groups)==len({b['date'] for b in math.DATA})
    for i,b in enumerate(math.DATA,1):
        d=(b['day']-math.datetime.date(2026,1,1)).days
        assert i in axis.groups[d] and axis.day(i)==d
        assert axis.anchors[i]==axis.anchors[axis.groups[d][0]]
    assert len(axis.groups[(math.datetime.date(2026,10,6)-math.datetime.date(2026,1,1)).days])==12
    ticks=[(x,f'{j+1}月') for j,x in enumerate(axis.month_x)]
    gap=min(label_gaps(ticks,axis.size))
    assert gap>=10,gap
    assert np.all(np.diff(axis.y(axis.ticks))<=0)
    rises=-np.diff(axis.y(np.linspace(0,SPAN,11)))
    assert np.all(np.diff(rises[-6:])>0)
    prev=0
    for j in range(round(math.duration*30)):
        t=j/30
        if t<math.BASE:continue
        if t>=math.end:
            cur=math.n+ease((t-math.end)/2.5)
        else:
            b=math.DATA[bisect.bisect_right(math.times,t)-1]
            cur=b['i']+ease((t-b['start'])/(b['hit']-b['start']))
        day=axis.day(cur)
        assert prev<=day<=SPAN,(j,day,prev)
        prev=day
    assert day==SPAN
    print('Math', '16:9' if axis.wide else '9:16',j+1,'frames, minimum label gap',round(gap,2),'px')

def check_history():
    continuation.install()
    h=continuation.h
    end=h.STORY_END
    dates=np.linspace(1943,end,50001)
    proj=hist.project(dates)
    assert np.all(np.diff(proj)>0) and np.allclose(proj[[0,-1]],[0,1])
    curve=hist.trend(end)
    assert curve(hist.project(1969))>curve(hist.project(1979))
    assert curve(hist.project(1989))>curve(hist.project(1993))
    rises=np.diff(curve(np.linspace(0,1,11)))
    assert np.all(np.diff(rises[-5:])>0)
    last=1943.
    spans={}
    for j in range(round(h.DURATION*30)):
        t=j/30
        T=h.story(t)
        assert last-1.e-8<=T<=end, (t,last,T)
        last=T
        ov=ease((t-h.OVERVIEW[0])/(h.OVERVIEW[1]-h.OVERVIEW[0]))
        cam=hist.camera(T,ov,t)
        x=float(hist.sx(cam,T))
        y=float(hist.line_y(cam,T))
        assert cam['x_left']-.01<=x<=cam['x_head']+.01
        assert cam['y_top']-.01<=y<=cam['y_base']+.01
        if t<h.STOP[0] or t>h.STOP[1]:
            expected=hist.DIST[7] if t<h.STOP[0] else 1.
            assert cam['span']==expected
        key=(cam['span'],cam['width'])
        if key not in spans:
            ticks=[(p,s) for p,s,a in hist.ruler_ticks(cam)]
            spans[key]=min(label_gaps(ticks,23))
            assert spans[key]>=10, (t,spans[key])
    for b in h.BEATS:
        t=b['at']
        cc=hist.camera(h.story(t),0,t)
        sample=hist.sample_ts(cc,1943)
        assert np.all(np.diff(sample)>0)
        assert abs(sample[-1]-b['year'])<1.e-6
    late=[b for b in h.BEATS if b.get('late')]
    assert (len(late),len(continuation.FLASH))==((15,47) if h.WIDE else (11,38))
    assert np.allclose(np.diff([b['at'] for b in late]),[h.BAR*(1+int(b.get('feature',False))) for b in late[:-1]])
    assert np.allclose([b['lead'] for b in late],2*h.BEAT)
    assert np.isclose(h.OVERVIEW[0]-late[0]['at'],h.BAR*(len(late)+sum(bool(b.get('feature')) for b in late)))
    assert hist.END==continuation.TODAY[5:]
    by_name={b['label']:b['year'] for b in late}
    assert by_name['沙努尔猜想']==by_name['算术张量几何']
    if h.WIDE:
        # Measure the real text baselines at the busiest point of the film.
        from unittest.mock import patch
        t=h.OVERVIEW[0]-.1
        cam=hist.camera(h.story(t),0.,t)
        with patch.object(hist,'word') as tick,patch.object(h,'text') as tag:
            canvas=cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA,None))
            hist.detail(canvas,t,cam)
            bottom=max(args[3] for args,kw in tick.call_args_list)
            hist.names(canvas,t,cam,[],{})
            top=min(args[3]-args[4] for args,kw in tag.call_args_list if args[1] in hist.LABELS.values())
            assert top-bottom>=12,(top,bottom)
    news=[f for f in h.flashes() if f['t']>=294]
    assert len(news)==len(continuation.FLASH)
    for f in news:
        # Each release has a fully visible row for its entire reading window.
        for age in (.32,.85,1.56):
            visible=h.flash_layout(f['t']+age)
            assert any(row is f and a>.98 and y+height<h.H for row,y,a,height in visible),f
    assert news[-1]['t']+1.56<h.OVERVIEW[0]+h.BAR/2
    print('History',h.ORIENT,j+1,'frames, minimum label gap',round(min(spans.values()),2),'px')

if __name__=='__main__':
    if '--history' in sys.argv:
        check_history()
    else:
        for ruler in (math.ruler,wide_math.axis):check_math(ruler)
        for orient in ('portrait','landscape'):
            subprocess.run([sys.executable,__file__,'--history'],check=True,
                           env=dict(os.environ,ROADMAP_ORIENT=orient))
