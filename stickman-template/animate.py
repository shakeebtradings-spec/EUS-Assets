import json, math, subprocess, os, random
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=720,1280,30
OUTW,OUTH=1080,1920
d=json.load(open("video.json"))
_T=json.load(open('timings.json'))
import wave, array
with wave.open('voices_mix.wav') as _w:
    _sr=_w.getframerate(); _ch=_w.getnchannels(); _a=array.array('h',_w.readframes(_w.getnframes()))
_a=_a[::_ch]; _hop=_sr//60; _env=[]
for _k in range(0,len(_a),_hop):
    _seg=_a[_k:_k+_hop]; _env.append((sum(v*v for v in _seg[::4])/max(1,len(_seg[::4])))**0.5 if _seg else 0)
_mx=sorted(_env)[int(len(_env)*0.97)] or 1; _env=[min(1.0,v/_mx) for v in _env]
_sm=[];_p=0
for v in _env: _p=_p*0.45+v*0.55; _sm.append(_p)
def AMP(t):
    k=int(t*60); return _sm[k] if 0<=k<len(_sm) else 0.0
starts=[0.0]+_T['starts'][1:]; END=_T['end']
F="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
fh=ImageFont.truetype(F,34); fc=ImageFont.truetype(F,46)
SKIN=(242,228,202)
CH={"SAM":dict(hair=(120,80,45),shirt=(40,90,200),tie=(25,60,160),st="swoop"),
    "BOSS":dict(hair=(70,70,75),shirt=(120,80,45),tie=(205,175,120),st="short"),
    "DIRECTOR":dict(hair=(205,205,210),shirt=(25,40,90),tie=(190,40,50),st="bun")}

SS=3
class SD:
    """ImageDraw wrapper that scales coordinates by SS for supersampled anti-aliasing."""
    def __init__(s,im): s.d=ImageDraw.Draw(im)
    def _p(s,xy): return [v*SS for v in xy] if not isinstance(xy[0],tuple) else [(a*SS,b*SS) for a,b in xy]
    def rectangle(s,xy,fill=None,outline=None,width=1): s.d.rectangle(s._p(xy),fill=fill,outline=outline,width=width*SS)
    def rounded_rectangle(s,xy,r,fill=None,outline=None,width=1): s.d.rounded_rectangle(s._p(xy),r*SS,fill=fill,outline=outline,width=width*SS)
    def ellipse(s,xy,fill=None,outline=None,width=1): s.d.ellipse(s._p(xy),fill=fill,outline=outline,width=width*SS)
    def polygon(s,xy,fill=None,outline=None,width=1): s.d.polygon(s._p(xy),fill=fill,outline=outline,width=width*SS)
    def line(s,xy,fill=None,width=1,joint="curve"): s.d.line(s._p(xy),fill=fill,width=width*SS,joint=joint)
    def arc(s,xy,a,b,fill=None,width=1): s.d.arc(s._p(xy),a,b,fill=fill,width=width*SS)
    def pieslice(s,xy,a,b,fill=None,outline=None,width=1): s.d.pieslice(s._p(xy),a,b,fill=fill,outline=outline,width=width*SS)
    def chord(s,xy,a,b,fill=None,outline=None,width=1): s.d.chord(s._p(xy),a,b,fill=fill,outline=outline,width=width*SS)
OL=(25,25,25)
def office(g):
    g.rectangle([0,0,W,H],fill=(240,232,214))
    g.polygon([(0,0),(W,0),(W,150),(0,190)],fill=(228,220,204))
    g.polygon([(70,70),(230,50),(240,80),(80,100)],fill=(250,248,235),outline=OL,width=3)   # ceiling light
    g.polygon([(360,40),(560,25),(570,55),(370,70)],fill=(250,248,235),outline=OL,width=3)
    g.polygon([(330,230),(720,215),(720,700),(330,640)],fill=(250,236,190))                  # sun patch
    # window with skyline
    g.rectangle([0,220,250,610],fill=(185,215,238),outline=OL,width=6)
    for x,h in ((10,250),(55,190),(95,300),(150,210),(195,260)): g.rectangle([x,610-h,x+40,610],fill=(150,170,195),outline=(110,130,155),width=2)
    g.polygon([(108,310),(115,250),(122,310)],fill=(150,170,195)); g.line([125,220,125,610],fill=OL,width=6)
    # flag
    g.line([300,250,300,640],fill=(150,115,50),width=7); g.ellipse([292,238,308,254],fill=(210,170,60),outline=OL,width=2)
    for k in range(7): g.polygon([(304,262+k*30),(370,272+k*30),(372,287+k*30),(304,277+k*30)],fill=(205,45,55) if k%2==0 else (250,250,250))
    g.polygon([(304,262),(338,267),(338,350),(304,343)],fill=(45,70,140))
    # whiteboard
    g.rectangle([420,300,705,540],fill=(252,252,250),outline=(120,120,120),width=7); g.rectangle([440,505,480,520],fill=(90,90,90))
    # floor
    g.rectangle([0,760,W,H],fill=(178,192,206)); g.polygon([(0,760),(W,730),(W,760),(0,800)],fill=(165,180,196))
    # sofa
    g.rounded_rectangle([520,630,720,770],18,fill=(205,150,110),outline=OL,width=5); g.rounded_rectangle([530,600,720,670],18,fill=(215,162,122),outline=OL,width=5)
    # desk with phone and mug
    g.polygon([(-20,650),(380,630),(400,660),(-20,690)],fill=(205,140,85),outline=OL,width=5)
    g.rectangle([-20,680,390,820],fill=(178,112,62),outline=OL,width=5); g.rectangle([20,705,170,800],fill=(165,102,55),outline=OL,width=4)
    g.rounded_rectangle([230,615,300,650],8,fill=(55,55,60),outline=OL,width=3); g.rounded_rectangle([320,610,348,645],6,fill=(250,250,250),outline=OL,width=3)
def board(g):
    g.rectangle([0,0,W,H],fill=(218,225,236)); g.rectangle([0,0,W,160],fill=(204,212,226))
    for x in (0,180,360,540): g.rectangle([x+8,170,x+172,700],fill=(195,215,235),outline=(120,130,150),width=4)
    for x,h in ((20,260),(90,340),(200,220),(300,380),(420,250),(520,320),(620,280)): g.rectangle([x,700-h,x+60,700],fill=(165,180,200))
    g.rectangle([60,230,660,600],fill=(252,252,254),outline=OL,width=8)
    for i in range(6): g.rectangle([100+i*90,560-(i+1)*45,150+i*90,560],fill=(100,150,210),outline=OL,width=2)
    g.line([(110,520),(210,470),(300,440),(400,380),(490,330),(600,270)],fill=(60,170,90),width=9)
    g.rectangle([0,760,W,H],fill=(152,162,182)); g.polygon([(-10,830),(W+10,810),(W+10,900),(-10,920)],fill=(110,72,55),outline=OL,width=6)
def hand(g,x,y,ang):
    ca,sa=math.cos(ang),math.sin(ang); pts=[]
    for k in range(12):
        a=k/12*2*math.pi; rx,ry=13,10
        px,py=rx*math.cos(a)+4,ry*math.sin(a)
        pts.append((x+px*ca-py*sa,y+px*sa+py*ca))
    g.polygon(pts,fill=OL)
def arm(g,x0,y0,ang,L):
    mx=x0+L*0.5*math.cos(ang)+4*math.sin(ang); my=y0+L*0.5*math.sin(ang)
    x1=x0+L*math.cos(ang); y1=y0+L*math.sin(ang)
    g.line([(x0,y0),(mx,my),(x1,y1)],fill=OL,width=6); hand(g,x1,y1,ang)
HEAD=(218,218,218)
CH={"SAM":dict(shirt=(45,125,135),tie=(30,60,70),hair="spiky",rx=84,ry=86,tw=40,hy=480,belly=0,head=(222,222,222)),
    "BOSS":dict(shirt=(228,228,228),tie=(85,85,90),hair="thin",rx=104,ry=92,tw=52,hy=505,belly=16,head=(208,208,210),stache=True),
    "DIRECTOR":dict(shirt=(135,40,65),tie=(230,200,90),hair="bun",rx=82,ry=90,tw=40,hy=440,belly=0,head=(226,224,222),lashes=True)}
def person(g,cx,name,t,talk,mood,gest,face=1,scale=1.0,walk=None):
    c=CH[name]; bob=math.sin(t*2.2+cx)*2.5
    if walk is not None: bob=-abs(math.sin(walk))*9
    fx=cx; cx=cx+(math.sin(t*0.8+fx*0.01)*4 if walk is None else face*5)  # weight shift / forward lean
    rx,ry=c['rx'],c['ry']; r=ry; hy=c['hy']+bob; ny=hy+ry; ty=ny+16; tw=c['tw']; th=150; ly=ty+th; HEAD=c['head']; bl_=c['belly']
    # legs + shoes
    g.ellipse([fx-58,996,fx+58,1016],fill=(140,152,166))
    for s_ in(-1,1):
        hip=(cx+s_*16,ly-4)
        if walk is None:
            fxp=fx+s_*17; lift=0; kx=(hip[0]+fxp)/2; ky=(hip[1]+1000)/2
        else:
            ph=walk+(0 if s_<0 else math.pi); fxp=fx+s_*8+face*34*math.sin(ph); lift=max(0,math.cos(ph))*22
            kx=(hip[0]+fxp)/2+face*lift*0.9; ky=(hip[1]+1000-lift)/2
        g.line([hip,(kx,ky),(fxp,1000-lift)],fill=OL,width=6)
        toe=24 if face>0 else -24
        g.ellipse([min(fxp,fxp+toe)-4,994-lift,max(fxp,fxp+toe)+4,1010-lift],fill=OL)
    g.line([(cx,ny-6),(cx,ty+2)],fill=OL,width=6)                                            # neck
    g.polygon([(cx-tw,ty),(cx+tw,ty),(cx+tw+bl_,ty+th*0.65),(cx+tw+bl_*0.5,ly),(cx-tw-bl_*0.5,ly),(cx-tw-bl_,ty+th*0.65)],fill=c['shirt'],outline=OL,width=5)
    if name=='DIRECTOR': g.polygon([(cx-tw,ty),(cx-6,ty+60),(cx-tw+10,ty+70)],fill=(105,25,45),outline=OL,width=3); g.polygon([(cx+tw,ty),(cx+6,ty+60),(cx+tw-10,ty+70)],fill=(105,25,45),outline=OL,width=3)
    if name=="DIRECTOR": g.ellipse([cx-12,ty-2,cx+12,ty+18],fill=c["tie"],outline=OL,width=3); g.polygon([(cx-4,ty+14),(cx+4,ty+14),(cx+10,ty+46),(cx-10,ty+46)],fill=c["tie"],outline=OL,width=3)
    else: g.polygon([(cx-6,ty+2),(cx+6,ty+2),(cx+9,ty+112),(cx,ty+126),(cx-9,ty+112)],fill=c["tie"],outline=OL,width=3)
    sh=ty+10
    def limb(pts): g.line(pts,fill=OL,width=6); x,y=pts[-1]; g.ellipse([x-8,y-8,x+8,y+8],fill=OL)
    if gest=="idle" and name=="BOSS" and walk is None: gest="akimbo"
    if gest=="akimbo": limb([(cx-tw,sh),(cx-tw-34,sh+60),(cx-tw+2,sh+110)]); limb([(cx+tw,sh),(cx+tw+34,sh+60),(cx+tw-2,sh+110)])
    elif gest=="cross": limb([(cx-tw,sh),(cx-tw-6,sh+60),(cx+tw-10,sh+62)]); limb([(cx+tw,sh),(cx+tw+6,sh+66),(cx-tw+10,sh+70)])
    elif gest=="wave": limb([(cx-tw,sh),(cx-tw-10,sh+80),(cx-tw-8,sh+150)]); a_=-1.0+math.sin(t*7)*0.4; limb([(cx+tw,sh),(cx+tw+40,sh+20),(cx+tw+40+60*math.cos(a_),sh+20+60*math.sin(a_))])
    elif gest=="point": limb([(cx-tw,sh),(cx-tw-10,sh+80),(cx-tw-8,sh+150)]); limb([(cx+tw,sh),(cx+tw+60,sh-10+math.sin(t*9)*5),(cx+tw+125,sh-30+math.sin(t*9)*6)])
    elif gest=="shrug": o=math.sin(t*5)*6; limb([(cx-tw,sh),(cx-tw-45,sh+30+o),(cx-tw-75,sh-10+o)]); limb([(cx+tw,sh),(cx+tw+45,sh+30+o),(cx+tw+75,sh-10+o)])
    elif gest=="hold":
        g.rectangle([cx-40,ty+70,cx+40,ty+120],fill=(250,250,250) if name=="SAM" else (195,155,95),outline=OL,width=4)
        limb([(cx-tw,sh),(cx-tw-14,sh+60),(cx-36,ty+90)]); limb([(cx+tw,sh),(cx+tw+14,sh+60),(cx+36,ty+90)])
    else:
        if walk is not None:
            a1=math.sin(walk)*0.55; a2=-a1
            limb([(cx-tw,sh),(cx-tw-6+face*45*math.sin(a1),sh+75),(cx-tw-4+face*95*math.sin(a1),sh+148-abs(a1)*20)])
            limb([(cx+tw,sh),(cx+tw+6+face*45*math.sin(a2),sh+75),(cx+tw+4+face*95*math.sin(a2),sh+148-abs(a2)*20)])
        elif talk and AMP(t)>0.25:
            # beat gesture: forearm lifts with speech emphasis
            e_=AMP(t); limb([(cx-tw,sh),(cx-tw-12,sh+80),(cx-tw-10,sh+150)])
            limb([(cx+tw,sh),(cx+tw+22,sh+78),(cx+tw+70,sh+70-60*e_)])
        else:
            sw=math.sin(t*2)*4; limb([(cx-tw,sh),(cx-tw-12,sh+80+sw),(cx-tw-10,sh+150)]); limb([(cx+tw,sh),(cx+tw+12,sh+80-sw),(cx+tw+10,sh+150)])
    # head (moves independently: talking sway/emphasis, listening nods)
    amp=AMP(t) if talk else 0.0
    if talk: hx=cx+math.sin(t*1.6)*6+math.sin(t*4.1)*amp*5; hy=hy-amp*8
    else: hx=cx+math.sin(t*0.7+cx)*3; hy=hy+max(0,math.sin(t*2.6+cx))**3*6
    g.ellipse([hx-rx,hy-ry,hx+rx,hy+ry],fill=HEAD,outline=OL,width=5)
    if c["hair"]=="spiky":
        for k in range(-3,4): g.line([(hx+k*14,hy-r+3),(hx+k*18+6,hy-r-30-abs(k)*-2)],fill=OL,width=5)
    elif c["hair"]=="thin":
        g.arc([hx-60,hy-ry-6,hx+50,hy-ry+40],195,330,fill=OL,width=5); g.arc([hx-40,hy-ry-2,hx+60,hy-ry+44],200,335,fill=OL,width=4)
        g.line([(hx-rx+4,hy-30),(hx-rx+14,hy-6)],fill=OL,width=6); g.line([(hx+rx-4,hy-30),(hx+rx-14,hy-6)],fill=OL,width=6)
    else:
        g.ellipse([hx-26,hy-ry-44,hx+26,hy-ry+6],fill=OL); g.chord([hx-rx+2,hy-ry+2,hx+rx-2,hy+ry-2],200,340,fill=OL)
        g.line([(hx-rx+6,hy-20),(hx-rx-4,hy+40)],fill=OL,width=8); g.line([(hx+rx-6,hy-20),(hx+rx+4,hy+40)],fill=OL,width=8)
    # eyes: white ovals with small black pupils
    blink=((t*0.8+hx*0.003)%3)<0.1; look=7*face
    for dx in (-rx*0.36,rx*0.36):
        ex,ey=hx+dx,hy-6
        if blink: g.line([(ex-20,ey),(ex+20,ey)],fill=OL,width=5); continue
        g.ellipse([ex-22,ey-26,ex+22,ey+26],fill=(255,255,255),outline=OL,width=4)
        g.ellipse([ex-7+look,ey-5,ex+7+look,ey+9],fill=OL)
        if c.get('lashes'):
            for q in (-14,0,14): g.line([(ex+q,ey-25),(ex+q*1.4,ey-36)],fill=OL,width=3)
        if mood in("smug","cold","proud","skeptic","sad"): g.chord([ex-20,ey-24,ex+20,ey+24],180,360,fill=HEAD); g.line([(ex-21,ey),(ex+21,ey)],fill=OL,width=4)
    # brows
    if mood in("angry","annoyed","firm","cold","smug"): bl,br=[(hx-56,hy-46),(hx-10,hy-30)],[(hx+10,hy-30),(hx+56,hy-46)]
    elif mood in("worried","sad","pleading","shock","sweat","hope"): bl,br=[(hx-56,hy-36),(hx-10,hy-50)],[(hx+10,hy-50),(hx+56,hy-36)]
    elif mood in("skeptic","brow"): bl,br=[(hx-56,hy-38),(hx-10,hy-36)],[(hx+10,hy-48),(hx+56,hy-56)]
    else: bl,br=[(hx-54,hy-42),(hx-12,hy-40)],[(hx+12,hy-40),(hx+54,hy-42)]
    g.line(bl,fill=OL,width=7); g.line(br,fill=OL,width=7)
    # mouth
    my=hy+46
    if c.get('stache'): g.polygon([(hx-30,my-14),(hx,my-20),(hx+30,my-14),(hx+24,my-6),(hx,my-12),(hx-24,my-6)],fill=OL)
    if mood=="shock": g.ellipse([hx-14,my-6,hx+14,my+26],fill=(40,30,30),outline=OL,width=4)
    elif talk and amp>0.08:
        o=min(1.0,amp*1.3)
        g.polygon([(hx-22,my-4),(hx+22,my-6),(hx+16,my+8+14*o),(hx-16,my+8+14*o)],fill=(40,30,30),outline=OL,width=3)
        g.line([(hx-16,my),(hx+16,my-1)],fill=(255,255,255),width=4)
    elif mood in("smug","proud","hope"): g.arc([hx-22,my-20,hx+22,my+8],25,155,fill=OL,width=4)
    else: g.arc([hx-18,my+2,hx+18,my+18],205,335,fill=OL,width=4)
    if mood=="sweat": g.polygon([(hx+r-6,hy-46),(hx+r+8,hy-14),(hx+r-20,hy-14)],fill=(130,195,240),outline=OL,width=3)
def wrap(g,t,font,maxw):
    out=[];cur=""
    for w in t.split():
        if g.textlength((cur+" "+w).strip(),font=font)<=maxw: cur=(cur+" "+w).strip()
        else: out.append(cur);cur=w
    return out+[cur]
# per-line staging: (location, shot, speaker mood, speaker gesture, listener mood, listener gesture)
ST=[("o","wide","hope","hold","skeptic","idle"),("o","S","smug","wave","idle","idle"),("o","wide","pleading","hold","annoyed","idle"),("o","S","smug","wave","idle","idle"),
    ("o","L","sad","cross","smug","idle"),("o","S","angry","point","idle","idle"),("o","L","sad","hold","smug","wave"),
    ("b","S","proud","wave","skeptic","cross"),("b","L","skeptic","cross","sweat","idle"),("b","S","sweat","shrug","skeptic","cross"),("b","wide","cold","point","sweat","idle"),
    ("b","L","firm","idle","shock","hold"),("b","wide","firm","point","shock","hold"),("b","L","shock","hold","firm","point"),("b","wide","cold","point","shock","hold")]
SPK=["SAM","BOSS","SAM","BOSS","SAM","BOSS","SAM","BOSS","DIRECTOR","BOSS","DIRECTOR","SAM","DIRECTOR","BOSS","DIRECTOR"]
OTH={"o":"BOSS","b":"DIRECTOR"}
def pick_other(i,sp):
    loc=ST[i][0]
    if sp=="SAM": return "BOSS" if loc=="o" else "DIRECTOR"
    if sp=="BOSS": return "SAM" if loc=="o" else "DIRECTOR"
    return "BOSS" if i in (8,10,14) else "SAM"

K=OUTW/W
fh=ImageFont.truetype(F,int(34*K)); fc=ImageFont.truetype(F,int(46*K))
def shot_of(t):
    i=max(k for k in range(15) if starts[k]<=t+1e-6); dur=(starts+[END])[i+1]-starts[i]; tl=t-starts[i]
    sub=(tl>dur*0.55) and dur>2.8
    return i,sub
def shot_start(i,sub):
    dur=(starts+[END])[i+1]-starts[i]; return starts[i]+(dur*0.55 if sub else 0.0)
import backgrounds as _bgm
_BG={}
def BGC(loc):
    if loc not in _BG: _BG[loc]=(_bgm.build_office if loc=="o" else _bgm.build_board)(SS)
    return _BG[loc]
def walk_pos(t0,t1,x0,x1,t,speed=7.5):
    """position and walk phase for walking from x0 to x1 between times t0..t1 (eased)."""
    if t<=t0: return x0,None
    if t>=t1: return x1,None
    u=(t-t0)/(t1-t0); e=u*u*(3-2*u); x=x0+(x1-x0)*e
    return x,(t-t0)*speed
def draw_scene(t,i,sub):
    dur=(starts+[END])[i+1]-starts[i]; tl=t-starts[i]
    loc,shot,mood,gest,omood,ogest=ST[i]; sp=SPK[i]; oth=pick_other(i,sp)
    if sub and shot=="wide": shot="L"
    elif sub and shot=="S": shot="wide"
    s0=shot_start(i,sub)-starts[i]; sdur=(dur-s0) if sub else (dur*0.55 if dur>2.8 else dur)
    im=BGC(loc).copy(); g=SD(im)
    T0=starts[i]
    if shot=="wide":
        ax,aw=190,None; bx,bw=530,None; ag,bg_=gest,ogest
        if i==0: ax,aw=walk_pos(T0,T0+1.9,-120,190,t)                      # Sam walks into the office
        if i==14: bx,bw=walk_pos(T0+0.9,T0+3.2,530,900,t)                   # boss walks out with his box
        if i==10: ax,aw=walk_pos(T0,T0+1.2,120,190,t)                       # director steps toward the boss
        person(g,ax,sp,t,aw is None,mood,ag if aw is None else ("hold" if ag=="hold" else "idle"),face=1,walk=aw)
        person(g,bx,oth,t,False,omood,("hold" if bg_=="hold" else "idle") if bw is not None else bg_,face=(1 if bw is not None else -1),walk=bw)
    elif shot=="S":
        x,w=360,None
        if i==7: x,w=walk_pos(T0,T0+1.6,140,360,t)                          # boss strides up to the screen
        if i==12: x,w=walk_pos(T0,T0+1.0,300,360,t)
        person(g,x,sp,t,w is None,mood,gest if w is None else "idle",walk=w)
    else: person(g,360,oth,t,False,omood,ogest)
    e=min(1.0,max(0.0,(tl-s0)/max(0.1,sdur))); e=e*e*(3-2*e); z=1.0+0.07*e
    CW,CH=W*SS,H*SS; cw,ch=CW/z,CH/z; x0=(CW-cw)/2; y0=(CH-ch)/2+90*(1-1/z)
    return im.crop((round(x0),round(y0),round(x0+cw),round(y0+ch))).resize((OUTW,OUTH),Image.LANCZOS)
def ease(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
XF=0.12; SLIDE=0.7
def render(t):
    i,sub=shot_of(t); st=shot_start(i,sub); im=draw_scene(t,i,sub)
    # previous shot, for the transition into this one
    pi,psub=(i,False) if sub else ((i-1,(starts+[END])[i]-starts[i-1]>2.8) if i>0 else (None,None))
    if pi is not None and t>0.05:
        loc_change=ST[pi][0]!=ST[i][0]
        F=SLIDE if loc_change else XF
        if t-st<F:
            prev=draw_scene(t,pi,psub); a=ease((t-st)/F)
            if loc_change:
                off=int(OUTW*a); canvas=Image.new("RGB",(OUTW,OUTH))
                canvas.paste(prev,(-off,0)); canvas.paste(im,(OUTW-off,0)); im=canvas
            else: im=Image.blend(prev,im,a)
    g=ImageDraw.Draw(im); tl=t-starts[i]; dur=(starts+[END])[i+1]-starts[i]
    lines=wrap(g,d["hook"],fh,560*K); lh=44*K; bh=len(lines)*lh+30*K
    g.rounded_rectangle([60*K,70*K,660*K,70*K+bh],int(12*K),fill="white")
    for k_,l in enumerate(lines): g.text((360*K,88*K+k_*lh),l,font=fh,fill="black",anchor="mt")
    words=d["lines"][i]["text"].upper().split(); cur=min(int(tl/dur*len(words)),len(words)-1)
    s0=max(0,cur-1); grp=words[s0:s0+3]; txt=" ".join(grp); x=360*K-g.textlength(txt,font=fc)/2; y=1004*K
    for j,wd in enumerate(grp):
        wl=g.textlength(wd,font=fc)
        if s0+j==cur: g.rounded_rectangle([x-7,y-6,x+wl+7,y+60*K],8,fill=(224,64,90))
        g.text((x,y),wd,font=fc,fill="white",stroke_width=int(4*K),stroke_fill="black"); x+=wl+g.textlength(" ",font=fc)
    return im
def job(k): render(k/FPS).save(f"fr/f{k:05d}.png",compress_level=1); return k
if __name__=="__main__":
    from multiprocessing import Pool
    os.makedirs("fr",exist_ok=True); n=int(END*FPS); n=int(os.environ.get("N",n))
    with Pool(os.cpu_count()) as p: list(p.imap_unordered(job,range(n),chunksize=8))
    subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i","fr/f%05d.png","-i","final_mix.wav","-c:v","libx264","-preset","slow","-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart","output.mp4"],check=True)
    print("done",n)
