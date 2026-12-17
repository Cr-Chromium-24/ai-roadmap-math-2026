"""Recreate the stills in the release guide, using final encoded frames."""
from pathlib import Path
import subprocess as sp,sys
from io import BytesIO
from PIL import Image
base=Path(__file__).resolve().parents[1]
out=base/'docs'
source=Path(sys.argv[1]) if len(sys.argv)>1 else base/'build'/'editions'
def frame(movie,t,w,h):
    data=sp.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(t),'-i',str(movie),'-frames:v','1',
                 '-vf',f'scale={w}:{h}:flags=lanczos','-f','image2pipe','-vcodec','png','-'])
    return Image.open(BytesIO(data))
for name,shots in [('AI-Roadmap',[46.5,126.7,197,341.81,439.4]),('AI-Mathematics',[63,140,260.1,269,362])]:
    movie=source/f'{name}-Vertical-FX.mp4'
    if movie.exists():
        sheet=Image.new('RGB',(1656,576),(23,19,13))
        for i,t in enumerate(shots):sheet.paste(frame(movie,t,324,576),(333*i,0))
        sheet.save(out/(name+('-1943' if name=='AI-Roadmap' else '')+'-2026.jpg'),quality=94,subsampling=0)
for name,shots in [('AI-Roadmap',[46.5,126.7,341.81,439.4]),('AI-Mathematics',[63,140,269,353.6])]:
    movie=source/f'{name}-Horizontal-FX.mp4'
    if not movie.exists():continue
    sheet=Image.new('RGB',(1682,954),(30,28,22))
    for j,t in enumerate(shots):sheet.paste(frame(movie,t,832,468),(850*(j%2),486*(j//2)))
    sheet.save(out/(name+'-16x9.jpg'),quality=94,subsampling=0)
