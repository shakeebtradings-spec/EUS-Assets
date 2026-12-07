import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont
W,H=720,1280; FPS=10
d=json.load(open("video.json"))
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
fh=ImageFont.truetype(F,34); fc=ImageFont.truetype(F,40)
SKIN=(240,226,200); 
CH={"SAM":dict(hair=(120,80,45),shirt=(40,90,200),tie=(30,70,170),hairstyle="swoop"),
    "BOSS":dict(hair=(70,70,75),shirt=(120,80,45),tie=(200,170,120),hairstyle="short"),
    "DIRECTOR":dict(hair=(200,200,205),shirt=(25,40,90),tie=(190,40,50),hairstyle="bun")}
LOC={"office":((236,226,208),(176,190,205),(176,110,60)),"boardroom":((205,215,230),(150,170,200),(90,60,45))}
def bg(loc):
    wall,floor,desk=LOC[loc]; im=Image.new("RGB",(W,H),wall); g=ImageDraw.Draw(im)
    g.rectangle([0,780,W,H],fill=floor)
    g.rectangle([30,260,230,560],fill=(170,205,235),outline=(60,60,60),width=6)   # window
    g.rectangle([400,300,690,520],fill=(250,250,250),outline=(80,80,80),width=6)   # board/screen
    g.rectangle([0,620,420,780],fill=desk,outline=(60,40,20),width=5)              # desk
    return im
def person(g,cx,name,talk,expr_up,cross=False,pt=1.0):
    c=CH[name]; top=520; r=95
    g.line([cx-22,top+r+190,cx-26,1010],fill="black",width=9); g.line([cx+22,top+r+190,cx+26,1010],fill="black",width=9)
    g.rectangle([cx-52,top+r-5,cx+52,top+r+195],fill=c["shirt"],outline="black",width=5)
    g.polygon([(cx-12,top+r),(cx+12,top+r),(cx+8,top+r+110),(cx-8,top+r+110)],fill=c["tie"],outline="black")
    if cross: g.line([cx-50,top+r+90,cx+50,top+r+110],fill="black",width=9)
    else:
        g.line([cx-52,top+r+20,cx-72,top+r+150],fill="black",width=8); g.line([cx+52,top+r+20,cx+72,top+r+150],fill="black",width=8)
    g.ellipse([cx-r,top-r+40,cx+r,top+r+40],fill=SKIN,outline="black",width=6)
    h=c["hairstyle"]
    if h=="swoop": g.pieslice([cx-r,top-r+40,cx+r,top+r+40],180,360,fill=c["hair"],outline="black",width=4)
    elif h=="short": g.pieslice([cx-r,top-r+40,cx+r,top+r],200,340,fill=c["hair"],outline="black",width=4)
    else:
        g.pieslice([cx-r-8,top-r+30,cx+r+8,top+r+40],180,360,fill=c["hair"],outline="black",width=4); g.ellipse([cx-28,top-r-5,cx+28,top-r+45],fill=c["hair"],outline="black",width=4)
    for dx in(-38,38):
        g.ellipse([cx+dx-24,top+10,cx+dx+24,top+58],fill="white",outline="black",width=4); g.ellipse([cx+dx-6,top+22,cx+dx+10,top+40],fill=(110,70,30))
    if expr_up: g.line([cx-62,top-8,cx-14,top+2],fill="black",width=6)
    if talk: g.ellipse([cx-22,top+95,cx+22,top+125],fill=(120,30,30),outline="black",width=4)
    else: g.arc([cx-26,top+105,cx+26,top+135],200,340,fill="black",width=5)
def wrap(t,font,maxw,g):
    out=[];cur=""
    for w in t.split():
        if g.textlength((cur+" "+w).strip(),font=font)<=maxw: cur=(cur+" "+w).strip()
        else: out.append(cur);cur=w
    return out+[cur]
def frame(i,line,t_in,dur):
    im=bg(line["location"]); g=ImageDraw.Draw(im)
    sp=line["speaker"]; others=[n for n in ("SAM","BOSS","DIRECTOR") if n!=sp]
    listener="SAM" if sp!="SAM" else ("BOSS" if line["location"]=="office" else "DIRECTOR")
    talk=int(t_in*5)%2==0
    if line["shot"]=="wide": person(g,200,sp,talk,False); person(g,520,listener,False,True,cross=True)
    elif line["shot"]=="reaction": person(g,360,sp,False,True,cross="cross" in line["expression"])
    else: person(g,360,sp,talk,"eyebrow" in line["expression"] or "smug" in line["expression"])
    # hook title
    lines=wrap(d["hook"],fh,560,g); bh=len(lines)*44+30; g.rounded_rectangle([60,70,660,70+bh],12,fill="white")
    for k,l in enumerate(lines): g.text((360,70+18+k*44),l,font=fh,fill="black",anchor="mt")
    # word captions with highlighted current word
    words=line["text"].upper().split(); per=dur/len(words); cur=min(int(t_in/per),len(words)-1)
    s=max(0,cur-1); grp=words[s:s+3]; txt=" ".join(grp); x=360-g.textlength(txt,font=fc)/2
    for j,wd in enumerate(grp):
        wl=g.textlength(wd,font=fc)
        if s+j==cur: g.rectangle([x-4,905,x+wl+4,955],fill=(224,64,90))
        g.text((x,910),wd,font=fc,fill="white",stroke_width=3,stroke_fill="black"); x+=wl+g.textlength(" ",font=fc)
    return im
os.makedirs("frames",exist_ok=True); n=0; total=0
for i,line in enumerate(d["lines"]):
    dur=max(2.2,len(line["text"].split())*0.42)
    for f in range(int(dur*FPS)):
        frame(i,line,f/FPS,dur).save(f"frames/f{n:05d}.png"); n+=1
    total+=dur
subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i","frames/f%05d.png","-vf","fps=30","-c:v","libx264","-pix_fmt","yuv420p","sample_animatic.mp4"],check=True)
print("frames",n,"seconds",round(total,1))
