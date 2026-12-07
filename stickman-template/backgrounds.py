"""Detailed, cached backgrounds in the reference's flat-cartoon office style."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
W,H=720,1280
OL=(30,30,32)
class D:
    def __init__(s,im,S): s.im=im; s.d=ImageDraw.Draw(im,"RGBA"); s.S=S
    def P(s,xy): S=s.S; return [(a*S,b*S) for a,b in xy] if isinstance(xy[0],tuple) else [v*S for v in xy]
    def rect(s,xy,fill=None,ol=None,w=0): s.d.rectangle(s.P(xy),fill=fill,outline=ol,width=int(w*s.S))
    def rrect(s,xy,r,fill=None,ol=None,w=0): s.d.rounded_rectangle(s.P(xy),int(r*s.S),fill=fill,outline=ol,width=int(w*s.S))
    def poly(s,xy,fill=None,ol=None,w=0):
        s.d.polygon(s.P(xy),fill=fill)
        if ol: s.d.line(s.P(xy+[xy[0]]),fill=ol,width=int(w*s.S),joint="curve")
    def ell(s,xy,fill=None,ol=None,w=0): s.d.ellipse(s.P(xy),fill=fill,outline=ol,width=int(w*s.S))
    def line(s,xy,fill=OL,w=3): s.d.line(s.P(xy),fill=fill,width=int(w*s.S),joint="curve")
    def vgrad(s,x0,y0,x1,y1,c0,c1):
        S=s.S
        for y in range(int(y0*S),int(y1*S)):
            u=(y-y0*S)/max(1,(y1-y0)*S); c=tuple(int(c0[k]+(c1[k]-c0[k])*u) for k in range(3))
            s.d.line([(x0*S,y),(x1*S,y)],fill=c)
def soft(base,S,draw_fn,blur):
    """draw on an RGBA layer, blur it, composite onto base (soft light / shadow)."""
    layer=Image.new("RGBA",base.size,(0,0,0,0)); draw_fn(D(layer,S))
    layer=layer.filter(ImageFilter.GaussianBlur(blur*S)); base.alpha_composite(layer)
def skyline(g,x0,y0,x1,y1,seed=3,esb=True):
    g.vgrad(x0,y0,x1,y1,(196,222,240),(226,238,246))
    for cx,cy,cw in ((x0+40,y0+60,70),(x0+150,y0+40,90),(x1-60,y0+80,60)):   # clouds
        g.ell([cx,cy,cx+cw,cy+22],fill=(250,252,254)); g.ell([cx+cw*0.25,cy-10,cx+cw*0.75,cy+18],fill=(250,252,254))
    rnd=random.Random(seed); x=x0-10
    while x<x1:
        bw=rnd.randint(28,55); bh=rnd.randint(int((y1-y0)*0.25),int((y1-y0)*0.55))
        g.rect([x,y1-bh,x+bw,y1],fill=(170,188,206),ol=(140,158,178),w=2)
        for wy in range(int(y1-bh+10),int(y1)-6,16):
            for wx in range(int(x)+6,int(x+bw)-8,12): g.rect([wx,wy,wx+5,wy+7],fill=(150,170,192))
        x+=bw+rnd.randint(2,10)
    if esb:   # Empire-State-style stepped tower with spire
        ex=x0+(x1-x0)*0.42; base=y1; c=(158,176,198); e=(130,150,174)
        for k,(hw,hh) in enumerate(((34,0.42),(26,0.55),(19,0.66),(12,0.74),(6,0.80))):
            g.rect([ex-hw,base-(y1-y0)*hh,ex+hw,base],fill=c,ol=e,w=2)
        g.line([(ex,base-(y1-y0)*0.80),(ex,base-(y1-y0)*0.93)],fill=e,w=4)
def ceiling(g,c0,c1,lights):
    g.vgrad(0,0,W,190,c0,c1)
    for (xs,y) in lights:   # recessed light panels in perspective
        g.poly([(xs,y),(xs+170,y-14),(xs+190,y+12),(xs+20,y+26)],fill=(252,250,240),ol=(150,145,135),w=3)
def build_office(S):
    im=Image.new("RGBA",(W*S,H*S)); g=D(im,S)
    ceiling(g,(228,222,208),(236,230,216),[(40,95),(360,70)])
    g.poly([(0,190),(W,170),(W,170),(0,190)],fill=(200,192,178))
    g.vgrad(0,180,W,760,(240,233,216),(232,224,206))                       # back wall
    g.line([(0,190),(W,168)],fill=(205,197,182),w=4)
    soft(im,S,lambda d:d.poly([(250,230),(720,200),(720,700),(250,620)],fill=(255,240,190,120)),18)   # sunlight beam
    # window
    g.rect([0,215,250,625],fill=(90,95,105)); skyline(g,8,225,242,615)
    g.line([(125,215),(125,625)],fill=(90,95,105),w=8); g.rect([0,215,250,625],ol=(70,74,82),w=8)
    g.rect([-4,618,258,634],fill=(214,206,190),ol=OL,w=3)
    # flag with gold eagle finial and drape
    g.line([(305,262),(305,660)],fill=(160,120,55),w=7); g.ell([297,648,313,664],fill=(120,90,40))
    g.poly([(298,262),(305,244),(312,262)],fill=(220,180,70),ol=(140,105,40),w=2); g.ell([296,256,314,270],fill=(220,180,70),ol=(140,105,40),w=2)
    for k in range(7):
        y=282+k*34; c=(206,44,56) if k%2==0 else (250,250,248)
        g.poly([(308,y),(372+k*3,y+14),(368+k*3,y+31),(308,y+20)],fill=c)
    g.poly([(308,282),(342,288),(338,368),(308,362)],fill=(42,66,138))
    for sx,sy in ((318,300),(330,302),(318,320),(330,322),(318,340),(330,342)): g.ell([sx-2,sy-2,sx+2,sy+2],fill=(250,250,250))
    g.line([(372,282),(392,520)],fill=(185,40,50),w=3)
    # whiteboard
    g.rect([398,305,704,548],fill=(252,252,250),ol=(130,130,132),w=8)
    g.rect([410,540,692,552],fill=(170,170,172),ol=OL,w=2); g.rect([428,526,470,538],fill=(80,80,85))
    g.line([(430,360),(560,360)],fill=(225,225,228),w=3)
    # floor
    g.vgrad(0,740,W,H,(186,199,212),(164,178,194))
    soft(im,S,lambda d:d.poly([(320,760),(720,740),(720,900),(420,1000)],fill=(255,255,255,40)),30)
    g.line([(0,742),(W,728)],fill=(150,160,172),w=4)
    # sofa (tan leather) + side table with glass
    soft(im,S,lambda d:d.ell([500,735,730,775],fill=(60,70,80,90)),8)
    g.rrect([515,600,740,700],22,fill=(214,160,118),ol=OL,w=5)
    g.rrect([505,650,740,755],20,fill=(202,148,106),ol=OL,w=5)
    g.rrect([505,640,560,740],16,fill=(222,170,128),ol=OL,w=5)
    g.line([(600,660),(600,748)],fill=(175,125,88),w=3); g.line([(680,660),(680,748)],fill=(175,125,88),w=3)
    # executive desk with drawers, phone, mug, papers, chair
    g.rrect([60,520,210,700],26,fill=(60,58,62),ol=OL,w=5); g.rrect([78,540,192,640],18,fill=(78,76,82))      # leather chair back
    soft(im,S,lambda d:d.poly([(-20,820),(560,810),(560,840),(-20,850)],fill=(40,50,60,110)),10)
    g.poly([(-30,642),(520,628),(548,668),(-30,686)],fill=(212,146,86),ol=OL,w=5)                              # top
    g.poly([(-30,686),(548,668),(548,684),(-30,702)],fill=(178,112,62),ol=OL,w=4)
    g.poly([(-30,702),(548,684),(548,812),(-30,830)],fill=(186,118,66),ol=OL,w=5)                              # front
    for x0_,x1_ in ((0,170),(370,530)):                                                                       # drawer pedestals
        y0a=702-(x0_+30)*0.032; g.poly([(x0_,y0a+8),(x1_,y0a+8-(x1_-x0_)*0.032),(x1_,y0a+112-(x1_-x0_)*0.032),(x0_,y0a+112)],fill=(170,106,58),ol=OL,w=3)
        g.line([((x0_+x1_)/2-18,y0a+50),((x0_+x1_)/2+18,y0a+49)],fill=OL,w=5)
    g.poly([(190,696),(350,691),(350,812),(190,818)],fill=(120,74,40),ol=OL,w=3)                              # kneehole
    g.poly([(150,628),(300,624),(310,640),(150,645)],fill=(250,250,248),ol=(150,150,150),w=2)                 # papers
    g.poly([(40,632),(130,630),(132,644),(38,646)],fill=(60,62,70),ol=OL,w=2)                                  # folder
    g.rrect([352,606,420,634],8,fill=(62,62,68),ol=OL,w=3); g.rrect([358,598,414,612],6,fill=(80,80,86),ol=OL,w=3)  # phone
    g.rrect([440,600,468,632],5,fill=(250,250,250),ol=OL,w=3); g.ell([462,606,478,622],ol=OL,w=3)             # mug
    return im.convert("RGB")
def build_board(S):
    im=Image.new("RGBA",(W*S,H*S)); g=D(im,S)
    ceiling(g,(222,226,234),(230,233,240),[(30,90),(380,62)])
    g.vgrad(0,175,W,760,(232,234,240),(222,226,234))
    g.rect([0,215,W,640],fill=(85,92,104))
    skyline(g,0,222,W,632,seed=11,esb=True)
    for x in (0,180,360,540,720): g.line([(x,215),(x,640)],fill=(85,92,104),w=10)
    g.line([(0,640),(W,640)],fill=(85,92,104),w=10)
    soft(im,S,lambda d:d.poly([(0,215),(720,215),(720,640),(0,640)],fill=(255,255,255,40)),40)
    # wall-mounted screen with chart
    g.rrect([110,250,610,560],10,fill=(28,30,36),ol=OL,w=6); g.rect([128,268,592,542],fill=(246,248,252))
    for i in range(6): g.rect([160+i*70,520-(i+1)*38,200+i*70,520],fill=(96,148,212),ol=(60,90,140),w=2)
    g.line([(170,470),(240,440),(310,425),(380,380),(450,350),(530,300)],fill=(64,170,96),w=8)
    g.line([(150,300),(330,300)],fill=(180,184,192),w=6)
    # plant
    g.rrect([640,640,700,740],8,fill=(240,240,236),ol=OL,w=4)
    for a in range(-60,61,20): g.poly([(670,645),(670+90*math.sin(math.radians(a)),560-50*math.cos(math.radians(a))*0.6),(680,645)],fill=(70,140,80),ol=(40,90,50),w=2)
    g.vgrad(0,740,W,H,(150,160,182),(132,142,166))
    g.line([(0,742),(W,730)],fill=(120,130,150),w=4)
    # conference table with chairs
    for cx_ in (70,250,470,650): g.rrect([cx_-45,690,cx_+45,800],18,fill=(48,48,54),ol=OL,w=4)
    soft(im,S,lambda d:d.poly([(-20,930),(740,910),(740,950),(-20,970)],fill=(40,45,60,120)),12)
    g.poly([(-30,800),(750,780),(750,840),(-30,862)],fill=(124,80,58),ol=OL,w=6)
    g.poly([(-30,862),(750,840),(750,866),(-30,890)],fill=(96,60,44),ol=OL,w=4)
    g.rrect([420,770,470,800],4,fill=(250,250,250),ol=OL,w=3); g.poly([(120,790),(230,786),(232,800),(118,804)],fill=(60,62,70),ol=OL,w=2)
    return im.convert("RGB")
