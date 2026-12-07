import json, subprocess, os, soundfile as sf
from kokoro_onnx import Kokoro
K="/tmp/claude-0/s/278833130101/scratchpad/kokoro/"
k=Kokoro(K+"kokoro-v1.0.onnx",K+"voices-v1.0.bin")
VOICE={"SAM":("am_michael",1.1,"en-us"),"BOSS":("bm_george",1.05,"en-gb"),"DIRECTOR":("af_heart",1.1,"en-us")}
SPK=["SAM","BOSS","SAM","BOSS","SAM","BOSS","SAM","BOSS","DIRECTOR","BOSS","DIRECTOR","SAM","DIRECTOR","BOSS","DIRECTOR"]
d=json.load(open("video.json")); os.makedirs("vo",exist_ok=True)
GAP=0.25; t=0.35; starts=[]; parts=[]
for i,(line,sp) in enumerate(zip(d["lines"],SPK)):
    v,spd,lang=VOICE[sp]; a,sr=k.create(line["text"],voice=v,speed=spd,lang=lang)
    out=f"vo/l{i:02d}.wav"; sf.write(out,a,sr); dur=len(a)/sr
    starts.append(round(t,3)); parts.append((out,t)); t+=dur+GAP
end=round(t+0.5,3)
json.dump({"starts":starts,"end":end,"speakers":SPK},open("timings.json","w"))
inp=[];flt=[]
for n,(f,st) in enumerate(parts): inp+=["-i",f]; flt.append(f"[{n}]adelay={int(st*1000)}:all=1[a{n}]")
flt.append("".join(f"[a{n}]" for n in range(len(parts)))+f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{end},aresample=48000:resampler=soxr,highpass=f=60,acompressor=threshold=-22dB:ratio=2:attack=10:release=120,loudnorm=I=-14:TP=-1.5:LRA=9[o]")
subprocess.run(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",";".join(flt),"-map","[o]","-ar","48000","voices_mix.wav"],check=True)
print(starts,end)
