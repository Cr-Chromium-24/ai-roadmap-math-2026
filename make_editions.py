"""Build only the horizontal roadmap and its two soundtracks."""
from pathlib import Path
import argparse,hashlib,subprocess as sp,sys,shutil,os
HERE=Path(__file__).resolve().parent
titles={'full':('AI-Roadmap','1943-2026','AI 发展路线图 · 1943—2026','星火',10991),
        'math':('AI-Mathematics','2026','AI 数学这一年','临界线',13420)}
titles['cinema']=(*titles['full'][:-1],11223)
def run(*args):
    sp.run([str(x) for x in args],check=True)
def mix(mode,fx,score,out):
    # The two picture formats share this exact AAC stream. Trim to sample-exact
    # duration at 48 kHz. Keep the original stereo sound effects in the foreground.
    total=titles[mode][-1]*1600
    graph=('[0:a:0]aresample=48000,volume=0.54[fx];'
           '[1:a:0]aresample=48000,volume=0.84[score];'
           '[fx][score]amix=inputs=2:normalize=0:duration=longest,'
           'alimiter=limit=0.825:attack=5:release=85:level=0:latency=1,'
           f'apad,atrim=end_sample={total},asetpts=N/SR/TB[a]')
    run('ffmpeg','-nostdin','-v','error','-y','-i',fx,'-i',score,'-filter_complex',graph,
        '-map','[a]','-map_chapters','-1','-map_metadata','-1','-c:a','aac','-ar','48000','-b:a','256k',out)
def mux(mode,fp,track,movie):
    _,_,name,song,_=titles[mode]
    run('ffmpeg','-v','error','-nostdin','-y','-i',fp,'-i',track,'-map','0:v:0','-map','1:a:0',
        '-map_chapters','0','-map_metadata','0','-c','copy','-metadata:s:a:0','language=zho',
        '-metadata',f'title={name} · 配乐版','-metadata',f'comment=原创配乐《{song}》与音效。改编自 Nyarlathoteppppp/video-claude 第二期。',
        '-movflags','+faststart',movie)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=HERE/'build'/'roadmap-wide')
    parser.add_argument('--redo',action='store_true')
    args=parser.parse_args()
    root=args.out.resolve()
    dest=root/'editions'
    dest.mkdir(exist_ok=True,parents=True)
    os.environ['ROADMAP_ORIENT']='landscape'
    run(sys.executable,HERE/'render.py','full','--out',root,'--landscape',
        *(['--redo'] if args.redo else []))
    fx=dest/'AI-Roadmap-Horizontal-FX.mp4'
    music=dest/'AI-Roadmap-Horizontal-Music.mp4'
    shutil.copyfile(root/'16x9'/'AI-Roadmap-1943-2026.mp4',fx)
    run(sys.executable,HERE/'music/studio.py','cinema','--out',root)
    mix('cinema',fx,root/'cinema-score.wav',root/'music.m4a')
    mux('full',fx,root/'music.m4a',music)
    run(sys.executable,HERE/'tools/check_axis.py','--history')
    run(sys.executable,HERE/'tools/check.py',fx,music)
    with (dest/'SHA256SUMS.txt').open('w') as sums:
        for movie in [fx,music]:
            with movie.open('rb') as stream:
                print(hashlib.file_digest(stream,'sha256').hexdigest(),movie.name,sep='  ',file=sums)
if __name__=='__main__':main()
