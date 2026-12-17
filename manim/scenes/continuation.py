"""The final two months. The October wall is retained as a hinge before the final ascent."""
from datetime import date
import numpy as np
from scipy.interpolate import PchipInterpolator
import ai_history_film as h
from motifs import draw,word,ink,path,G,B,P,TAU,LAT,CJK
from lightning import halo
Y=h.date_to_year
TODAY='2026-12-16'
BASE=287.323
B=h.BAR
def days(a,b):return (date.fromisoformat(b)-date.fromisoformat(a)).days
# Bar offsets from the October release / day / category / curve label / card / visual / impact / right hand annotation
BEATS=[
(3,'10-26','数学','指数时间假设','指数时间假设被推翻','固定子句宽度时，计算满足条件的解有多少，能做到次指数时间。','OpenAI 公布论文与 Lean 证明','logic',148,'#SAT','从寻找一个解','到数出所有解'),
(5,'11-09','模型','Claude 5.2','Fable 与 Mythos 5.2','Anthropic 同时更新两款模型，瞄准复杂编程与科研。','次日，谷歌推出 Gemini 4 Carbon。','ai',73,'5.2','Claude Fable','Claude Mythos'),
(6.5,'11-17','模型','GPT-6.2','GPT-6.2 Astra 与 Sol','OpenAI 发布新版，改进编程和电脑操作。','同日，Claude 团队报告两项黑洞物理进展。','graph',70,'6.2','Astra  /  Sol','电脑操作与编程'),
(8,'11-18','世界模型','Genie 4','Genie 4 世界模型','谷歌开放新一代交互式世界模型。','画面随操作实时改变。','world',85,'Genie 4','可交互环境','Google DeepMind'),
(10,'11-20','数学','黎曼猜想','黎曼猜想 · 1859—2026','黎曼函数的非平凡零点，全部落在实部为二分之一的直线上。','Alpöge 借助 Claude 公布 Lean 证明，后经独立复核。','zeros',395,'Re s = ½','从 NS 到黎曼','相隔 73 天'),
(12,'11-23','数学','VP ≠ VNP','代数复杂性 · VP 与 VNP','两组 AI 研究分别给出分离证明，刻画多项式计算的难度。','这是代数电路问题。P 与 NP 的问题仍是另一道题。','vp',197,'VP ≠ VNP','Anthropic','OpenAI'),
(14,'11-24','数学工具','欧氏张量几何','AI 构造新工具','把张量的计算代价，转成几何问题。矩阵乘法的指数由此精确到 9/4。','OpenAI 论文还给出了向日葵猜想的证明。','tensor',478,'ω = 9/4','欧氏张量几何','距黎曼公告 4 天'),
(16,'12-02','数学','不变子空间','不变子空间问题','存在这样的有界算子，除了零空间和整个空间，没有别的闭不变子空间。','Claude 给出反例，附 Lean 形式化。','sphere',180,'T : ℓ² → ℓ²','复希尔伯特空间','一个反例'),
(18,'12-04','数学','奇异四维球面','光滑四维庞加莱猜想','拓扑上相同的四维球面，可以有不同的光滑结构。','OpenAI 公布两条构造路线，附存在性的 Lean 证明。','exotic',253,'S⁴','同胚','却不微分同胚'),
(20,'12-08','天文','矮行星候选体','在旧照片中寻找新天体','研究者借助 Claude，从公开望远镜档案里发现一颗矮行星候选体。','MIT 团队也独立找到了它。','sky',80,'2014','十二年前的影像','藏着一颗候选天体'),
(21.5,'12-11','模型','GPT-6.3 Astra','GPT-6.3 Astra','OpenAI 更新旗舰模型，继续拓展复杂专业任务。','离 6.2 发布仅 24 天。','wave',80,'6.3','Astra','OpenAI'),
(23.5,'12-12','数学工具','算术张量几何','新工具，跨入数论','从计算矩阵乘法，到研究数与数之间隐藏的代数关系。','算术张量几何由 11 月的欧氏张量几何发展而来。','arith',560,'18 天','从计算复杂性','到超越数论'),
(26,'12-12','数学','沙努尔猜想','沙努尔猜想 · 证明公开','一组复数在有理数上线性无关。加入各自的指数后，至少有同样多的数代数无关。','复数版与各素数的 p 进版本均附 Lean 证明。','exp',331,'e  与  π','两者之间不存在非零','有理系数多项式关系'),
(28,'12-12','数学','abc 猜想','abc 猜想与广义黎曼','若互素正整数满足 a + b = c，三者不同素因子的乘积会限制 c 的大小。','同批公布戴德金 ζ 函数的扩展黎曼猜想证明。','chain',278,'a + b = c','从有理数','推广到数域'),
(30,'12-14','数学','比尔猜想','比尔猜想 · 证明公开','两个高次幂加成第三个。若指数都大于二，三个正整数底数必有公共素因子。','算术张量几何又给出了费马大定理的一条新证明。','proof',268,'Aˣ + Bʸ = Cᶻ','三个指数均大于 2','OpenAI 新增 4 份手稿'),
(32,'12-15','数学','读懂证明','从 5 页到 35 页','陶哲轩把 AI 的不变子空间反例，写成一步步解释思路的长文。','证明有了，人还想知道它是怎么想到的。','paper',80,'5 → 35','从检查每一步','到理解为什么'),
]
FLASH=[
('10-26','波方程局部光滑','高维挂谷问题新进展','数学'),
('10-26','GPT-6.1 Terra','新型号发布',None),
('10-27','指数时间假设','Claude 也公开证明','数学'),
('10-30','Gemini 操作电脑','API 正式开放',None),
('11-04','Images 2.6','支持生成 GIF',None),
('11-05','Gemini Omni 1.2','视频模型正式开放',None),
('11-10','Gemini 4 Carbon','谷歌旗舰更新',None),
('11-10','AlphaProof Code','形式化验证复杂软件','科研'),
('11-11','AlphaGenome 2','研究细胞如何读取 DNA','科研'),
('11-12','Gemini 4 Hydrogen','新模型开放',None),
('11-13','ChatGPT Wallet','授权后由助手结账',None),
('11-17','黑洞物理','两项理论计算取得进展','科研'),
('11-18','Gemini 4 Neon','新一代快速模型',None),
('11-18','Live Translate','谷歌推出实时翻译',None),
('11-18','芯片设计','AI 参与优化电路','科研'),
('11-23','量子算法','形式化验证电路改进','科研'),
('11-24','线性规划','强多项式算法','数学'),
('11-24','向日葵猜想','指数上界','数学'),
('11-24','寻找系外行星','从公开数据发现候选体','科研'),
('11-25','黎曼证明精简','紧凑版约 11 万行','数学'),
('11-30','格问题','四篇算法论文公开','数学'),
('12-02','Gemini 4 Live','实时交互 API 发布',None),
('12-05','密码学联合声明','推动后量子迁移','新闻'),
('12-07','41 个 Lean 命题','数论与算术几何','数学'),
('12-08','Nano Banana 3','更精确地控制绘图',None),
('12-10','AlphaFold Kinome','描绘细胞内的信号网络','科研'),
('12-10','Gemini Transcribe','多语音频转写',None),
('12-12','奇数点 ζ 值','与 π 的代数无关性','数学'),
('12-12','沃伊塔猜想','截断高度不等式','数学'),
('12-14','DeepSeek V4.1','更新 Flash 版本',None),
('12-14','Skydive','实时操作 Mac',None),
('12-15','Lyria 4','交互式音乐创作',None),
('12-15','Gemini Decision 2','多模态决策模型',None)]
def install():
    if h.BEATS[-1].get('late'):return
    previous=h.data()
    finish=Y(TODAY)
    oldend=h.STORY_END
    h.STORY_END=finish
    h.KEYS=h.KEYS[:-1]+[(294.,oldend)]
    oldgrid=h.GRID
    h.GRID=np.unique(np.r_[oldgrid,np.arange(oldend-.01,finish+.02,.00009)])
    idx=np.interp(h.GRID,oldgrid,previous['idx'])
    prev=oldend
    for no,(bar,day,cat,label,title,desc,story,kind,m,formula,sub1,sub2) in enumerate(BEATS):
        at=BASE+bar*B
        # Intra-day spacing is for legibility only. There is no claim about times of day.
        ty=Y('2026-'+day)+({23.5:-.31,26:0.,28:.31}.get(bar,0.))/365
        lead=B*(.75 if bar in (6.5,8,21.5) else 1)
        opening=at-lead
        bt=h.B(at,ty,label,title,desc.replace('\u200b',''),story=story,viz=kind,major=m,late=True,cat=cat,
               lead=lead,open=opening,close=at+B,side=(formula,sub1,sub2))
        bt['win']=('viz','extra:'+kind if kind!='world' else kind,bt,False)
        h.BEATS[-1]['close']=opening
        h.BEATS.append(bt)
        h.KEYS.append((at,ty))
        h.KEYS.append((at+1.35,ty+min(.00008,(finish-ty)*.1)))
        idx+=(150+m*3.45)*h.smooth((h.GRID-prev)/(ty-prev))
        previous['rows'].append(dict(t=ty,w=m/20,label=label))
        prev=ty
    h.KEYS.extend([(BASE+33*B,finish),(BASE+42*B,finish+.0001)])
    h.OVERVIEW=(BASE+33*B,BASE+34*B)
    h.BEATS[-1]['close']=h.OVERVIEW[0]
    h._story=PchipInterpolator(*zip(*h.KEYS))
    previous.update(idx=idx,run_max=np.maximum.accumulate(idx))
    h.FLASH.extend(('2026-'+date,name,txt,tag) for date,name,txt,tag in FLASH)
    h.flashes.cache_clear()
    h.CLOSING=[('从套模板，到真正会聊天','56 年'),('从算不了异或，到下赢围棋冠军','47 年'),
               ('从会聊天，到奥数金牌水平','不到 3 年'),('从吃面翻车，到视频以假乱真','2 年'),
               ('从奥数银牌，到金牌水平','1 年'),('从单位距离反例，到千禧年难题',str(days('2026-05-20','2026-09-08'))+' 天'),
               ('从千禧年难题，到黎曼猜想',str(days('2026-09-08','2026-11-20'))+' 天'),('从黎曼猜想，到开创欧氏张量几何',str(days('2026-11-20','2026-11-24'))+' 天'),('从黎曼猜想，到算术张量几何',str(days('2026-11-20','2026-12-12'))+' 天')]
    h.CLOSING_T0=h.OVERVIEW[1]+h.BEAT
    h.CLOSING_TS=[h.CLOSING_T0+i*2*h.BEAT for i in range(len(h.CLOSING))]
    h.QUESTION_T=h.CLOSING_TS[-1]+2*h.BEAT
    h.FADE=(h.QUESTION_T+4.8,h.QUESTION_T+6.55)
    h.DURATION=round(h.FADE[1]*30)/30
    if not h.WIDE:h.LAYOUT['y_top_ov']=.234
    if not h.WIDE:h.LAYOUT['y_base_ov']=.758
    if not h.WIDE:h.LAYOUT['closing']=(55,316,59)
    h.FORMULAS.extend((b['year'],b['side'][0]) for b in h.BEATS if b.get('late') and b['cat'].startswith('数学') and b['label'] in ['黎曼猜想','欧氏张量几何','VP ≠ VNP','abc 猜想'])
    h.formula_times.cache_clear()
def side(ctx,bt,t):
    a=h.smooth((t-bt['open']-.43)/.58)*(1-h.smooth((t-bt['close']+.25)/.43))
    if a<.01:return
    head,one,two=bt['side']
    col=h.hx('#f7d083')
    if h.WIDE:ctx.save();ctx.translate(192,-297)
    x,y=796,456
    txtfont=h.SERIF if any(ord(k)>0x3200 for k in head) else LAT
    word(ctx,head,x,y,68,col,a,txtfont,438)
    path(ctx,[(655,496),(938,496)],col,.48*a,1.35)
    word(ctx,one,x,563,31,P,.96*a,CJK,450)
    word(ctx,two,x,615,31,P,.91*a,CJK,453)
    if h.WIDE:ctx.restore()
def labels(ctx,t,cam,ov):
    # Reserve a single leftward ladder for recent milestones.
    if t<294:return
    progress=h.smooth((t-294)/2.1)
    late=[(b['year'],b['label'],b['close']+.67) for b in h.BEATS if b.get('late') and b['label'] in ('黎曼猜想','欧氏张量几何','算术张量几何','沙努尔猜想','奇异四维球面','比尔猜想')]
    prev=[(2025.55,'奥数金牌',244.8),(Y('2026-05-20'),'单位距离反例',275.7),(Y('2026-09-08'),'千禧年难题',283.4),(Y('2026-10-06'),'722 篇手稿',287.3)]
    last=cam['y_base']+22
    for ty,name,at in prev+late:
        if t<at+.96:continue
        a=h.smooth((t-at-.96)/.45)*progress*(1-ov)
        x=float(h.sx(cam,ty));y=float(h.line_y(cam,ty))
        yy=min(last-42,y+6);last=yy
        col=G if ty>2026.88 else P
        path(ctx,[(x-7,y),(x-31,yy-8),(x-48,yy-8)],col,.63*a,1.45)
        word(ctx,name,x-55-len(name)*13,yy,26,col,.89*a,CJK,215)
def final_graph(ctx,t,cam,ov):
    # Label positions are hand-set to keep the ending readable on a phone.
    if ov<.03:return
    pts=[(1943.95,'1943','神经元',105,1260),(1950.8,'1950','图灵测试',132,1149),
         (1956.6,'1956','达特茅斯',165,1352),(1975.,'1974','第一次寒冬',260,1236),
         (1986.78,'1986','反向传播',336,1329),(1987.2,'1987','第二次寒冬',372,1128),
         (1997.37,'1997','深蓝',444,1252),(2012.75,'2012','AlexNet',531,1336),
         (2016.2,'2016','AlphaGo',565,1210),(2017.45,'2017','Transformer',578,1089),
         (2020.41,'2020','GPT-3',634,1265),(Y('2022-11-30'),'2022.11','ChatGPT',668,1166)]
    for i,(ty,d,n,tx,yy) in enumerate(pts):
        a=ov*h.smooth((t-h.OVERVIEW[0]-1.94-i*.10)/.62)
        if a<=0:continue
        x=float(h.sx(cam,ty));y=float(h.line_y(cam,ty))
        path(ctx,[(x,y-5),(tx,yy+12)],P,.39*a,1.1)
        word(ctx,d,tx,yy-31,23,G,a,LAT,158);word(ctx,n,tx,yy,25,P,a,CJK,174)
    top=[(2025.55,'25.07','奥数金牌'),(Y('2026-05-20'),'05.20','单位距离反例'),(Y('2026-09-08'),'09.08','千禧年难题'),
         (Y('2026-10-06'),'10.06','722 篇手稿')]
    top.extend((b['year'],h.date_label(b['year']).strftime('%m.%d'),b['label']) for b in h.BEATS if b.get('late') and b['label'] in ('黎曼猜想','欧氏张量几何','奇异四维球面','算术张量几何','沙努尔猜想','比尔猜想'))
    top.append((h.STORY_END,'12.16','今天'))
    yy=1410
    for i,(ty,d,n) in enumerate(top):
        x=float(h.sx(cam,ty));y=float(h.line_y(cam,ty))
        yy=min(yy-54,y+5)
        if i==0:yy=1372
        a=ov*h.smooth((t-h.OVERVIEW[0]-3.05-i*.112)/.6)
        col=G if n in ('黎曼猜想','欧氏张量几何','算术张量几何','沙努尔猜想') else P
        path(ctx,[(x-3,y),(x-32,yy-9)],col,a*.55,1.3)
        e=h.text(ctx,n,x-40,yy,26,col,a,bold=n in ('黎曼猜想','算术张量几何'),align='right')
        h.text(ctx,d,x-50-e.x_advance,yy,24,G,a*.9,font=h.LATIN,align='right')
