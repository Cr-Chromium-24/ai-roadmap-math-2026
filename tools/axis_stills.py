"""Side-by-side strips from the old and current 9:16 math films for visual QA."""
from pathlib import Path
import subprocess as sp,sys
from PIL import Image, ImageFont, ImageDraw
root=Path(__file__).resolve().parents[1]
def font(size,chinese=False):
    family='Noto Serif CJK SC' if chinese else 'DejaVu Serif'
    path=sp.check_output(['fc-match',family,'-f','%{file}']).decode()
    return ImageFont.truetype(path,size)
def strips(src):
    w,h=1080,78
    data=sp.check_output(['ffmpeg','-v','error','-threads','1','-ss','429.2','-i',str(src),
        '-vf','crop=1080:78:0:1562,fps=5','-frames:v','15','-pix_fmt','rgb24','-f','rawvideo','-'])
    return [Image.frombytes('RGB',(w,h),data[k*w*h*3:(k+1)*w*h*3]) for k in [0,2,4,6,8,10,13]]
old,new=sys.argv[1:]
canvas=Image.new('RGB',(2376,798),'#100f0e')
draw=ImageDraw.Draw(canvas)
for j,(x,label,src) in enumerate([(170,'前一版',old),(1260,'修订版',new)]):
    draw.text((x+24,24),label,font=font(36,True),fill='#ffe4a6',anchor='lt')
    for i,strip in enumerate(strips(src)):
        y=96+98*i
        canvas.paste(strip,(x,y))
        if j==0:draw.text((27,y+39),f'07:{[9.2,9.6,10.,10.4,10.8,11.2,11.8][i]:04.1f}',font=font(27),fill='#d5cbb6',anchor='lm')
        draw.line((x+20,y+88,x+1058,y+88),fill='#302821',width=1)
canvas.save(root/'docs/Math-axis.jpg',quality=94,subsampling=0)
