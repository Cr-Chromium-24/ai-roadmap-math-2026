"""Render four picture masters, mix two soundtracks and package eight chaptered MP4s."""
from pathlib import Path
import argparse,hashlib,subprocess as sp,sys,shutil,json
HERE=Path(__file__).resolve().parent
titles={'full':('AI-Roadmap','1943-2026','AI 发展路线图 · 1943—2026','星火',10991),
        'math':('AI-Mathematics','2026','AI 数学这一年','临界线',13420)}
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
def checksums(dest):
    files=sorted(dest.glob('AI-*-*.mp4'))
    assert len(files)==8
    lines=[]
    for f in files:
        with f.open('rb') as stream: sha=hashlib.file_digest(stream,'sha256').hexdigest()
        lines.append(f'{sha}  {f.name}\n')
    (dest/'SHA256SUMS.txt').write_text(''.join(lines),encoding='ascii')
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=HERE/'build')
    parser.add_argument('--existing-roadmap',type=Path,help='Reuse a current-cut 9:16 master with the matching timeline.')
    parser.add_argument('--redo',action='store_true')
    args=parser.parse_args()
    root=args.out.resolve()
    music=root/'music'
    dest=root/'editions'
    dest.mkdir(exist_ok=True,parents=True)
    media={}
    for mode,(stub,suffix,*_) in titles.items():
        for orient,folder in [('Vertical','9x16'),('Horizontal','16x9')]:
            movie=root/folder/f'{stub}-{suffix}.mp4'
            if orient=='Vertical' and mode=='full' and args.existing_roadmap:
                movie=args.existing_roadmap.resolve()
            elif not movie.exists() or args.redo:
                flags=['--landscape'] if orient=='Horizontal' else []
                run(sys.executable,HERE/'render.py',mode,'--out',root,*flags,*(['--redo'] if args.redo else []))
            meta=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
                    '-show_entries','stream=nb_frames,width,height','-of','json',str(movie)]))['streams'][0]
            shape=(1920,1080) if orient=='Horizontal' else (1080,1920)
            if (meta['width'],meta['height'])!=shape or int(meta['nb_frames'])!=titles[mode][-1]:
                parser.error(f'{movie} does not match this cut. Rebuild with --redo and omit --existing-roadmap.')
            target=dest/f'{stub}-{orient}-FX.mp4'
            if movie!=target:shutil.copyfile(movie,target)
            media[mode,orient]=target
    run(sys.executable,HERE/'music/studio.py','both','--out',music)
    for mode,(stub,*_) in titles.items():
        track=music/(mode+'-mix.m4a')
        mix(mode,media[mode,'Vertical'],music/(mode+'-score.wav'),track)
        for orient in ('Vertical','Horizontal'):
            mux(mode,media[mode,orient],track,dest/f'{stub}-{orient}-Music.mp4')
    checksums(dest)
    run(sys.executable,HERE/'tools/check_axis.py')
    run(sys.executable,HERE/'tools/check.py',*sorted(dest.glob('*.mp4')))
if __name__=='__main__':main()
