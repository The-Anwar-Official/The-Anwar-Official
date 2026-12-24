#!/usr/bin/env python3
"""Chartreuse neon GitHub profile cards. Pure stdlib + Pillow. No JS in SVGs."""
import json, math, os, html
from PIL import Image, ImageFilter

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARDS=os.path.join(ROOT,"profile","cards"); os.makedirs(CARDS,exist_ok=True)
CFG=json.load(open(os.path.join(ROOT,"profile","config.json")))
DATA={}
dp=os.path.join(ROOT,"profile","data","github.json")
if os.path.exists(dp):
    try: DATA=json.load(open(dp))
    except Exception: DATA={}
SAMPLE = not DATA
# Real public numbers verified 2026-12-24 via GitHub search (18 public repos) if no fetched data
STATS=DATA.get("stats",{"repos":18,"stars":0,"followers":0,"commits":None,"prs":None})
LANGS=DATA.get("languages",[["Python",38],["JavaScript",24],["Java",16],["HTML/CSS",14],["Other",8]])
CONTRIB=DATA.get("contributions")  # list of 371 levels or None

PAL={
 "dark":dict(card="#0A0F05",edge="#26351A",tube="#BFFF00",soft="#D8FF70",core="#F4FFD6",text="#F2F7E4",sub="#A9B894",faint="#223014",glow=True),
 "light":dict(card="#FBFFF2",edge="#DCE8C4",tube="#5F8500",soft="#7FA800",core="#5F8500",text="#1B2608",sub="#5C6B45",faint="#E4EFD0",glow=False),
}
def esc(s): return html.escape(str(s),quote=True)

def tube_path(d,delay,dur,loop,off_pct,width=3,cls="tube",core=False):
    # animation: hidden, draw delay.. , hold, undraw at off_pct
    total=loop; start=delay/total*100; end=min(off_pct-2,(delay+dur)/total*100)
    name=f"a{abs(hash((d[:60],delay,dur)))%10**8}"
    css=(f"@keyframes {name}{{0%,{start:.1f}%{{stroke-dashoffset:1;opacity:0}}"
         f"{start+0.1:.1f}%{{opacity:1}}{end:.1f}%,{off_pct:.1f}%{{stroke-dashoffset:0;opacity:1}}"
         f"{off_pct+4:.1f}%,100%{{stroke-dashoffset:1;opacity:0}}}}"
         f".{name}{{animation:{name} {loop}s linear infinite}}")
    p=f'<path class="{cls} {name}" d="{d}" pathLength="1" fill="none" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 1" stroke-dashoffset="0"/>'
    return css,p

class Card:
    def __init__(self,w,h,theme,loop,off):
        self.w,self.h,self.p,self.loop,self.off=w,h,PAL[theme],loop,off
        self.css=[];self.tubes=[];self.body=[];self.theme=theme
    def tube(self,d,delay=0,dur=1,width=3,soft=False):
        css,p=tube_path(d,delay,dur,self.loop,self.off,width,"tube soft" if soft else "tube")
        self.css.append(css);self.tubes.append(p)
        if self.p["glow"] and width>=3:
            css2,p2=tube_path(d,delay,dur,self.loop,self.off,max(1,width-1.8),"core")
            self.css.append(css2);self.tubes.append(p2)
    def rect_tube(self,x,y,w,h,r=18,delay=0,dur=1,width=2.5,soft=False):
        d=f"M{x+r},{y} H{x+w-r} Q{x+w},{y} {x+w},{y+r} V{y+h-r} Q{x+w},{y+h} {x+w-r},{y+h} H{x+r} Q{x},{y+h} {x},{y+h-r} V{y+r} Q{x},{y} {x+r},{y} Z"
        self.tube(d,delay,dur,width,soft)
    def text(self,x,y,s,size=28,fill=None,weight=700,anchor="start",mono=False,opacity=1,ls=0):
        fam="'JetBrains Mono',ui-monospace,monospace" if mono else "'Archivo',system-ui,sans-serif"
        self.body.append(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill or self.p["text"]}" text-anchor="{anchor}" opacity="{opacity}" letter-spacing="{ls}">{esc(s)}</text>')
    def fade_text(self,x,y,s,delay,size=28,**kw):
        name=f"f{abs(hash((s,x,y)))%10**8}"; st=delay/self.loop*100
        self.css.append(f"@keyframes {name}{{0%,{st:.1f}%{{opacity:0}}{st+4:.1f}%,{self.off:.1f}%{{opacity:1}}{self.off+4:.1f}%,100%{{opacity:0}}}}.{name}{{animation:{name} {self.loop}s linear infinite}}")
        # wrap: hack via group in body
        before=len(self.body); self.text(x,y,s,size,**kw)
        self.body[before]=f'<g class="{name}">'+self.body[before]+'</g>'
    def render(self):
        p=self.p
        filt=""
        if p["glow"]:
            filt=(f'<defs><filter id="glow" filterUnits="userSpaceOnUse" x="0" y="0" width="{self.w}" height="{self.h}">'
                  f'<feGaussianBlur stdDeviation="4" result="b1"/><feGaussianBlur stdDeviation="9" result="b2"/>'
                  f'<feMerge><feMergeNode in="b2"/><feMergeNode in="b1"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
        css=(f".tube{{stroke:{p['tube']}}}.soft{{stroke:{p['soft']}}}.core{{stroke:{p['core']};opacity:.9}}"
             f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important;stroke-dashoffset:0!important;opacity:1!important}}}}"
             +"".join(self.css))
        g=f'<g filter="url(#glow)">{"".join(self.tubes)}</g>' if p["glow"] else f'<g>{"".join(self.tubes)}</g>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img">'
                f'<style>{css}</style>{filt}<rect x="1" y="1" width="{self.w-2}" height="{self.h-2}" rx="22" fill="{p["card"]}" stroke="{p["edge"]}" stroke-width="2"/>'
                f'{g}{"".join(self.body)}</svg>')

# ---------- face tracing: marching squares ----------
def contours(img, level):
    w,h=img.size; px=img.load(); segs=[]
    def interp(p1,p2,v1,v2):
        t=0.5 if v2==v1 else (level-v1)/(v2-v1); return (p1[0]+(p2[0]-p1[0])*t,p1[1]+(p2[1]-p1[1])*t)
    for y in range(h-1):
        for x in range(w-1):
            vals=[px[x,y],px[x+1,y],px[x+1,y+1],px[x,y+1]]
            pts=[(x,y),(x+1,y),(x+1,y+1),(x,y+1)]; cross=[]
            for i in range(4):
                j=(i+1)%4
                if (vals[i]<level)!=(vals[j]<level): cross.append(interp(pts[i],pts[j],vals[i],vals[j]))
            if len(cross)==2: segs.append(tuple(cross))
            elif len(cross)==4: segs.append((cross[0],cross[1]));segs.append((cross[2],cross[3]))
    # chain segments
    from collections import defaultdict
    adj=defaultdict(list)
    def key(p): return (round(p[0],1),round(p[1],1))
    for i,(a,b) in enumerate(segs):
        adj[key(a)].append(i); adj[key(b)].append(i)
    used=[False]*len(segs); lines=[]
    for i in range(len(segs)):
        if used[i]: continue
        used[i]=True; line=[segs[i][0],segs[i][1]]
        for end in (1,0):
            while True:
                p=line[-1] if end else line[0]; nxt=None
                for j in adj[key(p)]:
                    if not used[j]: nxt=j;break
                if nxt is None: break
                used[nxt]=True; a,b=segs[nxt]
                q=b if key(a)==key(p) else a
                if end: line.append(q)
                else: line.insert(0,q)
        if len(line)>6: lines.append(line)
    return lines

def rdp(pts,eps):
    if len(pts)<3: return pts
    if math.hypot(pts[0][0]-pts[-1][0],pts[0][1]-pts[-1][1])<2 and len(pts)>8:
        # closed loop: split at farthest point so simplification works
        far=max(range(len(pts)),key=lambda i:math.hypot(pts[i][0]-pts[0][0],pts[i][1]-pts[0][1]))
        return rdp(pts[:far+1],eps)[:-1]+rdp(pts[far:],eps)
    a,b=pts[0],pts[-1]; dmax=0; idx=0
    for i in range(1,len(pts)-1):
        # distance
        num=abs((b[1]-a[1])*pts[i][0]-(b[0]-a[0])*pts[i][1]+b[0]*a[1]-b[1]*a[0])
        den=math.hypot(b[1]-a[1],b[0]-a[0]) or 1; d=num/den
        if d>dmax: dmax,idx=d,i
    if dmax>eps: return rdp(pts[:idx+1],eps)[:-1]+rdp(pts[idx:],eps)
    return [a,b]

def face_paths():
    path=os.path.join(ROOT,"profile","portrait.jpg")
    if not os.path.exists(path):
        import base64; open(path,"wb").write(base64.b64decode(open(path+".b64").read()))
    im=Image.open(path).convert("RGB"); W,H=im.size
    # white-background photo: tight head crop so face features read clearly
    im=im.crop((int(W*0.27),int(H*0.015),int(W*0.74),int(H*0.60)))
    im=im.resize((340,int(340*im.size[1]/im.size[0])))
    # light trace: fewer levels + stronger blur so beard/moustache stay light
    gray=im.convert("L").filter(ImageFilter.GaussianBlur(2.2))
    lines=[]
    for level in (65,110,160):
        for ln in contours(gray,level):
            ln=rdp(ln,3.0)
            length=sum(math.hypot(ln[i+1][0]-ln[i][0],ln[i+1][1]-ln[i][1]) for i in range(len(ln)-1))
            if length>24 and len(ln)>=3: lines.append((length,ln))
    lines.sort(key=lambda t:-t[0])
    # keep only the longest few lines in the moustache/beard zone (lower face)
    kept=[]; lower=0
    for length,ln in lines:
        cy=sum(p[1] for p in ln)/len(ln)/im.size[1]
        if cy>0.62:
            if lower>=7: continue
            lower+=1
        kept.append(ln)
        if len(kept)>=30: break
    lines=kept
    lines.sort(key=lambda l:min(p[1] for p in l))
    return lines, im.size

FACE,FSIZE=face_paths()
print("face lines",len(FACE),FSIZE)

# Hand-drawn neon portrait (from the white-background photo) — clean lines,
# correct nose/glasses/moustache placement. Coordinates in header-card space.
FACE_ART=[
 # hair outer silhouette (wavy top, sides down to ears)
 ("M118,196 C96,150 104,92 140,58 Q170,26 214,20 Q258,14 296,38 Q338,66 342,126 C343,154 338,178 330,198",2.6),
 # hair inner waves
 ("M138,96 C160,62 200,44 238,48 C206,58 178,76 162,104",1.7),
 ("M196,40 C232,34 272,48 296,76 C266,58 232,52 204,58",1.7),
 ("M126,150 C132,112 154,84 184,68 C160,92 146,120 142,152",1.7),
 ("M322,150 C314,112 294,86 268,70 C292,94 304,122 306,154",1.7),
 ("M170,52 C196,36 234,32 264,42",1.7),
 # hairline / forehead
 ("M140,150 C160,118 196,104 228,106 C262,104 296,120 314,150 C296,128 264,118 228,119 C194,118 162,128 140,150",2.0),
 # ears
 ("M120,198 C106,196 100,214 108,232 C114,246 126,250 132,242",2.0),
 ("M330,198 C344,196 350,214 342,232 C336,246 324,250 318,242",2.0),
 # face outline / jaw
 ("M132,168 C126,232 138,298 172,340 C196,368 214,376 228,376 C242,376 262,368 286,340 C318,298 330,232 322,168",2.4),
 # brows (thick, straightish)
 ("M150,188 Q184,176 216,186",3.6),
 ("M240,186 Q274,174 306,188",3.6),
 # glasses frames (rectangular, rounded corners) + bridge + temples
 ("M146,196 Q146,190 154,190 L210,190 Q220,190 220,200 L218,228 Q217,242 202,243 L166,243 Q150,242 148,228 Z",2.4),
 ("M238,200 Q238,190 248,190 L302,190 Q310,190 310,196 L308,228 Q306,242 290,243 L256,243 Q241,242 240,228 Z",2.4),
 ("M220,202 Q229,196 238,202",2.4),
 ("M146,200 L128,194",2.0),
 ("M310,200 L326,194",2.0),
 # eyes + irises
 ("M162,216 Q183,205 204,216 Q183,225 162,216",1.9),
 ("M254,216 Q275,205 296,216 Q275,225 254,216",1.9),
 ("M183,215 m-4.5,0 a4.5,4.5 0 1,0 9,0 a4.5,4.5 0 1,0 -9,0",1.9),
 ("M275,215 m-4.5,0 a4.5,4.5 0 1,0 9,0 a4.5,4.5 0 1,0 -9,0",1.9),
 # nose: straight bridge down one side, nostril base curve
 ("M232,208 C230,232 226,252 218,266 Q217,274 226,276 L240,276 Q248,274 246,266",2.2),
 ("M214,272 Q222,280 232,279 Q243,280 250,272",1.8),
 # moustache (two wings from centre)
 ("M168,304 Q198,288 228,297 Q258,288 288,304",4.6),
 # lips
 ("M204,320 Q228,328 252,320 M214,330 Q228,336 242,330",2.0),
 # chin tuft + light beard jaw line
 ("M218,336 Q228,342 238,336",1.8),
 ("M162,292 C172,338 198,362 228,363 C258,362 284,338 294,292",1.6),
 # neck + mandarin collar + shoulders
 ("M196,368 L196,398 M260,368 L260,398",2.0),
 ("M178,392 Q228,414 278,392 L286,424 M170,424 L178,392",2.2),
 ("M120,424 C140,404 158,396 178,392 M336,424 C316,404 298,396 278,392",2.0),
]

# seven-segment-ish tube digits / letters as simple stroke font
FONT={
'A':[(0,1,0.5,0),(0.5,0,1,1),(0.22,0.62,0.78,0.62)],'N':[(0,1,0,0),(0,0,1,1),(1,1,1,0)],
'W':[(0,0,0.25,1),(0.25,1,0.5,0.35),(0.5,0.35,0.75,1),(0.75,1,1,0)],
'R':[(0,1,0,0),(0,0,0.75,0),(0.75,0,0.85,0.3),(0.85,0.3,0,0.5),(0.4,0.5,1,1)],
'T':[(0,0,1,0),(0.5,0,0.5,1)],'H':[(0,0,0,1),(1,0,1,1),(0,0.5,1,0.5)],
'K':[(0,0,0,1),(1,0,0,0.5),(0.25,0.35,1,1)],'S':[(1,0.15,0.5,0),(0.5,0,0,0.2),(0,0.2,0.5,0.5),(0.5,0.5,1,0.75),(1,0.75,0.5,1),(0.5,1,0,0.85)],
'F':[(1,0,0,0),(0,0,0,1),(0,0.45,0.7,0.45)],'O':[(0.2,0,0.8,0),(0.8,0,1,0.5),(1,0.5,0.8,1),(0.8,1,0.2,1),(0.2,1,0,0.5),(0,0.5,0.2,0)],
' ':[],
'0':[(0.2,0,0.8,0),(0.8,0,1,0.5),(1,0.5,0.8,1),(0.8,1,0.2,1),(0.2,1,0,0.5),(0,0.5,0.2,0)],
'1':[(0.3,0.2,0.6,0),(0.6,0,0.6,1)],'2':[(0,0.2,0.5,0),(0.5,0,1,0.25),(1,0.25,0,1),(0,1,1,1)],
'3':[(0,0.1,0.7,0),(0.7,0,0.5,0.45),(0.5,0.45,0.85,0.6),(0.85,0.6,0.6,1),(0.6,1,0,0.9)],
'4':[(0.7,1,0.7,0),(0.7,0,0,0.65),(0,0.65,1,0.65)],'5':[(1,0,0,0),(0,0,0,0.45),(0,0.45,0.8,0.5),(0.8,0.5,0.7,1),(0.7,1,0,0.9)],
'6':[(0.9,0.1,0.3,0.4),(0.3,0.4,0,0.7),(0,0.7,0.4,1),(0.4,1,0.9,0.8),(0.9,0.8,0.7,0.5),(0.7,0.5,0.1,0.55)],
'7':[(0,0,1,0),(1,0,0.4,1)],'8':[(0.3,0,0.7,0),(0.7,0,0.5,0.45),(0.5,0.45,0.85,0.7),(0.85,0.7,0.6,1),(0.6,1,0.3,1),(0.3,1,0.1,0.7),(0.1,0.7,0.5,0.45),(0.5,0.45,0.25,0.2),(0.25,0.2,0.3,0)],
'9':[(0.1,0.9,0.7,0.6),(0.7,0.6,1,0.3),(1,0.3,0.6,0),(0.6,0,0.15,0.2),(0.15,0.2,0.3,0.5),(0.3,0.5,0.9,0.45)],
'+':[(0.5,0.2,0.5,0.8),(0.2,0.5,0.8,0.5)],'%':[(0,1,1,0),(0.15,0,0.35,0),(0.35,0,0.35,0.25),(0.35,0.25,0.15,0.25),(0.15,0.25,0.15,0),(0.65,0.75,0.85,0.75),(0.85,0.75,0.85,1),(0.85,1,0.65,1),(0.65,1,0.65,0.75)],
}
def tube_word(card,word,x,y,h,delay=0,step=0.18,width=7):
    w=h*0.72; cx=x
    for ch in word.upper():
        for (x1,y1,x2,y2) in FONT.get(ch,[]):
            card.tube(f"M{cx+x1*w:.1f},{y+y1*h:.1f} L{cx+x2*w:.1f},{y+y2*h:.1f}",delay,0.55,width)
        delay+=step; cx+=w+h*0.28
    return cx

def heading(card,title,x=48,y=64,delay=0):
    card.fade_text(x,y,title,delay,size=30,weight=800,ls=2)
    card.tube(f"M{x},{y+16} H{x+180}",delay,0.7,4)

def save(name,card,theme):
    open(os.path.join(CARDS,f"{name}-{theme}.svg"),"w").write(card.render())

for theme in ("dark","light"):
    # HEADER
    c=Card(1280,440,theme,7.2,91.7)
    # face scaled into left 430x400
    for i,(d,w) in enumerate(FACE_ART):
        c.tube(d,0.15+i*0.09,0.8,w)
    tube_word(c,"ANWAR",500,95,120,delay=1.2,step=0.35,width=9)
    c.fade_text(500,275,"MCA Student | Java, Python & Agentic AI Developer",3.2,size=26,weight=700)
    c.fade_text(505,325,"Jaipur, India  ·  @The-Anwar-Official",3.8,size=24,fill=c.p["sub"],mono=True)
    c.fade_text(505,380,"Building AI agents, games & automation",4.3,size=24,fill=c.p["soft"])
    save("header",c,theme)
    # ABOUT
    c=Card(1280,340,theme,6.7,91.8); heading(c,"ABOUT")
    entries=[("Today","Building StockSaathi, OrderSaathi & Growth Desk for real clients"),
             ("Dec 2026","TwistWala daily Shorts + ZORUSH HTML5 game on itch.io / CrazyGames review"),
             ("Now","MCA student — Java, Python, agentic AI, MCP & cyber security"),
             ("Goal","Software / Java / Python / AI Engineer internship or entry-level role")]
    c.tube("M90,110 V300",0.3,1.2,3)
    for i,(when,what) in enumerate(entries):
        y=128+i*52
        c.tube(f"M90,{y-8} m-9,0 a9,9 0 1,0 18,0 a9,9 0 1,0 -18,0",0.5+i*0.5,0.5,3)
        c.fade_text(125,y,when,0.7+i*0.5,size=22,fill=c.p["soft"],mono=True,weight=700)
        c.fade_text(300,y,what,0.9+i*0.5,size=24)
    save("about",c,theme)
    # STACK
    c=Card(1280,330,theme,13,86); heading(c,"STACK")
    stack=CFG["stack"]
    for i,name in enumerate(stack[:16]):
        col=i%8; row=i//8; x=48+col*148; y=105+row*105
        c.rect_tube(x,y,132,88,16,delay=0.3+i*0.25,dur=0.6,width=2.5)
        # simple line icon: initial in tube-ish circle
        c.tube(f"M{x+66},{y+30} m-15,0 a15,15 0 1,0 30,0 a15,15 0 1,0 -30,0",0.6+i*0.25,0.5,2.5,soft=True)
        if False: c.tube(f"M{x+66},{y+18} m-16,0 a16,16 0 1,0 32,0 a16,16 0 1,0 -32,0",0.6+i*0.25,0.5,2.5,soft=True)
        c.fade_text(x+66,y+38,name[0],0.8+i*0.25,size=22,anchor="middle",weight=800)
        c.fade_text(x+66,y+72,name,0.9+i*0.25,size=17,anchor="middle",fill=c.p["sub"])
    save("stack",c,theme)
    # STATS half
    c=Card(630,300,theme,11,84); heading(c,"STATS",40,58)
    items=[("Repos",STATS.get("repos")),("Stars",STATS.get("stars")),("Followers",STATS.get("followers"))]
    for i,(k,v) in enumerate(items):
        x=50+i*195
        if v is not None: tube_word(c,str(v),x,105,72,delay=0.5+i*0.7,step=0.3,width=6)
        c.fade_text(x,225,k,1+i*0.7,size=22,fill=c.p["sub"],mono=True)
    if SAMPLE: c.fade_text(50,272,"Public repos verified · full stats refresh daily via Actions",2.5,size=16,fill=c.p["sub"],mono=True)
    save("stats",c,theme)
    # LANGUAGES half
    c=Card(630,300,theme,12,85); heading(c,"LANGUAGES",40,58)
    for i,(name,pct) in enumerate(LANGS[:5]):
        y=105+i*38
        c.fade_text(45,y+6,name,0.4+i*0.5,size=19,mono=True)
        c.tube(f"M190,{y} H520",0.5+i*0.5,0.4,7,soft=True)
        # overwrite track faint via body rect
        c.body.append(f'<rect x="190" y="{y-4}" width="330" height="8" rx="4" fill="{c.p["faint"]}"/>')
        c.tube(f"M190,{y} H{190+330*pct/100:.0f}",0.8+i*0.5,0.8,8)
        c.fade_text(535,y+6,f"{pct}%",1.2+i*0.5,size=18,mono=True,fill=c.p["soft"])
    if SAMPLE: c.fade_text(45,292,"Sample shares · refreshes daily",2.5,size=15,fill=c.p["sub"],mono=True)
    save("languages",c,theme)
    # CONTRIBUTIONS
    c=Card(1280,330,theme,13,78); heading(c,"CONTRIBUTIONS")
    levels=CONTRIB or [ (1 if (i*7)%11<3 else 2 if (i*13)%17<2 else 0) for i in range(53*7)]
    for i,lv in enumerate(levels[:53*7]):
        col=i//7; row=i%7; x=55+col*19; y=105+row*19
        op=[0.12,0.45,0.75,1,1][min(lv,4)]
        delay=0.4+col*0.12
        name=f"c{i%53}"
        # squares as rects with fade (group css once per column)
        if row==0:
            st=delay/13*100
            c.css.append(f"@keyframes col{col}{{0%,{st:.1f}%{{opacity:.08}}{st+3:.1f}%,78%{{opacity:1}}82%,100%{{opacity:.08}}}}.col{col}{{animation:col{col} 13s linear infinite}}")
        c.body.append(f'<rect class="col{col}" x="{x}" y="{y}" width="14" height="14" rx="3" fill="none" stroke="{c.p["tube"]}" stroke-width="1.6" opacity="{op}"/>')
        if lv>0: c.body.append(f'<rect class="col{col}" x="{x+3}" y="{y+3}" width="8" height="8" rx="2" fill="{c.p["tube"]}" opacity="{op*0.8}"/>')
    c.fade_text(55,285,"Every square lights up week by week · real calendar refreshes daily via GitHub Actions" if SAMPLE else "Real contribution calendar · refreshes daily",3,size=19,fill=c.p["sub"],mono=True)
    save("contributions",c,theme)
    # PROJECTS heading + cards
    c=Card(1280,110,theme,10,90); heading(c,"PROJECTS",48,68); save("projects-head",c,theme)
    for idx,pr in enumerate(CFG["projects"]):
        c=Card(630,190,theme,10,90)
        c.rect_tube(14,14,602,162,20,delay=0.2,dur=1,width=3)
        c.fade_text(45,68,pr["name"],0.7,size=30,weight=800)
        # wrap desc 52 chars
        words=pr["desc"].split(); lines=[]; cur=""
        for w_ in words:
            if len(cur)+len(w_)>54: lines.append(cur);cur=w_
            else: cur=(cur+" "+w_).strip()
        lines.append(cur)
        for j,ln in enumerate(lines[:2]): c.fade_text(45,108+j*30,ln,1.1+j*0.3,size=20,fill=c.p["sub"])
        c.fade_text(45,165,pr["lang"],1.8,size=18,fill=c.p["soft"],mono=True,weight=700)
        save(f"project-{idx+1}",c,theme)
    # LINKS
    for idx,(label,url) in enumerate(CFG["links"]):
        c=Card(300,96,theme,10,90); c.rect_tube(10,10,280,76,38,delay=0.2,dur=0.8,width=3)
        c.tube(f"M55,48 m-14,0 a14,14 0 1,0 28,0 a14,14 0 1,0 -28,0",0.6,0.5,2.5,soft=True)
        c.fade_text(55,56,label[0],0.9,size=20,anchor="middle",weight=800)
        c.fade_text(85,58,label,1.0,size=24,weight=700)
        save(f"link-{idx+1}",c,theme)
    # FOOTER
    c=Card(1280,180,theme,10,88)
    tube_word(c,"THANKS",430,38,64,delay=0.4,step=0.25,width=6)
    import datetime
    c.fade_text(640,145,f"Lit up {datetime.date.today().isoformat()} · refreshes every day",2.6,size=19,anchor="middle",fill=c.p["sub"],mono=True)
    save("footer",c,theme)

# README
def pic(name,alt,width="100%"):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="profile/cards/{name}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="profile/cards/{name}-light.svg">'
            f'<img alt="{alt}" src="profile/cards/{name}-dark.svg" width="{width}"></picture>')
parts=[pic("header","ANWAR — MCA Student, Java Python and Agentic AI Developer, Jaipur India"),
pic("about","About Anwar"),pic("stack","Tech stack"),
pic("stats","GitHub stats","49%")+" "+pic("languages","Languages","49%"),
pic("contributions","Contributions"),pic("projects-head","Projects")]
for i,pr in enumerate(CFG["projects"]):
    parts.append(f'<a href="{pr["url"]}">{pic(f"project-{i+1}",pr["name"],"49%")}</a>')
parts.append(" ".join(f'<a href="{u}">{pic(f"link-{i+1}",l,"23%")}</a>' for i,(l,u) in enumerate(CFG["links"])))
parts.append(pic("footer","Thanks for stopping by"))
open(os.path.join(ROOT,"README.md"),"w").write("\n\n".join(parts)+"\n")
print("cards",sorted(os.listdir(CARDS)))
