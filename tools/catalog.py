"""Generate the dated index from the frozen openai/math CONTENTS.md file (Apache-2.0)."""
import html,re,csv,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sha='d8a83e95f2784780115951f4e26343f0de305676'
def clean(t):
    return html.unescape(re.sub('<[^>]*>','',t)).replace('$`','').replace('`$','').strip().rstrip('.')
def export(name):
    text=Path(name).read_text()
    data=[];groups={}
    for ln in text.splitlines():
        fam=re.search(r'\*\*(\d{3})\. (.*?)\*\*',ln)
        if fam:
            k,title=fam.groups()
            groups[k]=clean(title)
            lean='[Lean]' in ln
        doc=re.match(r'^&emsp;\[(.*?)\]\((preprints/.*?\.pdf)\)',ln)
        if doc:
            title,link=doc.groups()
            data.append((k,groups[k],clean(title),f'https://github.com/openai/math/blob/{sha}/'+link,
                      f'https://github.com/openai/math/blob/{sha}/lean/docs/{k}.md' if lean else ''))
    assert len(groups)==380 and len(set(d[3] for d in data))==len(data)==752
    with (root/'docs/2026-manuscripts.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['组号','成果组标题','手稿标题','手稿原文','该组的形式化范围（如有）'])
        w.writerows(data)
if __name__=='__main__':export(sys.argv[1])
