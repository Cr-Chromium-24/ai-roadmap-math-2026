"""The history film's two locked views, detailed calendar, and annotation layers."""
from functools import lru_cache
import cairo
import numpy as np
from scipy.interpolate import PchipInterpolator
from motifs import CJK,LAT,P,B,G,dot,path,word,ease
import ai_history_film as h

Y=h.date_to_year
END='12-20' if h.WIDE else '12-16'
# The early decades are almost linear. The scale opens gradually near the
# present. All markers, guides, echo paths and the two braces use this mapping.
YEARS=[1943,1960,1980,2000,2010,2015,2020,2023,2024,2025,2026,
       Y('2026-05-20'),Y('2026-09-08'),Y('2026-11-20'),Y('2026-12-04'),Y('2026-'+END)]
DIST=[0.,.124,.268,.412,.49,.538,.597,.661,.697,.74,.798,.829,.862,.920,.955,1.]
project=PchipInterpolator(YEARS,DIST)
# Dense inverse for even screen sampling, including the last four calendar days.
_clock=np.linspace(1943,YEARS[-1],42001)
_pos=project(_clock)
TICKS=[1943,1960,1980,2000,2015,2023,2026,YEARS[-1]]

@lru_cache(None)
def trend(end):
    # Read the source weights at historical turning points. A power scale keeps
    # both winters legible without normalising every frame to its running peak.
    dates=np.array([1943,1950,1959,1969,1979,1989,1993,2000,2009,2015,2020,2023,
                    2025,2026,Y('2026-11-20')])
    dates=np.r_[dates[dates<end],end]
    levels=(h.I(dates)/h.I(end))**.60
    return PchipInterpolator(project(dates),levels)

def camera(T,ov=0.,t=None):
    # The establishing shot ends at 2023. Pull back during the original pause
    # before ChatGPT. The finale only enlarges the same completed curve.
    reveal=ease((t-h.STOP[0]-.32)/2.95) if t is not None else float(T>=h.GPT35)
    reveal=max(reveal,ov)
    left=h.mix(h.X_LEFT,h.LAYOUT['x_left_ov'],ov)
    right=h.mix(h.X_HEAD,(.944 if h.WIDE else .90)*h.W,ov)
    top=h.mix(h.Y_TOP,h.LAYOUT['y_top_ov']*h.H,ov)
    base=h.mix(h.Y_BASE,h.LAYOUT['y_base_ov']*h.H,ov)
    span=h.mix(DIST[7],1.,reveal)
    return dict(T=T,x_left=left,x_head=right,width=(right-left)/span,y_top=top,y_base=base,
                rise=(base-top)*h.mix(5.1,1.,reveal),span=span,ov=ov,reveal=reveal)

def sx(cam,t):
    return cam['x_left']+cam['width']*project(t)

def line_y(cam,t):
    return cam['y_base']-cam['rise']*trend(h.STORY_END)(project(t))

def sample_ts(cam,t0,n=360):
    t=cam['T']
    ts=np.interp(np.linspace(project(t0),project(t),n),_pos,_clock)
    ts[0],ts[-1]=t0,t
    return ts

def ruler_ticks(cam):
    for year in TICKS:
        x=float(sx(cam,year))
        if x>cam['x_head']+.01:continue
        a=1 if year<=2023 else ease((cam['x_head']-x+8)/30)
        if year==TICKS[-1]:a=ease((cam['reveal']-.80)/.2)
        yield x, str(year) if year<2027 and year==int(year) else END.replace('-','.'), a

def ground(c,cam,xs,ys,alpha):
    y=cam['y_base']+78
    start=cam['x_left']
    x=xs[-1]
    pal=h.pal_color('cream',cam['T'])
    col=h.pal_color('glow',cam['T'])
    # An understated fill and a projected cursor link the timeline to the curve.
    c.move_to(start,y)
    for px,py in zip(xs,ys):c.line_to(px,py)
    c.line_to(x,y);c.close_path()
    grad=cairo.LinearGradient(0,cam['y_top'],0,y)
    for p,a in ((0,.141),(.58,.075),(1,.002)):
        grad.add_color_stop_rgba(p,*col,a*alpha)
    c.set_source(grad);c.fill()
    for px,label,fade in ruler_ticks(cam):
        a=alpha*fade
        top=h.mix(cam['y_top']+28,cam['y_base']-270,cam['ov']*ease((cam['x_head']-px-120)/240))
        path(c,[(px,top),(px,y)],pal,.057*a,1.2)
        path(c,[(px,y-6),(px,y+10)],pal,.6*a,1.5)
        passed=ease((x-px+6)/12)
        h.text(c,label,px,y+40,23,pal,a*(.46+.42*passed),align='center')
    path(c,[(start,y),(cam['x_head'],y)],pal,.43*alpha,1.4)
    path(c,[(start,y),(x,y)],col,.89*alpha,2.25)
    c.save();c.set_dash([4,7])
    path(c,[(x,ys[-1]+8),(x,y-7)],col,.55*alpha,1.5)
    c.restore()
    dot(c,x,y,4,col,alpha,.9)

def detail(c,t,cam):
    """Equal-date close-up beneath the main axis or above it in landscape."""
    T=cam['T']
    alpha=ease((t-h.STOP[1])/.8)*(1-ease(cam['ov']*3))
    if alpha<=.001:return
    left,right,y=(669,1355,316) if h.WIDE else (77,999,1776)
    if T<2026:
        lo,hi=Y('2022-11-30'),2026.
        marks=[(2023.,'2023'),(2024.,'2024'),(2025.,'2025'),(2026.,'2026')]
        caption='2022.11 — 2026.01'
        a=1-ease((T-2025.94)/.06)
    elif T<Y('2026-10-18'):
        lo,hi=2026.,2027.
        marks=[(Y(f'2026-{m:02d}-01'),str(m)+'月') for m in range(1,13)]
        caption='2026 年'
        a=ease((T-2026)/.034)*(1-ease((T-Y('2026-10-06'))/.033))
    else:
        lo,hi=Y('2026-10-18'),h.STORY_END
        marks=[(Y('2026-'+d),d.replace('-','.')) for d in ('10-18','11-01','11-15','12-01',END)]
        caption='2026 年 10 月 — 12 月'
        if h.WIDE:y=253  # Reserve space for the top milestone under the December ticks.
        a=ease((t-293.2)/.72)
    a*=alpha
    if a<=.001:return
    def xf(ty):return left+(right-left)*(ty-lo)/(hi-lo)
    x=xf(min(hi,max(T,lo)))
    h.text(c,'局部时间轴',left,y-26,23,P,.74*a)
    h.text(c,caption,right,y-26,23,G,.89*a,align='right')
    path(c,[(left,y),(right,y)],P,.46*a,1.6)
    path(c,[(left,y),(x,y)],G,.8*a,2)
    for year,lab in marks:
        px=xf(year)
        path(c,[(px,y-5),(px,y+9)],P,.68*a,1.5)
        word(c,lab,px,y+40,22 if h.WIDE else 24,G if T>=year else P,a*(.9 if T>=year else .59),CJK,54 if h.WIDE else 72)
    for b in h.BEATS:
        ty=b['year']
        if lo<=ty<=min(hi,T):dot(c,xf(ty),y,3.7 if 'major' in b else 2.6,P,.9*a)
    dot(c,x,y,5.6,G,a,1.)

def names(c,t,cam,echoes,relit):
    """Use the same annotation lanes before and after the manuscript wall."""
    alpha=1-ease(cam['ov']*2)
    if alpha<=0:return
    # Small names travel below the early portion, clear of the live flash list.
    for year,name,at,offset in [(1950.8,'图灵测试',12,0),(1975.,'第一次寒冬',48,0),
                                (1987.2,'第二次寒冬',83,1),(1997.37,'深蓝',110,0),
                                (2012.75,'AlexNet',129,0),(2017.45,'Transformer',160,1),
                                (h.GPT35,'ChatGPT',202,0)]:
        a=alpha*ease((t-at)/.55)
        if not a:continue
        x,y=float(sx(cam,year)),float(line_y(cam,year))
        ty=min(cam['y_base']+57,y+42+offset*36)
        # After the pullback, stagger the condensed 20th century in two rows.
        row={'图灵测试':38,'第一次寒冬':16,'第二次寒冬':53,'深蓝':16,
             'AlexNet':48,'Transformer':8,'ChatGPT':-30}[name]
        ty=h.mix(ty,cam['y_base']+row,cam['reveal'])
        tx=max(x,cam['x_left']+24)
        col=B if '寒冬' in name else P
        path(c,[(x,y+6),(tx,ty-24)],col,.36*a,1)
        word(c,name,tx,ty,22,col,.69*a,CJK,126)
    last=cam['y_base']
    for b in h.BEATS:
        if b['label'] not in LABELS or t<b['close']+.5:continue
        name=LABELS[b['label']]
        x=float(sx(cam,b['year']));y=float(line_y(cam,b['year']))
        ty=min(last-(36 if h.WIDE else 43),y+5);last=ty
        tx=x-48
        col=G if b.get('major',0)>=250 else P
        a=.91*alpha*ease((t-b['close']-.5)/.56)
        lit=relit.get(name,0.)
        if lit>.01:
            col=h.mix(np.array(col),np.array(G),lit)
            dot(c,x,y,6.8,G,lit,1.)
        if any(abs(ty-ey)<32 and abs(tx-65-ex)<168 for ex,ey,w in echoes):a*=.14
        path(c,[(x-5,y),(x-27,ty-8),(tx+7,ty-8)],col,.63*a,1.4)
        h.text(c,name,tx,ty,23 if h.WIDE else 25,col,a,bold=lit>.4,align='right')

LABELS={'奥数金牌水平':'奥数金牌','单位距离反例':'单位距离反例','千禧年难题':'千禧年难题',
        '数学手稿':'722 篇手稿','黎曼猜想':'黎曼猜想','欧氏张量几何':'欧氏张量几何',
        '奇异四维球面':'奇异四维球面','算术张量几何':'算术张量几何','沙努尔猜想':'沙努尔猜想','比尔猜想':'比尔猜想'}

if h.WIDE:LABELS['BSD 秩猜想']='BSD 秩猜想'

def final_tags(c,t,cam,ov):
    early=[(1943.95,'1943','神经元'),(1950.8,'1950','图灵测试'),(1956.6,'1956','达特茅斯'),
           (1975,'1974','第一次寒冬'),(1986.78,'1986','反向传播'),(1987.2,'1987','第二次寒冬'),
           (1997.37,'1997','深蓝'),(2012.75,'2012','AlexNet'),(2016.2,'2016','AlphaGo'),
           (2017.45,'2017','Transformer'),(2020.41,'2020','GPT-3'),(h.GPT35,'2022.11','ChatGPT')]
    if h.WIDE:
        positions=[(768,761),(808,655),(855,549),(962,744),(988,626),(1027,511),
                   (1118,723),(1169,604),(1198,489),(1270,692),(1299,580),(1290,413)]
    else:
        positions=[(92,1364),(131,1250),(168,1136),(260,1333),(283,1225),(327,1119),
                   (398,1330),(428,1209),(465,1092),(532,1289),(550,1173),(568,1066)]
    for j,((ty,stamp,name),(tx,yy)) in enumerate(zip(early,positions)):
        a=ov*ease((t-h.OVERVIEW[0]-2.25-j*.10)/.57)
        if not a:continue
        x=float(sx(cam,ty));y=float(line_y(cam,ty))
        path(c,[(x,y-4),(tx,yy+10)],P,.37*a,1.2)
        word(c,stamp,tx,yy-31,22,G,a,LAT,123)
        word(c,name,tx,yy,24,P,a,CJK,134)
    top=[(b['year'],'25.07' if b['year']<2026 else h.date_label(b['year']).strftime('%m.%d'),
          LABELS[b['label']]) for b in h.BEATS if b['label'] in LABELS]
    top.append((h.STORY_END,END.replace('-','.'),'今天'))
    for j,(year,stamp,name) in enumerate(top):
        a=ov*ease((t-h.OVERVIEW[0]-3.43-j*.12)/.58)
        if not a:continue
        x=float(sx(cam,year));y=float(line_y(cam,year))
        tx,yy=(1530+j*20,566-j*42) if h.WIDE else ([744,775,802,825,845,862,879,892,905,920,930][j],992-j*59)
        col=G if name in ['BSD 秩猜想','黎曼猜想','欧氏张量几何','算术张量几何','沙努尔猜想'] else P
        path(c,[(x-3,y-3),(tx+20,yy-9),(tx+7,yy-9)],col,.59*a,1.35)
        ext=h.text(c,name,tx,yy,25 if h.WIDE else 26,col,a,bold=col==G,align='right')
        h.text(c,stamp,tx-11-ext.x_advance,yy,23,G,.92*a,font=h.LATIN,align='right')
