"""Deterministic sample player, synthesized voices, stereo hall and mastering."""
from pathlib import Path
from functools import lru_cache
import argparse,sys,subprocess as sp,os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.signal import butter,sosfilt,oaconvolve
from scipy.ndimage import gaussian_filter1d
from scipy.io import wavfile
from score import score
from math import pi,sqrt

F=32000
ROOT=Path(__file__).resolve().parent
bank={}
for f in sorted((ROOT/'samples').glob('*.flac')):
    part,note=f.stem.split('-')
    bank.setdefault(part,{})[int(note)]=f

def filt(x,fr,kind='lowpass',order=2):
    sos=butter(order,fr,btype=kind,fs=F,output='sos').astype('f')
    return sosfilt(sos,x,axis=0)
def timebase(d):
    return np.arange(round(d*F),dtype=float)/F
def contour(t):
    q=np.clip(t,0,1)
    return q*q*(3-2*q)
@lru_cache(None)
def source(f):
    data=sp.check_output(['ffmpeg','-v','error','-threads','1','-i',str(f),'-f','f32le','-'])
    return np.frombuffer(data,dtype='<f4')

@lru_cache(420)
def tone(k,p):
    if k in bank:
        n=min(bank[k],key=lambda q:abs(q-p))
        x=source(bank[k][n])
        ratio=2**((p-n+(.055 if k=='harp' else 0))/12)
        if ratio!=1.:
            x=np.interp(np.arange(0,len(x)-1,ratio),np.arange(len(x)),x)
        if k=='keys':
            x=filt(x.astype('f'),5400)
        if k in ['bow','low']:
            x=filt(x.astype('f'),4700)
    else:
        t=timebase({'air':3.4,'dust':.45,'bass':5.,'pulse':.89,'glass':5.}[k])
        ph=2*pi*440*2**((p-69)/12)*t
        if k=='glass':
            x=(np.sin(ph)+.21*np.sin(2.003*ph)*np.exp(-t*2.1)+.074*np.sin(ph*4.13)*np.exp(-t*6))*np.exp(-1.55*t)
        elif k=='bass':
            x=(np.sin(ph)+.39*np.sin(2*ph+.1*sinwave(t,.15))+.13*np.sin(3*ph))*np.exp(-t*.32)
        elif k=='pulse':
            x=(np.sin(ph+1.1*(1-np.exp(-43*t)))+.42*np.sin(2*ph)+.2*np.sin(4*ph))*np.exp(-13*t)
        else:
            noise=np.random.default_rng(8426).normal(size=len(t)).astype('f')
            x=filt(noise,[400,4750] if k=='air' else [5500,11600],'bandpass')
            if k=='dust':x*=np.exp(-33*t)
    # Calibrate from the loudest 60 ms, preserving each sample's natural decay.
    x=x.astype('f')
    window=1920
    rms=np.sqrt((x[:len(x)//window*window].reshape(-1,window)**2).mean(axis=1)).max()
    return x/max(rms,abs(x).max()*.097)
def sinwave(t,f):
    return np.sin(2*pi*f*t)

levels=dict(keys=.98,harp=.84,bow=.58,low=.66,pluck=.82,spic=.79,glass=.63,air=.272,bass=.91,pulse=1.,drum=1.48,dust=.325)
attack=dict(low=.36,bow=.47,glass=.018,pulse=.008,bass=.106,air=1.42)
release=dict(low=.65,bow=.72,glass=.58,bass=.43,keys=.29,harp=.31,air=.6)
def voice(bus,e):
    start=round(e.at*F)
    k=e.instrument
    data=tone(k,e.note)
    count=min(len(data),round(F*e.duration),len(bus)-start)
    if count<=0:return
    x=data[:count].copy()
    head=int(F*attack.get(k,.0016))
    tail=int(F*release.get(k,.091))
    if k=='air':head=int(count*.78);tail=count-head
    head=min(head,count);tail=min(tail,count)
    x[:head]*=contour(np.linspace(0,1,head,dtype='f'))
    x[-tail:]*=contour(np.linspace(1,0,tail,dtype='f'))
    if start<0:x=x[-start:];start=0
    for j,z in enumerate((-1,1)):
        bus[start:start+len(x),j]+=x*(e.gain*levels[k]*sqrt((1+z*e.pan)/2))
def room(mix):
    # The high frequencies decay faster. Different early reflections on the
    # two channels recreate the depth of an ensemble in a small concert hall.
    direct=mix.mean(axis=1)
    direct=filt(direct,165,'highpass')
    for i in range(2):
        rng=np.random.default_rng(11+i)
        t=timebase(2.74)
        d=rng.normal(size=len(t)).astype('f')
        ir=((filt(d,3330)*np.exp(-t*3.1)+.22*d*np.exp(-t*5.8))*contour((t-.028)/.042)).astype('f')
        ir*=.53/np.linalg.norm(ir)
        for a,b in ((.021,.14),(.037,.13),(.059,.11),(.084,.069),(.156,.047)):
            ir[round(F*(a+rng.uniform(-.004,.004)))]+=b
        mix[:,i]+=oaconvolve(direct,ir)[:len(mix)]

def master(mode,target):
    ev,duration=score(mode)
    mix=np.zeros((round(F*duration),2),'f')
    print(mode,len(ev),'notes',flush=True)
    for e in ev:voice(mix,e)
    print('room',flush=True)
    room(mix)
    mix=filt(mix,32,'highpass')
    # Smooth the differences in orchestral density, leaving space for effects.
    step=F//20
    count=len(mix)//step
    power=(mix[:count*step].reshape(count,-1)**2).mean(axis=1)
    gain=.151/(gaussian_filter1d(power,8)+.036)**.31
    for i in range(0,len(mix),F*10):
        block=mix[i:i+10*F]
        block*=np.interp((i+np.arange(len(block)))/step-.5,np.arange(count),gain)[:,None]
    mix[:int(.23*F)]*=contour(timebase(.23)/.23)[:,None]
    mix[-3*F:]*=contour(1-timebase(3)/3)[:,None]
    mix=np.tanh(mix*1.27)*.858
    wavfile.write(target,F,(mix*32767).astype('<i2'))
    print(target,float(np.abs(mix).max()),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=('math','full','both','cinema'))
    p.add_argument('--out',type=Path,default=ROOT.parent/'build'/'music')
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    for mode in (['full','math'] if args.mode=='both' else [args.mode]):
        master(mode,args.out/(mode+'-score.wav'))
