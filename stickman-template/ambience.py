"""Synthesize room ambience: office (room tone, HVAC hum, distant typing), boardroom (quiet air, distant city), whoosh on the scene change. Mix under the voices."""
import json, numpy as np, soundfile as sf, subprocess
SR=48000; T=json.load(open("timings.json")); END=T["end"]; CUT=T["starts"][7]
n=int(END*SR); rng=np.random.default_rng(7); t=np.arange(n)/SR
def lowpass(x,fc):   # one-pole, applied twice
    a=np.exp(-2*np.pi*fc/SR); y=np.empty_like(x); p=0.0
    for _ in range(2):
        for i in range(len(x)): p=a*p+(1-a)*x[i]; y[i]=p
        x=y.copy()
    return y
def brown(n): w=rng.standard_normal(n); b=np.cumsum(w); b-=np.convolve(b,np.ones(4801)/4801,'same'); return b/np.max(np.abs(b))
# room tone (shared base)
room=lowpass(rng.standard_normal(n),350); room/=np.max(np.abs(room))
hum=0.5*np.sin(2*np.pi*60*t)+0.25*np.sin(2*np.pi*120*t)+0.1*np.sin(2*np.pi*180*t)
air=lowpass(rng.standard_normal(n),1500); air/=np.max(np.abs(air))
city=lowpass(brown(n),220); city/=np.max(np.abs(city)); city*=0.7+0.3*np.sin(2*np.pi*0.07*t)
# distant keyboard typing in bursts (office only)
typing=np.zeros(n); k=int(0.8*SR)
while k<int(CUT*SR):
    burst_end=k+int(rng.uniform(1.5,3.5)*SR)
    while k<burst_end and k<n-2000:
        L=int(SR*0.012); env=np.exp(-np.arange(L)/(SR*0.0025))
        click=rng.standard_normal(L)*env*rng.uniform(0.5,1.0)
        typing[k:k+L]+=click; k+=int(rng.uniform(0.07,0.2)*SR)
    k+=int(rng.uniform(2.0,4.5)*SR)
typing=lowpass(typing,2500)
# scene masks with 1.2 s crossfade at the location change
m_off=np.clip((CUT+0.6-t)/1.2,0,1); m_brd=1-m_off
office=0.55*room+0.06*hum+0.35*typing/ (np.max(np.abs(typing))+1e-9)
board=0.35*room+0.25*air+0.45*city
amb=office*m_off+board*m_brd
# whoosh on the slide transition
L=int(0.7*SR); i0=int((CUT-0.05)*SR); env=np.sin(np.linspace(0,np.pi,L))**2
sweep=np.zeros(L); x=rng.standard_normal(L); a=0.0
for i in range(L):
    fc=300+3500*(i/L); al=np.exp(-2*np.pi*fc/SR); a=al*a+(1-al)*x[i]; sweep[i]=a
sweep/=np.max(np.abs(sweep)); w=np.zeros(n); w[i0:i0+L]=sweep*env*0.6
amb=amb/np.max(np.abs(amb))*0.9
# stereo widening: slight decorrelation
left=amb+0.4*w; right=np.roll(amb,int(0.011*SR))+0.4*w
sf.write("ambience.wav",np.stack([left,right],1).astype(np.float32),SR)
# mix: ambience ~-30 LUFS, gently ducked under speech
subprocess.run(["ffmpeg","-y","-v","error","-i","voices_mix.wav","-i","ambience.wav","-filter_complex",
 "[1]loudnorm=I=-34:TP=-9,volume=1.0[a];[0]aformat=channel_layouts=stereo,asplit=2[v][sc];[a][sc]sidechaincompress=threshold=0.05:ratio=3:attack=40:release=400[ad];[v][ad]amix=inputs=2:normalize=0,alimiter=limit=0.89[o]",
 "-map","[o]","-ar","48000","-ac","2","final_mix.wav"],check=True)
print("ok",END,CUT)
