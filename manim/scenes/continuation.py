"""The final two months. The October wall is retained as a hinge before the final ascent."""
from datetime import date
import numpy as np
from scipy.interpolate import PchipInterpolator
import ai_history_film as h
Y=h.date_to_year
TODAY='2026-12-16'
BASE=287.323
B=h.BAR
def days(a,b):return (date.fromisoformat(b)-date.fromisoformat(a)).days
# The 2026 reel continues at one downbeat per bar, with captions in the same
# window as the original film. Dates and sources stay attached to each cue.
def event(day,label,title,desc,story,category,ref,**kw):
    return dict(day=day,label=label,title=title,desc=desc,story=story,cat=category,ref=ref,**kw)

BEATS=[
    event('10-26','指数时间假设','指数时间假设 · 2026.10','固定子句宽度时，可以在次指数时间内数出所有解',
          'OpenAI 附上可检验的 Lean 证明','数学','history',viz='extra:logic',major=148,
          echo=[(Y('2026-10-06'),'数学手稿')]),
    event('11-09','Claude 5.2','Claude 5.2 · 2026.11','Fable 和 Mythos 同步更新，主攻编程和科学研究',
          '第二天，谷歌发布 Gemini 4 Carbon','模型','claude',readout=('5.2','Fable 与 Mythos'),lift=73,
          echo=[(2026.265,'Claude Mythos')]),
    event('11-17','GPT-6.2','GPT-6.2 · 2026.11','两个新模型，能编程，也能直接操作电脑',
          'Astra 与 Sol 同日推出','智能体','g6,black',viz='extra:graph',lift=70,
          echo=[(2024.806,'AI 操作电脑'),(2026.173,'GPT-5.4')]),
    event('11-20','黎曼猜想','黎曼猜想 · 2026.11','黎曼 ζ 函数的非平凡零点，都在实部为 ½ 的直线上',
          'Alpöge 借助 Claude 公布 Lean 证明，后经独立复核','数学','rh,nature',viz='extra:zeros',major=395,
          echo=[(2025.55,'奥数金牌'),(Y('2026-09-08'),'千禧年难题')]),
    event('11-23','VP ≠ VNP','代数复杂性 · 2026.11','两个团队分别给出 VP 和 VNP 的分离证明',
          '这是代数电路问题，P 与 NP 仍待解答','数学','history,ams',viz='extra:vp',major=197,
          echo=[(Y('2026-10-26'),'指数时间假设')]),
    event('11-24','欧氏张量几何','欧氏张量几何 · 2026.11','AI 自创新工具，把矩阵乘法的计算代价化为几何问题',
          'OpenAI 给出矩阵乘法指数 9/4','数学工具','history,379',viz='extra:tensor',major=478,
          echo=[(Y('2026-05-20'),'单位距离反例'),(Y('2026-11-20'),'黎曼猜想')]),
    event('12-02','不变子空间','不变子空间 · 2026.12','Claude 找到反例，算子只有两个平凡的闭不变子空间',
          '复希尔伯特空间，附 Lean 形式化','数学','ams',viz='extra:sphere',major=180,
          echo=[(Y('2026-10-06'),'数学手稿')]),
    event('12-04','奇异四维球面','四维球面 · 2026.12','拓扑上相同的四维球面，可以有不同的光滑结构',
          'OpenAI 给出两条构造路线','数学','history,381',viz='extra:exotic',major=253,
          echo=[(Y('2026-09-08'),'千禧年难题')]),
    event('12-12','算术张量几何','算术张量几何 · 2026.12','AI 把张量几何带入数论，研究数之间的代数关系',
          '距欧氏张量几何公开仅 18 天','数学工具','history,382',viz='extra:arith',major=560,
          echo=[(Y('2026-11-24'),'欧氏张量几何')]),
    event('12-12','沙努尔猜想','沙努尔猜想 · 2026.12','其中一个推论，e 和 π 之间没有非零有理系数多项式关系',
          '复数版和 p 进版本均附 Lean 证明','数学','382,vsch',viz='extra:exp',major=331,
          echo=[(Y('2026-11-24'),'欧氏张量几何')]),
    event('12-14','比尔猜想','比尔猜想 · 2026.12','三个高次幂满足这个等式，三个底数就有公共素因子',
          '指数都大于 2，底数都是正整数','数学','385,vbeal',viz='beal',major=268,
          echo=[(Y('2026-12-12'),'算术张量几何')]),
]
FLASH=[
    ('10-26', '波方程局部光滑', '高维挂谷问题新进展', '数学', 'history'),
    ('10-26', 'GPT-6.1 Terra', '新型号发布', None, 'oa'),
    ('10-27', '指数时间假设', 'Claude 也公开证明', '数学', 'ams'),
    ('10-30', 'Gemini 操作电脑', 'API 正式开放', None, 'google'),
    ('11-04', 'Images 2.6', '支持生成 GIF', None, 'oa'),
    ('11-05', 'Gemini Omni 1.2', '视频模型正式开放', None, 'google'),
    ('11-10', 'Gemini 4 Carbon', '谷歌旗舰更新', None, 'google'),
    ('11-10', 'AlphaProof Code', '形式化验证复杂软件', '科研', 'code'),
    ('11-11', 'AlphaGenome 2', '研究细胞如何读取 DNA', '科研', 'gene'),
    ('11-12', 'Gemini 4 Hydrogen', '新模型开放', None, 'google'),
    ('11-13', 'ChatGPT Wallet', '授权后由助手结账', None, 'oa'),
    ('11-17', '黑洞物理', '两项理论计算取得进展', '科研', 'black'),
    ('11-18', 'Gemini 4 Neon', '新一代快速模型', None, 'google'),
    ('11-18', 'Live Translate', '谷歌推出实时翻译', None, 'google'),
    ('11-18', '芯片设计', 'AI 参与优化电路', '科研', 'chip'),
    ('11-18', 'Genie 4', '交互式世界模型', None, 'genie'),
    ('11-23', '量子算法', '形式化验证电路改进', '科研', 'quant'),
    ('11-24', '线性规划', '强多项式算法', '数学', 'history'),
    ('11-24', '向日葵猜想', '指数上界', '数学', '379'),
    ('11-24', '寻找系外行星', '从公开数据发现候选体', '科研', 'planets'),
    ('11-25', '黎曼证明精简', '紧凑版约 11 万行', '数学', 'short'),
    ('11-30', '格问题', '四篇算法论文公开', '数学', 'ams'),
    ('12-02', 'Gemini 4 Live', '实时交互 API 发布', None, 'google'),
    ('12-05', '密码学联合声明', '推动后量子迁移', '新闻', 'joint'),
    ('12-07', '41 个 Lean 命题', '数论与算术几何', '数学', 'claims'),
    ('12-08', 'Nano Banana 3', '更精确地控制绘图', None, 'nano'),
    ('12-08', '矮行星候选体', '从旧照片中找到线索', '天文', 'sky'),
    ('12-10', 'AlphaFold Kinome', '描绘细胞内的信号网络', '科研', 'kin'),
    ('12-10', 'Gemini Transcribe', '多语音频转写', None, 'google'),
    ('12-11', 'GPT-6.3 Astra', '距 6.2 发布 24 天', None, 'g63'),
    ('12-12', '奇数点 ζ 值', '与 π 的代数无关性', '数学', '382'),
    ('12-12', '沃伊塔猜想', '截断高度不等式', '数学', '383'),
    ('12-12', 'abc 猜想', '公开证明与 Lean 文件', '数学', '383,384,vabc,claims'),
    ('12-14', 'DeepSeek V4.1', '更新 Flash 版本', None, 'ds'),
    ('12-14', 'Skydive', '实时操作 Mac', None, 'skydive'),
    ('12-15', 'Lyria 4', '交互式音乐创作', None, 'lyria'),
    ('12-15', 'Gemini Decision 2', '多模态决策模型', None, 'decision'),
    ('12-15', '陶哲轩解读证明', '5 页反例扩写为 35 页', '数学', 'tao'),
]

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
    distinct=sorted({Y('2026-'+b['day']) for b in BEATS})
    prior=dict(zip(distinct,[oldend]+distinct))
    extra=0
    for bar,event_data in enumerate(BEATS,2):
        options=event_data.copy()
        ty=Y('2026-'+options.pop('day'))
        at=BASE+(bar+extra)*B
        bt=h.B(at,ty,late=True,**options)
        h.open_window(bt,at-B)
        if bt.get('viz'):bt['win']=('viz',bt['viz'],bt,False)
        h.BEATS[-1]['close']=bt['open']
        h.BEATS.append(bt)
        h.KEYS.append((at,ty))
        if h.WIDE and bt['label'] in ('黎曼猜想','算术张量几何'):
            extra+=1
            bt['feature']=True
            h.KEYS.append((at+B,ty))
        # All contributions on a single day share a calendar position.
        m=bt.get('major',bt.get('lift'))
        idx+=(150+m*3.45)*h.smooth((h.GRID-prior[ty])/(ty-prior[ty]))
        previous['rows'].append(dict(t=ty,w=m/20,label=bt['label']))
    last=BASE+(len(BEATS)+2+extra)*B
    h.KEYS.extend([(last,finish),(last+9*B,finish+.0001)])
    h.OVERVIEW=(last,last+B)
    h.BEATS[-1]['close']=last
    h._story=PchipInterpolator(*zip(*h.KEYS))
    previous.update(idx=idx,run_max=np.maximum.accumulate(idx))
    h.FLASH.extend(('2026-'+d,name,txt,tag) for d,name,txt,tag,_ in FLASH)
    h.flashes.cache_clear()
    h.CLOSING=[('从套模板，到真正会聊天','56 年'),('从算不了异或，到下赢围棋冠军','47 年'),
               ('从会聊天，到奥数金牌水平','不到 3 年'),('从吃面翻车，到视频以假乱真','2 年'),
               ('从奥数银牌，到金牌水平','1 年'),('从单位距离反例，到千禧年难题',str(days('2026-05-20','2026-09-08'))+' 天'),
               ('从千禧年难题，到黎曼猜想',str(days('2026-09-08','2026-11-20'))+' 天'),('从黎曼猜想，到开创欧氏张量几何',str(days('2026-11-20','2026-11-24'))+' 天'),('从黎曼猜想，到算术张量几何',str(days('2026-11-20','2026-12-12'))+' 天')]
    if h.WIDE:
        h.CLOSING[-2:]=[('从黎曼猜想，到创造新的数学工具',h.CLOSING[-1][1])]
    h.CLOSING_T0=h.OVERVIEW[1]+h.BEAT
    h.CLOSING_TS=[h.CLOSING_T0+i*2*h.BEAT for i in range(len(h.CLOSING)+int(h.WIDE))]
    h.QUESTION_T=h.CLOSING_TS[-1]+2*h.BEAT
    h.FADE=(h.QUESTION_T+4.8,h.QUESTION_T+6.55)
    h.DURATION=round(h.FADE[1]*30)/30
    if not h.WIDE:h.LAYOUT['y_top_ov']=.234
    if not h.WIDE:h.LAYOUT['y_base_ov']=.758
    if not h.WIDE:h.LAYOUT['closing']=(55,316,59)
    h.FORMULAS.extend((Y('2026-'+day),formula) for day,formula in [
        ('11-20','Re s = 1/2'),('11-24','ω = 9/4'),('12-12','exp(z)'),('12-14','A^x + B^y = C^z')])
    h.formula_times.cache_clear()
