"""Render the two 30 fps films as recoverable, independently encoded chunks."""
import subprocess as sp,sys,os,time,argparse,json
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'manim/scenes'))
if "--landscape" in sys.argv:os.environ["ROADMAP_ORIENT"]="landscape"
import ai_history_film as h
from math import ceil
def produce(mode):
    if mode=='math':
        import mathematics
        if h.WIDE:
            import wide_math
            return wide_math.frame,mathematics.duration,mathematics.cues
        return mathematics.frame,mathematics.duration,mathematics.cues
    import continuation
    continuation.install()
    return h.render_frame,h.DURATION,[(b['at'],b.get('major',b.get('lift',32)) if not b.get('setback') else -1) for b in h.BEATS]
def chunk(func,first,last,path):
    pth=path.with_suffix('.part.mp4')
    params=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{h.W}x{h.H}','-r','30','-i','-','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-g','60','-movflags','+faststart',str(pth)]
    start=time.monotonic()
    p=sp.Popen(params,stdin=sp.PIPE)
    try:
        for j in range(first,last):
            s=func(j/30.)
            p.stdin.write(s.get_data())
            if j%450==449: print(f'{j//30+1:3} s · {(j+1-first)/(time.monotonic()-start):.1f} fps',flush=True)
    finally:
        p.stdin.close();ret=p.wait()
    if ret: raise RuntimeError(ret)
    pth.replace(path)
    print(path.name,first,last,path.stat().st_size,flush=True)
def run():
    pa=argparse.ArgumentParser()
    pa.add_argument('mode',choices=['full','math'])
    pa.add_argument('--out',type=Path,default=here/'build')
    pa.add_argument('--only',choices=['act1','act2','mux','all'],default='all')
    pa.add_argument('--landscape',action='store_true')
    pa.add_argument('--redo',action='store_true')
    a=pa.parse_args();out=a.out.resolve()/("16x9" if h.WIDE else "9x16");out.mkdir(parents=True,exist_ok=True)
    if a.mode=='math' and a.only in ('act1','act2'):pa.error("Use --only all or mux for the math cut.")
    func,dur,cues=produce(a.mode)
    frames=round(dur*30)
    edges=[0,3600,6600,8743] if a.mode=='full' else [0]
    if a.only!='act1':edges.extend(range(edges[-1]+1800,frames,1800));edges.append(frames)
    parts=[]
    for start,stop in zip(edges,edges[1:]):
        path=out/f'{a.mode}_{start:05}.mp4'
        parts.append(path)
        if a.only=='act2' and start<8743 or a.only=='mux':continue
        if not path.exists() or a.redo:chunk(func,start,stop,path)
    if a.only=='act1':return
    from sound import master
    wav=out/(a.mode+'.wav')
    master(cues,frames/30,wav,a.mode)
    lst=out/(a.mode+'.txt')
    lst.write_text(''.join(f"file '{p.name}'\n" for p in parts))
    dest=out/('AI-Roadmap-1943-2026.mp4' if a.mode=='full' else 'AI-Mathematics-2026.mp4')
    sp.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(lst),'-i',str(wav),'-map','0:v','-map','1:a','-c:v','copy','-af',f'loudnorm=I=-17:TP=-1.5:LRA=11,aresample=48000,apad,atrim=end_sample={frames*1600},asetpts=N/SR/TB','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart',str(dest)],check=True)
    verify=json.loads(sp.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(dest)]))['streams']
    assert int(verify[0]['nb_frames'])==frames
    import chapters
    final=dest.with_name(dest.stem+'.chaptered.mp4')
    chapters.add(a.mode,dest,final)
    final.replace(dest)
    print(dest,dur,frames)
if __name__=='__main__':run()
