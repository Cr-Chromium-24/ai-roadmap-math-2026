"""Original Foley and interface cues. No background songs or external samples."""
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
import numpy as np,math
F=48000
def master(cues,duration,target,mode):
    rng=np.random.default_rng(20261216)
    out=np.zeros((round(F*duration),2),np.float32)
    def put(t,v,pan=0):
        b=round(t*F); start=max(0,b);end=min(len(out),b+len(v))
        if start>=end:return
        for i,p in enumerate([-1,1]):
            out[start:end,i]+=v[start-b:end-b]*math.sqrt((1+p*pan)/2)
    def noise(t,lo=300,hi=1500):
        y=sosfilt(butter(3,[lo,hi],btype='band',fs=F,output='sos'),rng.standard_normal(len(t)))
        return y/(np.std(y)+1e-9)
    def seq(sec):return np.arange(round(sec*F))/F
    def pip(at,f,level,pan=0,life=.47):
        u=seq(life)
        env=np.exp(-5*u/life)*np.minimum(1,u*550)
        put(at,level*env*(np.sin(2*np.pi*f*u)+.28*np.sin(2*np.pi*f*2.016*u)+.13*np.sin(2*np.pi*f*3.75*u)),pan)
    def emit(t,energy,i):
        p=(energy/550)**.73
        pan=rng.uniform(-.29,.29)
        if energy<0:
            u=seq(4.5)
            put(t-.3,.043*noise(u,175,295)*(np.sin(u*np.pi/4.5)**1.2),pan)
            return
        u=seq(1.2+p*2.2)
        env=np.exp(-u*(9-6*p))*np.minimum(1,u*235)
        v=np.sin(2*np.pi*((71-34*p)*u+3.8*(1-np.exp(-32*u))))
        put(t,env*(.23+.45*p)*(v+.42*np.sin(2*np.pi*105*u)+.22*noise(u,35,220)))
        pip(t+.02,(523,659,784,880,1046)[i%5],.084+p*.06,pan,.6+p*.9)
        if energy<60:return
        u=seq(.48+.48*p)
        put(t-len(u)/F,.064*(.6+p)*noise(u,280,1420)*np.linspace(0,1,len(u))**2.6,-pan)
        u=seq(1+2.1*p)
        for k in (-1,1):
            g=noise(u,885,6800)
            put(t+.009,.054*(.48+p)*np.exp(-5*u)*g,k*.63)
            if energy>=140:
                put(t+.017,.038*(.5+p)*noise(u,75,890)*np.exp(-2.45*u)*np.minimum(1,u*71),k*.7)
        if energy>=115:
            for j in range(round(10+63*p)):
                dt=min(2.,rng.exponential(.18+.35*p))
                t0=t+.03+dt
                u=seq(rng.uniform(.014,.09));pan=rng.uniform(-.94,.94)
                put(t0,noise(u,950,8800)*np.exp(-u*123)*.072*np.exp(-dt*1.5),pan)
                if j%8==0:pip(t0,rng.uniform(1160,3720),.026*np.exp(-dt),pan,.34)
    for i,(at,e) in enumerate(cues):
        emit(at,e,i)
    if mode=='full':
        import ai_history_film as h
        for j,f in enumerate(h.flashes()):
            if f['t']>0:pip(f['t'],1200+(j%6)*118,.029,.33,.13)
        for b in h.BEATS:
            if not b.get('feature'):continue
            big=b['major']>500
            notes=[220,330,440,554,660,880,1108,1320] if big else [523,659,784,988,1046,1318]
            if b.get('viz')=='elliptic':notes=[392,523,659,784,1046,1318]
            for j,note in enumerate(notes):
                pip(b['at']+.77+j*(.31 if big else .385),note,.075,(-1)**j*.39,.96)
            emit(b['at']+h.BAR-0.35,206 if big else 135,3)
        for t in h.CLOSING_TS:pip(t,783,.103,-.22,.52)
        for j in range(4):pip(194.58+.965*j,1100,.043*(1-j*.12),0,.16)
        emit(h.OVERVIEW[0],61,2)
        pip(h.QUESTION_T,523,.14,0,3.5)
    else:
        import mathematics as ma
        for t in ma.turns:pip(t,1304,.053,.35,.23)
        pip(duration-6,659,.12,0,3.7)
    # Short diffused room reflections with stereo separation, preserving the quiet gaps.
    for k,g in [(3407,.18),(5413,.12),(8519,.07),(14887,.044),(22357,.032)]:
        out[k:]+=out[:-k,::-1]*g
    out[-2*F:]*=np.linspace(1,0,2*F)[:,None]
    write(target,F,(np.tanh(out*1.75)*30400).astype('int16'))
