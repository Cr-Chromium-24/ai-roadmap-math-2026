"""Extract the closing charts from v2026.12.17 and the current release, without redrawing them."""
from pathlib import Path
import subprocess as sp
import sys
from PIL import Image, ImageDraw, ImageFont

old,new=map(Path,sys.argv[1:3])
out=Path(__file__).resolve().parents[1]/'docs'
def font(size):
    info=sp.check_output(['fc-match','Noto Serif CJK SC','-f','%{file}|%{index}']).decode()
    file,index=info.split('|')
    return ImageFont.truetype(file,size,index=int(index))

def frame(folder,name,format_,sec):
    film=folder/f'AI-{name}-{format_}-FX.mp4'
    raw=sp.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(sec),'-i',str(film),
                         '-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
    return Image.frombytes('RGB',(1920,1080) if format_=='Horizontal' else (1080,1920),raw)

bg='#110f0d'
gold='#f8c970'
light='#fff0cf'
def heading(d,y,title):
    d.text((55,y),title,font=font(43),fill=gold,anchor='lm')
    d.line((543,y+3,2390,y+3),fill='#725938',width=2)

# The two shots correspond to the last hold before fade, irrespective of runtime.
canvas=Image.new('RGB',(2448,2382),bg)
d=ImageDraw.Draw(canvas)
for n,(film,label,seconds) in enumerate([
        ('Roadmap','AI 发展路线图',(439,363)),
        ('Mathematics','2026 AI 数学',(440,440))]):
    top=n*1188
    heading(d,top+60,label)
    for j,folder in enumerate([old,new]):
        x=54+1184*j
        t=seconds[j]
        name='前一版' if not j else '修订版'
        d.text((x+4,top+134),name,font=font(35),fill=light,anchor='lm')
        d.text((x+1144,top+134),f'{t//60:02d}:{t%60:02d}',font=font(32),
               fill='#c7b89e',anchor='rm')
        still=frame(folder,film,'Horizontal',t)
        # Identical crops on the two sides, with no rescaling.
        canvas.paste(still.crop((693,66,1849,1040)),(x,top+184))
canvas.save(out/'curve-comparison.jpg',quality=94,subsampling=0)

# Compare a main card from the original section to two new cards at the
# identical beat phase. Do not overlay text on the film itself.
canvas=Image.new('RGB',(2096,2674),bg)
d=ImageDraw.Draw(canvas)
for j,(t,caption) in enumerate([(275.736,'单位距离反例'),(306.653,'黎曼猜想'),(325.983,'算术张量几何')]):
    x=40+j*682
    d.text((x,61),caption,font=font(35),fill=gold,anchor='lm')
    d.text((x+648,61),f'{t//60:02.0f}:{t%60:04.1f}',font=font(30),fill=light,anchor='rm')
    for delta,y in [(-1.08,119),(.32,1394)]:
        shot=frame(new,'Roadmap','Vertical',t+delta)
        canvas.paste(shot.resize((648,1152),Image.Resampling.LANCZOS),(x,y))
d.text((1048,1331),'上排为事件窗预告，右上方的时钟仍在走向公布日',font=font(36),fill=light,anchor='mm')
d.text((1048,2605),'下排为节点亮起后 0.32 秒，光效随事件权重增强',font=font(36),fill=gold,anchor='mm')
canvas.save(out/'roadmap-cards.jpg',quality=94,subsampling=0)
