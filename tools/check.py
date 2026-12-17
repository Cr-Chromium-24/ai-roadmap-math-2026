"""Check source consistency. With video paths, also inspect stream and chapter metadata."""
from pathlib import Path
import csv,sys,subprocess as sp,json
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'manim/scenes'))
sys.path.insert(0,str(root))
from music.score import score
from make_editions import titles
import chapters,continuation as co,mathematics as m
co.install()
h=co.h
def check():
    assert h.clock_str(h.story(h.DURATION-1))[0]=='2026.12.16'
    assert co.days('2022-11-30',co.TODAY)==1477
    assert [rhs for lhs,rhs in h.CLOSING[-4:]]==['111 天','73 天','4 天','22 天']
    assert len(h.BEATS)==67, len(h.BEATS)
    for mode in ('math','full'):
        notes,total=score(mode)
        assert round(total*30)==titles[mode][-1]==round(chapters.get(mode)[1]*30)
        if mode=='full':
            drums=[e.at for e in notes if e.instrument=='drum']
            for b in h.BEATS:
                if b.get('late'):
                    assert min(abs(t-b['at']) for t in drums)<1/30,b['label']
    for b in h.BEATS:
        assert abs(h.story(b['at'])-b['year'])<1e-5,b['title']
    for b in m.DATA:
        assert len(b['notes'])==3 and len(h.wrap(b['explanation'],14))<=4
        assert len(chapters.links(b['source']))>0
        assert b['day']<=m.datetime.date.fromisoformat(co.TODAY)
    assert len(m.DATA)==53 and sum(b['hold']>0 for b in m.DATA)==8
    assert m.duration>h.DURATION-258
    for weights in [{b['label']:b.get('major',0) for b in h.BEATS},{b['label']:b['power'] for b in m.DATA}]:
        assert weights['算术张量几何']>weights['欧氏张量几何']>weights['黎曼猜想']>max(weights['千禧年难题'],weights.get('数学手稿',0),weights.get('数学手稿墙',0))
    with (root/'docs/2026-manuscripts.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))[1:]
    assert len(set(q[0] for q in rows))==380 and len(set(q[3] for q in rows))==752
    for b in (h.BEATS[0],h.BEATS[-12],h.BEATS[-5],h.BEATS[-1]):
        assert h.render_frame(b['at']+.4).get_height()==1920
    for b in m.DATA:
        assert m.frame(b['hit']+.53).get_width()==1080
        if b['hold']:assert m.frame(b['out']+3).get_height()==1920
    for path in sys.argv[1:]:
        mode='math' if 'Mathematics' in path else 'full'
        report=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',path]))
        v,a=report['streams'][:2];ev,dur,_=chapters.get(mode)
        wide=('Horizontal' in Path(path).stem or '16x9' in Path(path).parts)
        assert (v['width'],v['height'])==((1920,1080) if wide else (1080,1920))
        assert (v['avg_frame_rate'],v['codec_name'],v['pix_fmt'])==('30/1','h264','yuv420p')
        assert a['sample_rate']=='48000'
        assert abs(float(v['start_time'])-float(a['start_time']))<.002
        assert a['codec_name']=='aac' and a['channels']==2
        assert int(v['nb_frames'])==round(dur*30) and abs(float(a['duration'])-dur)<.002
        assert len(report['chapters'])==len(ev)
        for ch,(t,name) in zip(report['chapters'],ev):
            assert abs(float(ch['start_time'])-t)<.002 and ch['tags']['title']==name
        print(path,v['nb_frames'],'frames,',len(ev),'chapters')
    if len(sys.argv)==9:
        from itertools import product
        files={Path(p).stem:Path(p) for p in sys.argv[1:]}
        def digest(path,stream):
            return sp.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:'+stream+':0',
                '-c','copy','-f','hash','-hash','sha256','-']).strip()
        for title in ['AI-Roadmap','AI-Mathematics']:
            tracks={}
            for orient,sound in product(('Vertical','Horizontal'),('FX','Music')):
                fname=files[f'{title}-{orient}-{sound}']
                tracks[orient,sound]=(digest(fname,'v'),digest(fname,'a'))
            for layout in ['Vertical','Horizontal']:
                assert tracks[layout,'FX'][0]==tracks[layout,'Music'][0]
                assert tracks[layout,'FX'][1]!=tracks[layout,'Music'][1]
            for sound in ['Music','FX']:
                assert tracks['Horizontal',sound][1]==tracks['Vertical',sound][1]
            print(title,'matched video and audio streams')
    print("Source and timeline checks passed")
if __name__=='__main__':check()
