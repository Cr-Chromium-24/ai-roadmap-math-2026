"""Generate seekable chapters in the MP4s and matching Chinese episode guides."""
from pathlib import Path
from datetime import timedelta
import csv,sys,subprocess as sp
from functools import lru_cache

base=Path(__file__).resolve().parents[2]
def refs():
    return {k:(name,url) for k,name,url in csv.reader((base/'ai_history/references.tsv').open(),delimiter='\t')}
def stamp(t):
    t=int(t)
    return f'{t//60:02d}:{t%60:02d}'
def links(codes):
    result=[]
    for k in codes.split(','):
        if k.isdigit():
            result.append(f'[编号 {k}](2026-manuscripts.csv)')
        else:
            title,link=refs()[k]
            result.append(f'[{title}]({link})')
    return ' · '.join(result)
def get(mode):
    if mode=='math':
        import mathematics as m
        events=[(0,'AI 数学这一年')]
        for b in m.DATA:
            events.append((b['start'],b['date'].replace('-','.')+'  '+b['label']))
            if b['hold']:events.append((b['out'],m.CUTTEXT[b['cut']][0]))
        events.append((m.end,'2026 年数学路线总览'))
        return events,m.duration,'AI 数学这一年'
    import continuation as cont
    cont.install(); h=cont.h
    events=[(0,'1943  神经元模型')]
    for b in h.BEATS[1:]:
        events.append((max(0,b['open']),b['title'] if not b.get('late') else h.date_label(b['year']).strftime('%m.%d')+'  '+b['label']))
    events.extend([(h.STOP[0],'时间，开始加速了'),(h.WALL[0]-.5,'数学手稿墙'),(h.OVERVIEW[0],'1943 到今天'),(h.CLOSING_T0,'从一次突破到下一次突破')])
    return sorted(events),h.DURATION,'AI 发展路线图 · 1943—2026'
def add(mode,src,dst):
    ev,dur,title=get(mode)
    times=[round(x*1000) for x,s in ev]+[round(dur*1000)]
    assert min(b-a for a,b in zip(times,times[1:]))>0
    meta=src.with_suffix('.ffmeta')
    text=';FFMETADATA1\ntitle='+title+'\ndate=2026-12-16\ncomment=改编自 Nyarlathoteppppp/video-claude 第二期。原创音效版。\n'
    for i,(_,s) in enumerate(ev):
        clean=''.join(('\\' if x in '\\#=;' else '')+x for x in s)
        text+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={times[i]}\nEND={times[i+1]}\ntitle={clean}\n'
    meta.write_text(text)
    sp.run(['ffmpeg','-v','error','-y','-i',str(src),'-f','ffmetadata','-i',str(meta),'-map','0:v:0','-map','0:a:0','-map_metadata','1','-map_chapters','1','-metadata:s:a:0','language=zho','-c','copy','-movflags','+faststart',str(dst)],check=True)
def guides():
    import continuation as c
    import mathematics as m
    c.install();h=c.h
    file=base/'docs/数学篇.md'
    lines=['# AI 数学这一年','', '2026 年 1 月 1 日至 12 月 16 日。时间码对应每个节点的开场。图中的横向间距根据事件密度调整，同一天的顺序只为便于观看。', '',
           '表中三位数对应 [752 份手稿索引](2026-manuscripts.csv) 的组号。每组可能含多篇手稿，形式化证明的覆盖范围须查该组的说明。手稿中的研究结论按作者所述列出。文中的独立复核指核对指定的 Lean 命题。学界对定理含义、归属和奖项的判断另有程序。','',
           '## 时间线与出处','','| 片中 | 公布日期 | 节点与内容 | 相关进展 | 查证 |','|---|---|---|---|---|']
    for b in m.DATA:
        extra=f"<br>**{stamp(b['out'])}**  {m.CUTTEXT[b['cut']][0]}" if b['hold'] else ''
        lines.append(f"| {stamp(b['start'])} | {b['date']} | **{b['label']}**<br>{b['explanation']}{extra} | {'<br>'.join(b['notes'])} | {links(b['source'])} |")
    lines.extend(['','## 日期与证据','',
    '1. 早期题库节点使用社区记录日期，或人类作者发布解读论文的日期。1 月的阶乘整除解答在 1 月 6 日进入记录，1 月 12 日有了讲解稿。',
    '2. 5 月画面用 16 点小例子比较计数。论文的结论是对无穷多个 n，单位距离点对数至少达到 n 的 1+δ 次幂，其中 δ 是一个固定的正数。小图只解释计数方式。',
    '3. 9 月 8 日的结果采用光滑外力，涉及克雷问题允许的负面情形。不能外推到无外力方程。光滑外力与无界速度可以同时出现。流线动画仅为概念示意。',
    '4. 10 月 6 日公开的 722 份手稿涵盖 372 组结果。10 月 7 日撤回 3 篇。片中选取代表性结论，完整列表以 12 月 16 日截取的目录为准。'+links('oct,oct7,history')+'。',
    '5. 11 月 20 日的时间点采用 Alpöge 公告日。MIT 的独立复核记录同时给出检查步骤与已知局限。11 月 24 日的欧氏张量几何与 12 月 12 日的算术张量几何对应两批不同的公开手稿。后者英文名为 Arithmetic tensor geometry。',
    '6. 12 月 7 日公布的是命题。12 月 12 日独立复核团队收到证明文件。[41 条命题及其复核入口](41-statements.csv) 可逐项查阅。OpenAI 同日在另一个项目中公开的论文署期多为 12 月 11 日。成片统一用项目发布记录的日期。'])
    file.write_text('\n'.join(lines)+'\n')
    event_refs=['history','claude','g6,black','genie','rh,nature','history,ams','history,379','ams','history,381','sky','g63','history,382','382,vsch','383,384,vabc,claims','385,vbeal','tao']
    lines=['# AI 发展路线图','', '完整时间线从 1943 年到 2026 年 12 月 16 日。片中可以用支持章节的播放器直接跳转。', '',
           '## 两次突破之间','', '| 起点 | 终点 | 相隔 |','|---|---|---:|']
    for n1,d1,n2,d2 in [
       ('ChatGPT（GPT-3.5）','2022-11-30','本片截止日',c.TODAY),
       ('单位距离反例','2026-05-20','NS 有外力解答','2026-09-08'),
       ('NS 有外力解答','2026-09-08','黎曼猜想','2026-11-20'),
       ('黎曼猜想','2026-11-20','欧氏张量几何','2026-11-24'),
       ('黎曼猜想','2026-11-20','算术张量几何','2026-12-12'),
       ('欧氏张量几何','2026-11-24','算术张量几何','2026-12-12')]:
        lines.append(f'| {n1} · {d1} | {n2} · {d2} | {c.days(d1,d2)} 天 |')
    lines+=['','日期按两个公历日期直接相减，不重复计入起始日。片头 83 年与 1943 至 2022 年的 79 年按年份差计算。','','## 原片之后的主要节点','','| 片中 | 日期 | 画面 | 资料 |','|---|---|---|---|']
    late=[b for b in h.BEATS if b.get('late')]
    assert len(late)==len(event_refs)
    for b,ref in zip(late,event_refs):
        lines.append(f"| {stamp(b['at'])} | {h.date_label(b['year'])} | **{b['label']}**<br>{b['desc']} | {links(ref)} |")
    lines+=['','## 曲线旁的新闻','', '| 日期 | 新闻 | 内容 | 来源 |','|---|---|---|---|']
    codes=['history','oa','ams','google','oa','google','google','code','gene','google','oa','black','google','google','chip','quant','history','379','planets','short','ams','google','joint','claims','nano','kin','google','382','383','ds','skydive','lyria','decision']
    assert len(codes)==len(c.FLASH)
    for (d,title,info,_),code in zip(c.FLASH,codes):
        lines.append(f'| {d} | {title} | {info} | {links(code)} |')
    lines+=['','## 章节索引','', '历史段保留上游的[里程碑表与出处](../ai_history/milestones.csv)。原始数据的权重用于构图，新增的光效权重用于叙事。','']
    lines+=['- '+stamp(t)+'　'+title for t,title in get('full')[0]]
    (base/'docs/完整版.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
    if len(sys.argv)==1:guides()
    else:add(sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]))
