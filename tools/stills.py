"""Extract stills and make the two five-shot contact sheets directly from the encoded MP4 files."""
import subprocess as sp,sys
from pathlib import Path
from PIL import Image
from io import BytesIO
base=Path(__file__).resolve().parent.parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else base/'build'
for name,shots in [('AI-Roadmap-1943-2026',[46.5,126.7,197,341.81,439.4]),('AI-Mathematics-2026',[63,140,260.1,269,362])]:
    movie=src/(name+'.mp4')
    if not movie.is_file():continue
    sheet=Image.new('RGB',(5*324+4*9,576),(23,19,13))
    for i,t in enumerate(shots):
        raw=sp.check_output(['ffmpeg','-v','error','-threads','2','-ss',str(t),'-i',str(movie),'-frames:v','1','-vf','scale=324:576:flags=lanczos','-f','image2pipe','-vcodec','png','-'])
        sheet.paste(Image.open(BytesIO(raw)),(333*i,0))
    sheet.save(base/'docs'/(name+'.jpg'),quality=94,subsampling=0)
