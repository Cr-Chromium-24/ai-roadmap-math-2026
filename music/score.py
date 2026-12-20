"""Two original instrumental scores. Seconds refer to picture, not wall time.
Each cue chooses a harmony per bar. Four pairs of quavers fill one history
bar. The mathematics piece groups six or eight smaller pulses per bar.
"""
import random
from math import sin,cos,pi
from collections import namedtuple
Event=namedtuple('Event','at instrument note gain duration pan')
# bass, cello, inner voices and colour tones. Written at sounding pitch (C4=60).
chords={
 'a':(33,45,52,57,60,64,71,76),
 'd':(38,50,53,57,62,65,69,76),
 'e':(40,47,52,55,59,62,67,71),
 'F':(41,48,53,57,60,67,69,76),
 'C':(36,48,55,60,64,67,74,76),
 'G':(31,43,50,55,59,62,69,74),
 's':(31,43,50,55,60,62,67,74),
 'b':(35,47,50,55,59,62,67,74),
 'x':(33,45,52,57,62,64,69,76),
 'r':(40,47,52,57,60,64,67,72),
 'm':(38,45,50,57,60,64,69,74),
 'D':(38,45,50,57,62,66,69,76),
 'A':(33,45,52,57,61,64,71,76),
 'B':(34,46,53,58,62,65,69,74),
 'g':(31,43,50,55,58,62,69,74),
 'j':(36,43,48,55,60,62,65,72),
}
# Each tuple gives the phrase boundary, the chord sequence, the developing
# orchestration and a dynamic. A new downbeat lands exactly on each boundary.
HISTORY=[
 (1.37,'aFrGsCbraGs','wire',.48),
 (43.886,'xFre','snow',.32),
 (59.349,'CaFde','thaw',.67),
 (78.668,'mFse','snow',.39),
 (94.11,'aGF','wire',.56),
 (105.72,'CbdFa','thaw',.67),
 (125.039,'FCGsCGrF','flight',.79),
 (155.944,'aGFCdeFGax','engine',.91),
 (194.582,'x','stop',.23),
 (198.437,'aFGrdFGs','flight',.87),
 (229.366,'CFaG','thaw',.76),
 (244.81,'aGFCdFex','engine',.96),
 (275.74,'Fsa','summit',1.0),
 (287.323,'ds','tide',.81),
 (295.055,'aGe','engine',.91),
 (306.653,'CG','summit',1.0),
 (314.385,'DGb','flight',.94),
 (325.983,'AFx','summit',1.0),
 (337.581,'FrG','thaw',.74),
 (349.179,'aFs','after',.51),
 (359.8105,'C','end',.49),
 (366.3666667,'','',0)]
CINEMA=[row for row in HISTORY if row[0]<306]+[
 (306.653,'CsG','summit',1.0),
 (318.251,'DGb','flight',.94),
 (329.849,'ADFx','summit',1.0),
 (345.313,'dG','engine',.82),
 (353.045,'CFs','summit',1.0),
 (364.643,'FrG','thaw',.74),
 (376.241,'aFs','after',.51),
 (386.8725,'C','end',.49),
 (11803/30,'','',0)]
MATHEMATICS=[
 (0.,'m','glass',.56),
 (5.35,'dFBsmFgCaBFgmC','lattice',.59),
 (54.91,'dFC','flight',.78),
 (67.68,'gBmCdFaC','glass',.63),
 (94.38,'FsjBdm','lattice',.68),
 (113.71,'gBFsC','tide',.74),
 (131.07,'dBgx','summit',.9),
 (147.79,'FsC','orbit',.79),
 (158.09,'mFBCdgaC','lattice',.65),
 (184.01,'gCdFBF','orbit',.74),
 (203.34,'mFBgCdxC','engine',.81),
 (228.69,'dB','snow',.38),
 (235.10,'gFjC','glass',.61),
 (248.30,'Bgs','tide',.76),
 (259.25,'D','summit',1.),
 (262.38,'mFC','zeros',.57),
 (273.88,'Fgs','tide',.72),
 (284.30,'DBCs','summit',.97),
 (298.88,'gFdCaFmG','orbit',.79),
 (325.08,'Bg','glass',.68),
 (332.07,'FBC','tide',.73),
 (341.78,'mBs','engine',.89),
 (353.29,'DGeA','summit',1.),
 (369.46,'dFBC','flight',.9),
 (384.80,'gCFadBGs','engine',.97),
 (412.82,'DBFs','summit',.94),
 (426.59,'d','thaw',.71),
 (429.22,'BgCs','after',.51),
 (441.33,'m','end',.45),
 (447.333333,'','',0)]

# Melodic fragments in quavers and scale positions of the voiced chord.
# The lifted ninth in the opening returns over three different bass notes.
LINES=[
 [(0,3),(1.5,5),(3,6),(5,5),(6,4)],
 [(.5,4),(2,5),(4,3),(6.5,2)],
 [(0,4),(2.5,3),(3,5),(4.5,7),(7,6)],
 [(0,5),(3,4),(6,3)],
 [(0,6),(1,7),(2.5,5),(4,3),(5.5,4),(6.5,5)],
 [(0,6),(3,5),(4,4),(6,3),(7.5,4)],
 [(0,5),(2,6),(3,7),(5,6),(6,4)],
 [(0,4),(1.5,5),(3,3),(6,2)]]
ARCS=[
 [1,2,3,5,4,3,2,3],
 [1,3,5,6,4,5,3,2],
 [2,4,3,2,5,4,3,5],
 [1,2,4,3,5,6,5,3]]
def score(mode):
    math=mode=='math'
    cues=MATHEMATICS if math else CINEMA if mode=="cinema" else HISTORY
    rng=random.Random(41+int(math))
    events=[]
    def put(t,k,n,g,dur,pan=0):
        # A little hand timing in the acoustic instruments.
        human=k not in ('bass','drum','air','pulse','dust')
        t+=rng.uniform(-.011,.012) if human else 0
        events.append(Event(t,k,n,g*(rng.uniform(.91,1.05) if human else 1.),dur,pan))
    if not math:
        put(.13,'keys',64,.69,2.5,-.18)
        put(.67,'harp',71,.42,1.53,.36)
    for section,((at,progress,part,dyn),(until,*_)) in enumerate(zip(cues,cues[1:])):
        bar=(until-at)/len(progress)
        if part in ('flight','engine','summit','orbit','tide'):
            put(at-1.34,'air',0,dyn*.37,1.84,.06)
        for j,key in enumerate(progress):
            v=chords[key]
            def atone(k,p,level,sustain,when,pan=0):
                put(t+when*e,k,p,g*level,sustain*e,pan)
            t=at+bar*j
            e=bar/8
            g=dyn*(.88+.15*sin(pi*(j+.54)/len(progress)))
            if part=='stop':
                put(t,'keys',57,.53,2.25)
                put(t+.014,'keys',69,.26,1.2)
                continue
            if part=='end':
                for z in range(1,8):
                    put(t+(z-1)*.078,'keys',v[z],.62-.042*z,5.05,.095*(z-4))
                put(t+.52,'glass',v[4]+12,.29,4.91,.18)
                put(t-.18,'low',v[1],.42,4.9,-.24)
                continue
            peak=part in ('summit','engine','flight')
            moving=part in ('lattice','orbit','tide') or peak
            # Cello and violin sections exchange sustained thirds and fifths.
            atone('low',v[1],.66 if part!='snow' else .46,8.9,-.52,.2)
            if j or part not in ('wire','glass','lattice'):
                atone('bow',v[4],.38 if not peak else .52,8.55,-.42,-.45)
            if peak or part in ('tide','zeros','after'):
                atone('bow',v[5 if j%2 else 6],.34 if peak else .26,8.4,-.36,.45)
                atone('low',v[2],.39,8.35,-.28,-.22)
            if part not in ('snow','after','glass','wire'):
                atone('bass',v[0],.71 if peak else .53,7.91,0)
            if part=='snow':
                for pos,step in [(0,2),(2.5,4),(6,6)][:2+j%2]:
                    atone('keys',v[step],1.31,6,pos,-.12)
                atone('glass',v[4]+12,.63,6.7,2.5,.4)
                continue
            if part=='zeros':
                # Isolated notes trace the ascent of the critical line.
                for q in range(5):
                    atone('harp',v[2+q],.87-.043*q,6,q*1.55,.34)
                    atone('glass',v[2+q]+12,.31,5.5,q*1.55+.72,-.4)
                continue
            atone('keys',v[1],.95 if not peak else .76,7.3,0,-.18)
            atone('keys',v[2],.62,5.8,.087,-.15)
            if part in ('tide','summit','flight','thaw'):
                atone('keys',v[3],.52,6,.19,-.1)
            # Two related themes. The second turns the first into a mirror canon.
            line=LINES[(j+section*2)%8]
            if math:line=[(t,9-p if p>=2 else 6) for t,p in line]
            for w,(pos,slot) in enumerate(line):
                if part in ('after','wire') and w%2:continue
                if part=='tide' and j==len(progress)-1 and pos>4:continue
                if part in ('engine','lattice') and j%4==3 and w>1:continue
                pitch=v[slot]
                if pitch<56:pitch+=12
                accent=1.19 if w==0 else .94 if w%2==0 else .76
                atone('keys' if not math or part in ('after','glass','summit') else 'harp',pitch,accent,4.12,pos,-.17 if not math else .32)
                if math and part in ('glass','lattice','orbit'):
                    atone('pluck',pitch-12 if pitch>=67 else pitch,.36,1.54,pos+1.5,-.52)
                if (part in ('thaw','glass','wire','after') and w==0) or (peak and w==2):
                    atone('glass',pitch+(12 if pitch<73 else 0),.35,4.27,pos,.4)
            if not moving:continue
            arc=ARCS[(j+section)%4]
            if math and part in ('orbit','lattice','tide'):
                positions=[i*8/6 for i in range(6)]
            else:positions=range(8)
            for z,pos in enumerate(positions):
                amp=.59 if z in (0,3,6) else .35
                if part=='tide':amp*=.45+.7*(j+pos/8)/len(progress)
                atone('harp' if not math else 'keys',v[arc[z]]+(12 if z%4==3 and part=='summit' else 0),amp,2.67,pos,.42 if not math else -.36)
                if part in ('engine','summit','orbit') and z%2:
                    atone('pluck',v[arc[7-z]]+12,.36,1.7,pos+.5,-.58 if z%4==1 else .52)
            if part not in ('lattice','tide'):
                rhythm=(0,2,3.5,4,6,7) if part=='engine' else (0,1.5,3,4,5.5,7)
                for z,pos in enumerate(rhythm):
                    atone('spic',v[[1,2,1,3,2,1][z]],.51 if z%3==0 else .35,1.6,pos,.16)
                    if peak:atone('pulse',v[0],.44 if z%3==0 else .29,.83,pos)
                atone('drum',5 if j==0 and peak else 2,.92 if j==0 else .57,4.7,0)
                if j%2==1:atone('drum',2,.39,2.6,5)
                for z in (1,3,4.5,6,7.5):
                    atone('dust',0,.23 if z!=3 else .39,.67,z,.38*cos(z))
            if part in ('summit','flight'):
                # Long high answer, then a descending cadence.
                atone('bow',v[5]+(12 if v[5]<64 else 7 if v[5]==67 else 0),.27,5.48,.31,-.27)
                atone('bow',v[4]+12,.26,3.48,5.03,-.27)
            if part=='tide':
                for z in range(8):
                    if j<len(progress)//2 and z%2:continue
                    atone('spic',v[1+z%2],.31+.37*(j+z/8)/len(progress),1.4,z,-.17)
                if j==len(progress)-1:put(until-2.32,'air',0,.46,2.75,-.08)
    if math:
        # Invert the critical-line shot's smoothstep so the glass notes sound
        # at the actual heights of the nine labelled imaginary parts.
        for i,(z,pitch) in enumerate(zip(
            (14.134725,21.022040,32.935062,40.918719,52.970321,65.112544,77.144840,88.809111,98.831194),
            (62,65,69,72,74,77,81,84,88))):
            lo,hi=0.,1.
            for _ in range(24):
                q=(lo+hi)/2
                if q*q*(3.-2.*q)<(8.8*z+14)/900:lo=q
                else:hi=q
            put(262.38+4.9*q,'glass',pitch,.45-.019*i,1.35,-.51+i*.127)
        # Shift from the square lattice to a staggered one in the unit-distance cut.
        for j,pitch in enumerate([62,69,74,77,65,69,72,77,81,84]):
            pos=j*.32 if j<4 else 1.54+(j-4)*.215
            put(58.36+pos,'pluck',pitch,.46,1.01,-.6 if j<4 else .6)
    else:
        # Four sparse statements become a single run, then resolve at the question.
        ending_delay=cues[-2][0]-HISTORY[-2][0]
        for j,t0 in enumerate((342.4135,346.2795,350.1455,354.0115,357.8775)):
            for k,pitch in enumerate(((60,67),(62,67),(60,64,69),(65,69,72,76),(62,67,69,74,79))[j]):
                put(t0+ending_delay+.08+k*.9/(j+1),'harp',pitch,.49,1.83,-.5+.23*k)
    return sorted(events),cues[-1][0]
