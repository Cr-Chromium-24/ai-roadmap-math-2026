"""Landscape-only annotation layers for the 83-year film."""
import ai_history_film as h
from motifs import G,P,B,CJK,LAT,word,path,dot,ink,ease

def live_name(c,b,x,y,a,T):
    col=B if b.get('setback') else h.pal_color('cream',T)
    compact=x<1090
    tx=x+195 if compact else 1670
    ty=min(y+62,894) if compact else 567
    width=min(388,len(b['label'])*33)
    path(c,[(x+6,y+6),(tx-width/2-14,ty-9)],col,.34*a,1.35)
    word(c,b['label'],tx,ty,33,col,a,CJK,width)

def echo(c,places,x,y,label,a,size):
    w=min(len(label)*size,180)
    tx=max(629+w/2,x)
    ty=y-37
    while any(abs(tx-px)<(w+dx)/2+16 and abs(ty-py)<36 for px,py,dx in places):
        ty-=38
    places.append((tx,ty,w))
    path(c,[(x,y-5),(tx,ty+7)],G,.37*a,1.1)
    word(c,label,tx,ty,size,G,a,CJK,w)

def carried(c,t,cam,T):
    # Keep historic names beside their points, with a minimum distance from the live marker.
    placed=[]
    last=None
    for ty,label in reversed(h.KEEP):
        if ty>T-.015:continue
        x=float(h.sx(cam,ty)); y=float(h.line_y(cam,ty))
        if x<cam['x_left']+8 or x>cam['x_head']-97:continue
        width=min(148,24*len(label))
        tx=min(1410-width/2,x+8+width/2)
        if h.line_y(cam,min(ty+.22,T))>y+4:continue
        ty0=min(893,y+42)
        if any(abs(px-tx)<.5*(w+width)+17 and abs(py-ty0)<39 for px,py,w in placed):continue
        placed.append((tx,ty0,width))
        col=B if '寒冬' in label else P
        a=ease((cam['x_head']-x-97)/35)
        word(c,label,tx,ty0,24,col,.72*a,CJK,width)

def track(c,t,ov):
    b=max(0,sum(t>=bt['open'] for bt in h.BEATS)-1)
    a=(1-ov)*ease(t/.75)
    word(c,f'{b+1:02}  /  {len(h.BEATS)}',123,996,22,P,a*.75,LAT,132)
    path(c,[(202,988),(583,988)],P,.33*a,1.4)
    x=202+381*min(1,t/h.OVERVIEW[0])
    path(c,[(202,988),(x,988)],G,.88*a,2.4)
    dot(c,x,988,3.2,G,a,.75)

def glow(c,s,x,y,size,a,color='#f3ca78',bold=False,align='left'):
    if a<=.003:return
    surface,w,_,base=h.glow_text(s,size,color,bold)
    left=x-(w/2 if align=='center' else w-size//2 if align=='right' else size//2)
    c.set_source_surface(surface,left,y-base);c.paint_with_alpha(a)

def finale(c,t,cam,ov):
    from continuation import Y
    dt=t-h.OVERVIEW[1]
    a=ease(ov*2-.76)
    glow(c,'2026.12.16',68,148,92,a,'#fff1d3')
    path(c,[(72,183),(639,183)],G,.6*a,1.5)
    path(c,[(681,92),(681,998)],P,.25*a,1.)
    for j,(l,r) in enumerate(h.CLOSING):
        alpha=ease((t-h.CLOSING_TS[j])/.46)
        y=258+j*66
        h.text(c,l,72,y,29,P,alpha)
        glow(c,r,639,y+1,39,alpha,bold=True,align='right')
    glow(c,'下一次，还要多久？',72,933,54,ease((t-h.QUESTION_T)/.78),'#fff3d6',True)
    # Arrange early history into alternating rows. All guides terminate at actual dates.
    early=[(1943.95,'1943','神经元'),(1950.8,'1950','图灵测试'),(1956.6,'1956','达特茅斯'),
           (1975,'1974','第一次寒冬'),(1986.78,'1986','反向传播'),(1987.2,'1987','第二次寒冬'),
           (1997.37,'1997','深蓝'),(2012.75,'2012','AlexNet'),(2016.2,'2016','AlphaGo'),
           (2017.45,'2017','Transformer'),(2020.41,'2020','GPT-3'),(Y('2022-11-30'),'2022.11','ChatGPT')]
    for j,(ty,date,name) in enumerate(early):
        alpha=ease((dt+1.3-j*.12)/.57)
        x=float(h.sx(cam,ty)); y=float(h.line_y(cam,ty))
        tx=760+j*47
        yy=758-(j%3)*114
        path(c,[(x,y-3),(tx,yy+16)],P,.29*alpha,1.1)
        word(c,name,tx,yy,24,P,alpha,CJK,137)
        word(c,date,tx,yy-31,21,G,alpha,LAT,125)
    top=[(2025.55,'25.07','奥数金牌'),(Y('2026-05-20'),'05.20','单位距离反例'),
         (Y('2026-09-08'),'09.08','千禧年难题'),(Y('2026-10-06'),'10.06','722 篇手稿')]
    top.extend((b['year'],h.date_label(b['year']).strftime('%m.%d'),b['label']) for b in h.BEATS
               if b.get('late') and b['label'] in ('黎曼猜想','欧氏张量几何','奇异四维球面','算术张量几何','沙努尔猜想','比尔猜想'))
    top.append((h.STORY_END,'12.16','今天'))
    prev=824
    for j,(ty,date,name) in enumerate(top):
        alpha=ease((dt-.18-j*.14)/.55)
        x=float(h.sx(cam,ty)); y=float(h.line_y(cam,ty))
        yy=min(prev-53,y+6)
        if j==0:yy=766;x+=26
        if j==1:yy=635
        prev=yy
        col=G if name in ['黎曼猜想','欧氏张量几何','算术张量几何','沙努尔猜想'] else P
        path(c,[(x-2-(26 if j==0 else 0),y-2),(x-24,yy-9),(x-38,yy-9)],col,.67*alpha,1.45)
        ext=h.text(c,name,x-49,yy,28,col,alpha,bold=col==G,align='right')
        h.text(c,date,x-66-ext.x_advance,yy,24,G,.89*alpha,font=LAT,align='right')
    mid=float(h.sx(cam,Y('2022-11-30')))
    for j,(x0,x1,txt) in enumerate([(cam['x_left'],mid-5,'1943 → GPT-3.5   79 年'),(mid+5,cam['x_head'],'GPT-3.5 → 今天   1477 天')]):
        alpha=ease((dt-.65*j)/.52)
        path(c,[(x0,968),(x0,977),(x1,977),(x1,968)],G if j else P,.82*alpha,1.8)
        glow(c,txt,(x0+x1)/2,1025,34 if j else 31,alpha,'#ffcf68' if j else '#f1e6cf',bool(j),'center')
    if t>=h.FADE[0]:
        ink(c,(0,0,0),ease((t-h.FADE[0])/(h.FADE[1]-h.FADE[0])));c.paint()
