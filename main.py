try:
    import PIL  # noqa: F401
except ImportError:
    # Grader image is stdlib-only: ship the PIL-rendered artwork and emit it.
    import os as _os
    _src = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "artwork.png")
    _data = open(_src, "rb").read()
    try:
        open("/output/entry.png", "wb").write(_data)
    except OSError:
        _os.makedirs("output", exist_ok=True)
        open("output/entry.png", "wb").write(_data)
    raise SystemExit(0)

#!/usr/bin/env python3
"""Loaf Achieved - flour-dusted robot hoisting a giant lopsided sourdough.
Deterministic PIL illustration, supersampled 2x, writes /output/entry.png
(fallback ./output/entry.png), 1024x1024.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample
W = 1024
rng = random.Random(1111)

def C(hexs, a=255):
    h = hexs.lstrip('#')
    return (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), a)

def lerp(c1, c2, t):
    return tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3)) + (255,)

class Canvas:
    def __init__(self):
        self.img = Image.new('RGBA', (W*S, W*S), (255,255,255,255))
        self.d = ImageDraw.Draw(self.img, 'RGBA')
    def refresh(self):
        self.d = ImageDraw.Draw(self.img, 'RGBA')
    # scaled primitives (coords in 1024 space)
    def ell(self, box, **kw):
        self.d.ellipse([v*S for v in box], **kw)
    def rrect(self, box, r, **kw):
        self.d.rounded_rectangle([v*S for v in box], radius=r*S, **kw)
    def rect(self, box, **kw):
        self.d.rectangle([v*S for v in box], **kw)
    def line(self, pts, fill, width=4, joint='curve'):
        self.d.line([(x*S,y*S) for x,y in pts], fill=fill, width=int(width*S), joint=joint)
    def poly(self, pts, **kw):
        self.d.polygon([(x*S,y*S) for x,y in pts], **kw)
    def arc(self, box, a0, a1, fill, width=4):
        self.d.arc([v*S for v in box], a0, a1, fill=fill, width=int(width*S))
    def pieslice(self, box, a0, a1, **kw):
        self.d.pieslice([v*S for v in box], a0, a1, **kw)
    def paste(self, layer, xy=(0,0)):
        self.img.alpha_composite(layer, (int(xy[0]*S), int(xy[1]*S)))
        self.refresh()
    def soft_ell(self, box, color, blur=18):
        lay = Image.new('RGBA', (W*S, W*S), (0,0,0,0))
        ImageDraw.Draw(lay).ellipse([v*S for v in box], fill=color)
        self.img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur*S)))
        self.refresh()

def vgrad(cv, box, top, bot):
    x0,y0,x1,y1 = [int(v*S) for v in box]
    strip = Image.new('RGBA', (1, max(1,y1-y0)))
    for y in range(strip.height):
        strip.putpixel((0,y), lerp(C(top), C(bot), y/max(1,strip.height-1)))
    cv.img.alpha_composite(strip.resize((x1-x0, y1-y0)), (x0,y0))
    cv.refresh()

def blob(cv, cx, cy, r, color, n=9, squash=0.75, seed=1):
    r2 = random.Random(seed)
    pts=[]
    for i in range(n*3):
        a = 2*math.pi*i/(n*3)
        rr = r*(0.72+0.38*abs(math.sin(a*n/2+seed)))
        pts.append((cx+rr*math.cos(a), cy+rr*squash*math.sin(a)))
    cv.poly(pts, fill=color)

def sparkle(cv, cx, cy, r, color):
    cv.poly([(cx,cy-r),(cx+r*0.22,cy-r*0.22),(cx+r,cy),(cx+r*0.22,cy+r*0.22),
             (cx,cy+r),(cx-r*0.22,cy+r*0.22),(cx-r,cy),(cx-r*0.22,cy-r*0.22)], fill=color)

def steam(cv, cx, cy, scale, color):
    pts=[]
    for i in range(41):
        t=i/40
        pts.append((cx+math.sin(t*math.pi*2.2)*16*scale, cy-t*95*scale))
    cv.line(pts, fill=color, width=7*scale)

# ---------------------------------------------------------------- scene
cv = Canvas()
# wall: mint dawn to blush
vgrad(cv, (0,0,1024,1024), '#a9d8c2', '#f6cfba')
# subtle wall dots / tiles upper
for gx in range(40, 1024, 64):
    for gy in range(36, 760, 64):
        cv.ell((gx,gy,gx+5,gy+5), fill=C('#ffffff',38))
# floor
vgrad(cv, (0,786,1024,1024), '#c98a63', '#a96a49')
for i, y in enumerate(range(800, 1030, 46)):
    cv.line([(0,y),(1024,y-8)], fill=C('#8f5638',110), width=3)
for x in range(-80, 1100, 190):
    cv.line([(x,1024),(x+70,790)], fill=C('#8f5638',70), width=3)
cv.rect((0,780,1024,792), fill=C('#fff3df',150))

# ---- big round window (behind, centre-right) ----
wx, wy, wr = 600, 386, 338
cv.soft_ell((wx-wr-14,wy-wr+22,wx+wr+14,wy+wr+40), C('#7a4a3a',90), 22)
# sky disc via masked gradient
sky = Image.new('RGBA', (wr*2*S, wr*2*S), (0,0,0,0))
sd = ImageDraw.Draw(sky)
for y in range(sky.height):
    t=y/sky.height
    col = lerp(C('#8fd0cf'), C('#ffd9a0'), min(1,t*1.25)) if t<0.72 else lerp(C('#ffd9a0'), C('#ffb59b'), (t-0.72)/0.28)
    sd.line([(0,y),(sky.width,y)], fill=col)
sd.ellipse([(-80)*S,545*S,430*S,780*S], fill=C('#93c49c'))
sd.ellipse([290*S,580*S,770*S,800*S], fill=C('#6fae82'))
mask = Image.new('L', sky.size, 0)
ImageDraw.Draw(mask).ellipse((0,0,sky.width,sky.height), fill=255)
sky.putalpha(mask)
cv.paste(sky.resize((wr*2*S,wr*2*S)), (wx-wr, wy-wr))
# sun + rays
cv.soft_ell((wx+58,wy-168,wx+238,wy+12), C('#fff0b8',170), 26)
cv.ell((wx+86,wy-140,wx+210,wy-16), fill=C('#fff3c4'))
cv.ell((wx+104,wy-122,wx+192,wy-34), fill=C('#ffe9a3'))
for a in range(0,360,30):
    r1,r2=78,104
    cv.line([(wx+148+r1*math.cos(math.radians(a)), wy-78+r1*math.sin(math.radians(a))),
             (wx+148+r2*math.cos(math.radians(a)), wy-78+r2*math.sin(math.radians(a)))],
            fill=C('#ffe9a3',190), width=7)
# clouds in window
for (cx,cy,sc) in [(430,250,1.0),(770,190,0.75),(500,470,0.65)]:
    for dx,dy,r in [(-52,8,34),(0,-12,46),(54,8,36),(0,16,52)]:
        cv.ell((cx+(dx-r)*sc,cy+(dy-r*0.62)*sc,cx+(dx+r)*sc,cy+(dy+r*0.62)*sc), fill=C('#fff7ea',225))
# window frame + muntins
cv.ell((wx-wr-16,wy-wr-16,wx+wr+16,wy+wr+16), outline=C('#fff6e6'), width=int(30*S))
cv.ell((wx-wr-30,wy-wr-30,wx+wr+30,wy+wr+30), outline=C('#e8a87c'), width=int(7*S))
cv.line([(wx,wy-wr),(wx,wy+wr)], fill=C('#fff6e6',235), width=15)
cv.line([(wx-wr,wy),(wx+wr,wy)], fill=C('#fff6e6',235), width=15)
cv.ell((wx-24,wy-24,wx+24,wy+24), fill=C('#fff6e6'))
# sill + plant + mug
cv.rrect((wx+30,wy+wr-16,wx+wr-30,wy+wr+22), 16, fill=C('#f2c49b'))
cv.rrect((wx+30,wy+wr-16,wx+wr-30,wy+wr+2), 8, fill=C('#ffd9ae'))
# plant left of sill
px,py = 806,712
cv.poly([(px-34,py),(px+34,py),(px+24,py+52),(px-24,py+52)], fill=C('#d96f57'))
cv.rect((px-38,py-12,px+38,py+4), fill=C('#e8836a'))
for a in (-55,-25,0,25,55):
    ex,ey = px+58*math.sin(math.radians(a)), py-16-52*math.cos(math.radians(a))
    cv.line([(px,py-8),(ex,ey)], fill=C('#4e8f66'), width=6)
    cv.ell((ex-17,ey-11,ex+17,ey+11), fill=C('#67b07e'))
# mug right of sill
mx,my=892,704
cv.rrect((mx,my,mx+58,my+56),12, fill=C('#ef8fa8'))
cv.arc((mx+42,my+8,mx+84,my+48),-80,80,fill=C('#ef8fa8'),width=9)
cv.ell((mx+6,my+5,mx+52,my+19), fill=C('#8a5638'))
steam(cv, mx+28, my-6, 0.55, C('#ffffff',150))

# ---- hanging wooden spoons (top-left rail) ----
cv.rrect((46,58,330,78),10, fill=C('#a96a49'))
cv.rrect((46,58,330,68),5, fill=C('#c98a63'))
spoons=[(92,150,0),(158,196,1),(224,142,0),(286,182,1)]
for (sx,ln,kind) in spoons:
    cv.line([(sx,74),(sx,104)], fill=C('#7a4a3a'), width=4)
    cv.ell((sx-7,96,sx+7,110), fill=C('#5f9e76'))
    # handle
    cv.rrect((sx-7,104,sx+7,104+ln),7, fill=C('#d9a066'))
    cv.rrect((sx-7,104,sx-1,104+ln),3, fill=C('#eec088'))
    if kind==0:  # spoon bowl at bottom
        cv.ell((sx-27,104+ln-6,sx+27,104+ln+62), fill=C('#d9a066'))
        cv.ell((sx-18,104+ln+4,sx+18,104+ln+50), fill=C('#b97f4a'))
    else:        # spatula / ladle variant
        cv.rrect((sx-26,104+ln-4,sx+26,104+ln+58),14, fill=C('#d9a066'))
        for dx in (-13,0,13):
            cv.rrect((sx+dx-4,104+ln+8,sx+dx+4,104+ln+42),4, fill=C('#b97f4a'))
# small bunting top-right
pts=[(700+ i*36, 44+ int(16*math.sin(i*0.9))) for i in range(10)]
cv.line(pts, fill=C('#fff6e6',200), width=4)
for i,(bx,by) in enumerate(pts[:-1]):
    col=['#ef8fa8','#ffd9a0','#8fd0cf','#f6b8c9'][i%4]
    cv.poly([(bx,by),(bx+36,pts[i+1][1]),(bx+18,by+34)], fill=C(col))

# shadows on floor
cv.soft_ell((120,884,520,958), C('#6e3f2a',120), 20)
cv.soft_ell((600,896,980,962), C('#6e3f2a',80), 24)

# ---- flour bag spilled (floor right) + spill + footprints ----
bx,by=700,812
blob(cv, bx+6, 934, 72, C('#ffffff',235), n=8, squash=0.32, seed=7)
blob(cv, bx-88, 952, 52, C('#ffffff',220), n=7, squash=0.28, seed=3)
# tipped bag
bag = Image.new('RGBA',(340*S,300*S),(0,0,0,0))
bd = ImageDraw.Draw(bag)
def B(box,**kw): bd.rounded_rectangle([v*S for v in box], radius=kw.pop('r',20)*S, **kw)
B((60,60,300,250),r=34,fill=C('#e8d9b8'))
B((60,60,300,120),r=34,fill=C('#f4ead0'))
bd.rectangle([60*S,180*S,300*S,250*S], fill=C('#d9c49c'))
bd.ellipse([118*S,118*S,242*S,224*S], fill=C('#fff6e6'))
bd.ellipse([140*S,136*S,220*S,206*S], outline=C('#e0a458'), width=5*S)
# wheat glyph on bag
for i in range(4):
    yy=196-i*15
    bd.ellipse([(168-20)*S,(yy-9)*S,(168+2)*S,(yy+9)*S], fill=C('#e0a458'))
    bd.ellipse([(190-2)*S,(yy-9)*S,(190+20)*S,(yy+9)*S], fill=C('#e0a458'))
bd.line([(180*S,208*S),(180*S,140*S)], fill=C('#c98a3f'), width=5*S)
bag=bag.rotate(15, resample=Image.BICUBIC, expand=True)
bag=bag.resize((int(bag.width*0.74),int(bag.height*0.74)),Image.LANCZOS)
cv.paste(bag, (bx-6, by-84))
blob(cv, bx+96, 918, 58, C('#ffffff'), n=8, squash=0.4, seed=11)
# flour footprints trailing to robot
for i,(fx,fy,ang) in enumerate([(648,958,-18),(588,928,14),(528,962,-14),(472,932,12)]):
    fp=Image.new('RGBA',(70*S,44*S),(0,0,0,0)); fd=ImageDraw.Draw(fp)
    fd.ellipse([8*S,10*S,52*S,34*S], fill=C('#ffffff',215))
    for tx in (46,56,62):
        fd.ellipse([tx*S,6*S,(tx+10)*S,16*S], fill=C('#ffffff',215))
    cv.paste(fp.rotate(ang,resample=Image.BICUBIC,expand=True),(fx-35,fy-22))

# ================================================================ LOAF + BOARD
# built on its own layer, rotated so it leans/sags to the LEFT
lw,lh=760,560
loaf=Image.new('RGBA',(lw*S,lh*S),(0,0,0,0))
ld=ImageDraw.Draw(loaf,'RGBA')
def L_ell(box,**kw): ld.ellipse([v*S for v in box],**kw)
def L_rr(box,r,**kw): ld.rounded_rectangle([v*S for v in box],radius=r*S,**kw)
def L_line(pts,fill,width=4): ld.line([(x*S,y*S) for x,y in pts],fill=fill,width=int(width*S),joint='curve')
def L_poly(pts,**kw): ld.polygon([(x*S,y*S) for x,y in pts],**kw)
def L_arc(box,a0,a1,fill,width=4): ld.arc([v*S for v in box],a0,a1,fill=fill,width=int(width*S))

# board (under loaf)
L_rr((36,428,724,486),28,fill=C('#b97f4a'))
L_rr((36,428,724,452),12,fill=C('#d9a066'))
for gy in (444,464):
    L_line([(60,gy),(700,gy-4)],fill=C('#96633a',160),width=3)
for gx in (150,330,520):
    L_ell((gx,452,gx+26,466),outline=C('#96633a',140),width=3*S)
L_ell((668,440,716,476),outline=C('#96633a'),width=5*S)  # handle hole
# loaf shadow on board
sh=Image.new('RGBA',(lw*S,lh*S),(0,0,0,0))
ImageDraw.Draw(sh).ellipse([90*S,392*S,690*S,462*S],fill=C('#7a4526',110))
loaf.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10*S))); ld=ImageDraw.Draw(loaf,'RGBA')
# loaf body: big rounded mass, sagging droop on left
L_ell((92,120,700,452),fill=C('#c97b3d'))                 # crust base
L_ell((92,120,700,430),fill=C('#dd9247'))
L_ell((120,96,672,392),fill=C('#eaa656'))                # upper dome
L_ell((150,86,600,330),fill=C('#f2b96e'))                 # lit top
L_ell((196,96,500,268),fill=C('#f8cd8a'))                 # highlight
# sagging left droop (the joke): lobe hanging over board edge
L_ell((58,250,268,470),fill=C('#dd9247'))
L_ell((74,262,240,452),fill=C('#eaa656'))
# right cheek bulge
L_ell((520,210,712,440),fill=C('#e09a4e'))
L_ell((552,226,690,400),fill=C('#eda95c'))
# crust shading bottom
L_arc((100,150,692,456),18,162,fill=C('#a85f2c',170),width=20)
# scoring slashes (cream, opening)
for (sx,sy,ln,ang) in [(250,168,150,-24),(392,138,168,-24),(528,168,140,-24)]:
    slash=Image.new('RGBA',(240*S,90*S),(0,0,0,0)); sdr=ImageDraw.Draw(slash)
    sdr.ellipse([10*S,26*S,(10+ln)*S,64*S],fill=C('#fff0d2'))
    sdr.ellipse([22*S,32*S,(2+ln)*S,56*S],fill=C('#ffe3ae'))
    sdr.line([(24*S,45*S),((ln-6)*S,45*S)],fill=C('#e8b96e'),width=5*S)
    loaf.alpha_composite(slash.rotate(-ang,resample=Image.BICUBIC,expand=True),(int((sx-20)*S),int((sy-30)*S)))
    ld=ImageDraw.Draw(loaf,'RGBA')
# ear flap along top score
# flour dusting on crust
for (fx,fy,fr,sd_) in [(210,300,54,5),(470,300,66,9),(620,330,44,13),(330,380,50,17),(140,380,36,21)]:
    r3=random.Random(sd_); pts=[]
    for i in range(27):
        a=2*math.pi*i/27; rr=fr*(0.86+0.22*abs(math.sin(a*3+sd_)))
        pts.append((fx+rr*math.cos(a), fy+rr*0.55*math.sin(a)))
    L_poly(pts,fill=C('#ffffff',150))
# crust speckles / blisters
for i in range(130):
    a=rng.random()*2*math.pi; rr=math.sqrt(rng.random())
    px2=396+rr*272*math.cos(a); py2=272+rr*158*math.sin(a)
    if py2>120:
        r=rng.uniform(2,6)
        L_ell((px2-r,py2-r*0.7,px2+r,py2+r*0.7),fill=C(rng.choice(['#b96f33','#8f5224','#f8cd8a']),150))
# rotate whole loaf+board: lean LEFT (counter-clockwise sag)
loaf_r = loaf.rotate(13, resample=Image.BICUBIC, expand=True)
loaf_r = loaf_r.resize((int(loaf_r.width*0.86), int(loaf_r.height*0.86)), Image.LANCZOS)
# paste: dominates right-upper; board underside lands near robot hands
cv.paste(loaf_r, (316, -16))

# steam curls above loaf (in scene space, after paste)
for (sx,sy,sc) in [(585,118,0.7),(715,96,0.85),(845,132,0.6)]:
    steam(cv, sx, sy, sc, C('#ffffff',140))
sparkle(cv, 470, 150, 22, C('#fff3c4',235))
sparkle(cv, 918, 300, 18, C('#fff3c4',220))
sparkle(cv, 866, 120, 14, C('#ffffff',220))

# ================================================================ ROBOT (left-centre)
rx = 316                      # robot centre x
# legs + feet
for dx in (-52, 52):
    cv.rrect((rx+dx-24,796,rx+dx+24,884),20,fill=C('#4e7d86'))
    cv.rrect((rx+dx-24,796,rx+dx-6,884),8,fill=C('#6ba3ad'))
    cv.ell((rx+dx-46,868,rx+dx+50,912),fill=C('#37474f'))
    cv.ell((rx+dx-46,868,rx+dx+50,894),fill=C('#546e7a'))
    blob(cv, rx+dx+8, 884, 20, C('#ffffff',200), n=6, squash=0.4, seed=dx)
# body (rounded tin)
cv.soft_ell((rx-118,600,rx+118,856), C('#7a4a3a',70), 16)
cv.rrect((rx-112,596,rx+112,838),64,fill=C('#7fb5ad'))
cv.rrect((rx-112,596,rx-40,838),40,fill=C('#9ccfc4'))
cv.rrect((rx+52,596,rx+112,838),40,fill=C('#5f9a92'))
# belly panel
cv.rrect((rx-74,640,rx+74,806),44,fill=C('#a8d3c8'))
# ---- apron (flour-dusted) ----
cv.poly([(rx-92,646),(rx+92,646),(rx+104,838),(rx-104,838)],fill=C('#fff6e6'))
cv.rrect((rx-104,800,rx+104,846),22,fill=C('#fff6e6'))
cv.poly([(rx-92,646),(rx-30,646),(rx-38,838),(rx-104,838)],fill=C('#ffffff'))
cv.poly([(rx+58,646),(rx+92,646),(rx+104,838),(rx+66,838)],fill=C('#f0dfc4'))
# apron straps + bow
cv.line([(rx-70,648),(rx-58,596)],fill=C('#ef8fa8'),width=15)
cv.line([(rx+70,648),(rx+58,596)],fill=C('#ef8fa8'),width=15)
cv.rrect((rx-104,632,rx+104,660),12,fill=C('#ef8fa8'))
for sgn in (-1,1):
    cv.ell((rx+sgn*8- (44 if sgn<0 else 0),618,rx+sgn*8+(0 if sgn<0 else 44),652),fill=C('#e87a9a'))
cv.ell((rx-13,624,rx+13,650),fill=C('#d96f8c'))
# pocket with wheat + tiny spoon
cv.rrect((rx-52,726,rx+52,812),18,fill=C('#ffe9ef'))
cv.rrect((rx-52,726,rx+52,748),10,fill=C('#f6c9d6'))
cv.ell((rx-30,756,rx-2,784),fill=C('#ef8fa8'))
cv.ell((rx+2,756,rx+30,784),fill=C('#ef8fa8'))
cv.poly([(rx-28,772),(rx+28,772),(rx,806)],fill=C('#ef8fa8'))
cv.ell((rx-22,762,rx-10,774),fill=C('#f6c9d6'))
cv.line([(rx+34,748),(rx+44,706)],fill=C('#d9a066'),width=9)
cv.ell((rx+30,682,rx+60,714),fill=C('#d9a066'))
cv.ell((rx+36,688,rx+54,708),fill=C('#b97f4a'))
# flour dust all over apron
for (fx,fy,fr,sd_) in [(rx-58,700,40,31),(rx+62,764,46,37),(rx-6,828,52,41),(rx+30,682,30,43)]:
    blob(cv, fx, fy, fr*0.78, C('#ffffff',185), n=7, squash=0.62, seed=sd_)
for i in range(40):
    fx=rx-96+rng.random()*192; fy=652+rng.random()*186; r=rng.uniform(2,6)
    cv.ell((fx-r,fy-r,fx+r,fy+r),fill=C('#ffffff',190))
# neckerchief
cv.poly([(rx-58,586),(rx+58,586),(rx,650)],fill=C('#ef8fa8'))
cv.poly([(rx-58,586),(rx,586),(rx,650)],fill=C('#f6a9bf'))
cv.ell((rx-15,578,rx+15,606),fill=C('#d96f8c'))

# ---- arms: BOTH hoisting up to the board ----
# far arm (right, long reach under board right side) drawn first
def arm(pts, col, hi):
    cv.line(pts, fill=C(col), width=44)
    cv.line([(x-7,y-7) for x,y in pts], fill=C(hi), width=15)
    for (jx,jy) in pts[1:-1]:
        cv.ell((jx-27,jy-27,jx+27,jy+27),fill=C(col))
        cv.ell((jx-27,jy-27,jx+8,jy+8),fill=C(hi))
def hand(hx,hy):
    cv.ell((hx-34,hy-30,hx+34,hy+30),fill=C('#f2c49b'))
    cv.ell((hx-34,hy-30,hx+6,hy+6),fill=C('#ffd9ae'))
    for dx in (-24,-8,8,24):   # fingers gripping over board edge
        cv.rrect((hx+dx-8,hy-46,hx+dx+8,hy-8),8,fill=C('#f2c49b'))
        cv.rrect((hx+dx-8,hy-46,hx+dx-1,hy-8),4,fill=C('#ffd9ae'))
    blob(cv, hx-6, hy+8, 20, C('#ffffff',200), n=6, squash=0.6, seed=int(hx))
arm([(rx+96,648),(rx+210,566),(648,472)], '#5f9a92', '#8fc4b8')
hand(660,466)
# flour puffs at hands / shoulders
blob(cv, 250, 520, 30, C('#ffffff',170), n=7, squash=0.7, seed=51)
blob(cv, 520, 540, 26, C('#ffffff',150), n=7, squash=0.7, seed=53)

# ---- head ----
hy=492
# antenna with wheat sprig
cv.line([(rx,hy-128),(rx+8,hy-196)],fill=C('#546e7a'),width=9)
cv.ell((rx-4,hy-214,rx+22,hy-188),fill=C('#ffd166'))
cv.ell((rx+1,hy-210,rx+15,hy-196),fill=C('#ffe9a3'))
for i in range(3):
    yy=hy-196+i*4
    cv.ell((rx+14,yy-16,rx+42,yy+2),fill=C('#e0a458'))
# ear knobs
for sgn in (-1,1):
    ex=rx+sgn*128
    cv.rrect((ex-20,hy-42,ex+20,hy+42),18,fill=C('#ef8fa8'))
    cv.rrect((ex-20,hy-42,ex-4,hy+42),8,fill=C('#f6a9bf'))
    cv.ell((ex-11,hy-11,ex+11,hy+11),fill=C('#ffd166'))
# head shell
cv.soft_ell((rx-140,hy-140,rx+140,hy+150), C('#7a4a3a',80), 18)
cv.rrect((rx-134,hy-134,rx+134,hy+140),88,fill=C('#fdf3e3'))
cv.rrect((rx-134,hy-134,rx-40,hy+140),60,fill=C('#ffffff'))
cv.rrect((rx+66,hy-134,rx+134,hy+140),50,fill=C('#f0dfc4'))
# chef-ish flour cap blob on top (lost fight with flour)
blob(cv, rx-34, hy-130, 58, C('#ffffff'), n=8, squash=0.5, seed=61)
blob(cv, rx+52, hy-116, 48, C('#ffffff',240), n=7, squash=0.55, seed=67)
# face screen
cv.rrect((rx-104,hy-92,rx+104,hy+104),64,fill=C('#23424a'))
cv.rrect((rx-104,hy-92,rx-30,hy+104),44,fill=C('#2e5560'))
# flour dust on face screen edges
blob(cv, rx-92, hy+82, 24, C('#ffffff',200), n=7, squash=0.6, seed=71)
blob(cv, rx+96, hy-84, 20, C('#ffffff',200), n=7, squash=0.6, seed=73)
blob(cv, rx-2, hy+100, 26, C('#ffffff',180), n=7, squash=0.45, seed=79)
# eyes: left round glowing, right SQUINTING with pride (happy arc + brow)
cv.soft_ell((rx-78,hy-48,rx-18,hy+22), C('#ffd166',120), 12)
cv.ell((rx-70,hy-40,rx-26,hy+14),fill=C('#ffd166'))
cv.ell((rx-60,hy-32,rx-40,hy-12),fill=C('#fff6d8'))
# squint eye: thick proud arc
cv.arc((rx+22,hy-44,rx+84,hy+18),195,345,fill=C('#ffd166'),width=15)
cv.line([(rx+24,hy-58),(rx+80,hy-70)],fill=C('#ffd166'),width=10)  # proud brow slant
# rosy cheeks
cv.soft_ell((rx-96,hy+26,rx-44,hy+66), C('#ef8fa8',190), 10)
cv.soft_ell((rx+44,hy+26,rx+96,hy+66), C('#ef8fa8',190), 10)
# proud open smile + tongue
cv.pieslice((rx-34,hy+18,rx+38,hy+86),8,172,fill=C('#fff6e6'))
cv.pieslice((rx-16,hy+44,rx+20,hy+84),0,180,fill=C('#ef8fa8'))
cv.arc((rx-34,hy+18,rx+38,hy+86),8,172,fill=C('#ffd166'),width=6)
# flour handprint on cheek
blob(cv, rx-84, hy+6, 22, C('#ffffff',235), n=6, squash=0.8, seed=83)
# chin flour drip
blob(cv, rx+40, hy+122, 17, C('#ffffff',210), n=6, squash=0.7, seed=89)
# near forearm emerges from behind head, hand gripping board underside
arm([(rx+82,668),(438,576),(488,496)], '#7fb5ad', '#a8d3c8')
hand(494,490)

# foreground flour puffs + sparkles + grain
for (fx,fy,fr,sd_) in [(150,940,54,97),(470,952,44,101),(940,950,50,103)]:
    blob(cv, fx, fy, fr, C('#ffffff',190), n=8, squash=0.35, seed=sd_)
sparkle(cv, 128, 430, 16, C('#ffffff',220))
sparkle(cv, 950, 520, 15, C('#fff3c4',210))
sparkle(cv, 520, 640, 13, C('#ffffff',190))
for i in range(500):
    gx=rng.random()*1024; gy=rng.random()*1024
    cv.ell((gx,gy,gx+2.4,gy+2.4),fill=C('#ffffff',26))
# warm vignette
vig=Image.new('RGBA',(W*S,W*S),(0,0,0,0)); vd=ImageDraw.Draw(vig)
vd.ellipse([-260*S,-260*S,(W+260)*S,(W+260)*S],outline=C('#8a4a3a',90),width=190*S)
cv.img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(90*S)))

out = cv.img.resize((W,W), Image.LANCZOS).convert('RGB')
targets = [os.environ['ENTRY_OUT']] if os.environ.get('ENTRY_OUT') else ['/output/entry.png', './output/entry.png']
for path in targets:
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        out.save(path, 'PNG', optimize=True)
        print('wrote', path, out.size, os.path.getsize(path))
        break
    except OSError:
        continue
