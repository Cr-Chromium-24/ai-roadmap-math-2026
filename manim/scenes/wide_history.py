"""Shared callouts and the landscape end titles for the 83-year film."""
import ai_history_film as h
import history_axis as chart
from motifs import G,P,B,CJK,LAT,word,path,dot,ink,ease

def live_name(c,b,x,y,a,T):
    col=B if b.get('setback') else h.pal_color('cream',T)
    tx,ty=(1670,561) if h.WIDE else (865,948)
    width=min(386 if h.WIDE else 345,len(b['label'])*33)
    if T<h.GPT35:
        tx=min(x+width/2+42,tx)
        ty=min(y+54,h.Y_BASE+42)
    path(c,[(x+6,y-3),(tx-width/2-14,ty-9)],col,.34*a,1.35)
    word(c,b['label'],tx,ty,33,col,a,CJK,width)

def echo(c,places,x,y,label,a,size):
    w=min(len(label)*size,180)
    dx=(w/2+49) if x>(1070 if h.WIDE else 390) else 0
    tx=max((629 if h.WIDE else 29)+w/2,x-dx)
    ty=y-37
    while any(abs(tx-px)<(w+dx)/2+16 and abs(ty-py)<36 for px,py,dx in places):
        ty-=38
    places.append((tx,ty,w))
    path(c,[(x,y-5),(tx,ty+7)],G,.37*a,1.1)
    word(c,label,tx,ty,size,G,a,CJK,w)

def track(c,t,ov):
    b=max(0,sum(t>=bt['open'] for bt in h.BEATS)-1)
    a=(1-ov)*ease(t/.75)
    word(c,f'{b+1:02}  /  {len(h.BEATS)}',123,996,22,P,a*.75,LAT,132)
    path(c,[(202,988),(583,988)],P,.33*a,1.4)
    elapsed=t-sum(min(h.BAR,max(0,t-b['at'])) for b in h.BEATS if b.get('feature'))
    x=202+381*min(1,elapsed/(h.OVERVIEW[0]-sum(b.get('feature',False) for b in h.BEATS)*h.BAR))
    path(c,[(202,988),(x,988)],G,.88*a,2.4)
    dot(c,x,988,3.2,G,a,.75)

def glow(c,s,x,y,size,a,color='#f3ca78',bold=False,align='left'):
    if a<=.003:return
    surface,w,_,base=h.glow_text(s,size,color,bold)
    left=x-(w/2 if align=='center' else w-size//2 if align=='right' else size//2)
    c.set_source_surface(surface,left,y-base);c.paint_with_alpha(a)

def finale(c,t,cam,ov):
    from continuation import Y,TODAY,days
    dt=t-h.OVERVIEW[1]
    a=ease(ov*2-.76)
    glow(c,TODAY.replace('-','.'),68,148,92,a,'#fff1d3')
    path(c,[(72,183),(639,183)],G,.6*a,1.5)
    path(c,[(681,92),(681,998)],P,.25*a,1.)
    for j,(l,r) in enumerate(h.CLOSING):
        alpha=ease((t-h.CLOSING_TS[j])/.46)
        y=258+j*66
        h.text(c,l,72,y,29,P,alpha)
        if j==7:
            alpha=ease((t-h.CLOSING_TS[-1])/.46)
            path(c,[(72,y+31),(639,y+31)],G,.57*alpha,1.5)
        glow(c,r,639,y+1,44 if j==7 else 39,alpha,bold=True,align='right')
    glow(c,'下一次，还要多久？',72,933,54,ease((t-h.QUESTION_T)/.78),'#fff3d6',True)
    chart.final_tags(c,t,cam,ov)
    mid=float(chart.sx(cam,Y('2022-11-30')))
    for j,(x0,x1,txt) in enumerate([(cam['x_left'],mid-5,'1943 → GPT-3.5   79 年'),(mid+5,cam['x_head'],f"GPT-3.5 → 今天   {days('2022-11-30',TODAY)} 天")]):
        alpha=ease((dt-.65*j)/.52)
        path(c,[(x0,968),(x0,977),(x1,977),(x1,968)],G if j else P,.82*alpha,1.8)
        glow(c,txt,(x0+x1)/2,1025,34 if j else 31,alpha,'#ffcf68' if j else '#f1e6cf',bool(j),'center')
    if t>=h.FADE[0]:
        ink(c,(0,0,0),ease((t-h.FADE[0])/(h.FADE[1]-h.FADE[0])));c.paint()
