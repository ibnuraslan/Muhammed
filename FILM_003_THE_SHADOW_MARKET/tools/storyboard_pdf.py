"""Storyboard PDF generator for VEYR - THE SHADOW MARKET.
Usage: python3 FILM_003_THE_SHADOW_MARKET/tools/storyboard_pdf.py
Panels are PIL value sketches (greyscale + amber accent); layout via reportlab."""
import os, sys, math, io
from PIL import Image, ImageDraw, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "01_Preproduction"))
from shotlist import SHOTS
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor

W, H = 640, 360
K, D, M, L, P = (25,25,28), (70,70,75), (125,125,130), (185,185,188), (235,235,232)
AMB, AMB2 = (240,165,40), (255,210,110)

# ---------- figures ----------
def fig(d, kind, x, gy, s, col=K):
    x, gy = x*W, gy*H
    dims = {"child":(22,62),"mother":(30,110),"woman":(28,105),"worker":(32,112),"baker":(40,112),
            "old":(30,95),"merchant":(22,170),"officer":(60,130),"rich":(34,112),"dog":(46,24)}
    w, h = dims.get(kind,(30,110)); w*=s; h*=s
    if kind=="dog":
        d.ellipse([x-w/2,gy-h,x+w/2,gy-h*.3],fill=col); d.ellipse([x+w*.35,gy-h*1.3,x+w*.7,gy-h*.7],fill=col)
        for dx in(-.35,.3): d.rectangle([x+dx*w,gy-h*.5,x+dx*w+4,gy],fill=col)
        return
    hr = w*.38 if kind!="child" else w*.5
    top = gy-h
    if kind=="old": x2 = x+6*s
    else: x2 = x
    d.ellipse([x2-hr,top,x2+hr,top+2*hr],fill=col)
    if kind=="mother" or kind=="woman":  # dress / shawl
        d.polygon([(x-w*.35,top+2*hr),(x+w*.35,top+2*hr),(x+w*.7,gy),(x-w*.7,gy)],fill=col)
    elif kind=="merchant":  # top hat + thin coat
        d.rectangle([x-hr*.9,top-hr*1.6,x+hr*.9,top+hr*.3],fill=col); d.rectangle([x-hr*1.5,top,x+hr*1.5,top+hr*.3],fill=col)
        d.polygon([(x-w*.4,top+2*hr),(x+w*.4,top+2*hr),(x+w*.55,gy),(x-w*.55,gy)],fill=col)
    elif kind=="officer":  # broad, cap
        d.rectangle([x-hr*1.1,top-hr*.4,x+hr*1.1,top+hr*.5],fill=col)
        d.rounded_rectangle([x-w/2,top+2*hr,x+w/2,gy-h*.35],8,fill=col)
        d.rectangle([x-w*.38,gy-h*.36,x-w*.05,gy],fill=col); d.rectangle([x+w*.05,gy-h*.36,x+w*.38,gy],fill=col)
    else:
        d.rounded_rectangle([x-w/2,top+2*hr,x+w/2,gy-h*.4],6,fill=col)
        d.rectangle([x-w*.4,gy-h*.41,x-w*.06,gy],fill=col); d.rectangle([x+w*.06,gy-h*.41,x+w*.4,gy],fill=col)
        if kind=="rich": d.rectangle([x-hr,top-hr*.9,x+hr,top+hr*.3],fill=col)
        if kind=="worker": d.pieslice([x-hr*1.2,top-hr*.3,x+hr*1.2,top+hr*1.2],180,360,fill=col)
        if kind=="old": d.line([x+w*.6,top+3*hr,x+w*.8,gy],fill=col,width=3)

def shadow_fig(d, kind, x, gy, s, col):  # wall-cast silhouette, bigger
    fig(d, kind, x, gy, s, col)

def lantern(d, x, y, s=1, glow=True, inner=True):
    w,h=36*s,54*s
    if glow:
        for r in range(5,0,-1):
            c=tuple(int(a*(.35+.13*(5-r))+P[i]*0) for i,a in enumerate(AMB))
        d.ellipse([x-w*1.3,y-h*.3,x+w*1.3,y+h*1.3],fill=(120,90,40))
    d.rectangle([x-w/2,y,x+w/2,y+h],fill=AMB2,outline=K,width=3)
    d.polygon([(x-w*.6,y),(x+w*.6,y),(x,y-h*.3)],fill=K); d.line([x,y-h*.3,x,y-h*.8],fill=K,width=3)
    d.rectangle([x-w*.6,y+h,x+w*.6,y+h+6*s],fill=K)
    if inner: fig(d,"mother",(x)/W,(y+h-4*s)/H,.4*s,AMB)

def light_arrow(d, side):
    if side=="C": return
    x0 = 30 if side=="L" else W-30; sgn = 1 if side=="L" else -1
    for i in range(3):
        d.line([x0,20+i*14,x0+sgn*50,40+i*14],fill=AMB,width=3)
    d.text((x0-6 if side=="L" else x0-30,4),"KEY",fill=AMB)

def persp(d, vx, vy, col=M, n=7):
    for i in range(n+1):
        d.line([vx,vy,i*W/n,H],fill=col,width=1)
        d.line([vx,vy,0 if i<n/2 else W,i*H/n],fill=col,width=1)

def horizon(d,y): d.line([0,y,W,y],fill=D,width=2)

def buildings(d, y, col, seed=1, hmin=40, hmax=140, chim=False, windows=None):
    import random; r=random.Random(seed); x=0
    while x<W:
        bw=r.randint(40,90); bh=r.randint(hmin,hmax)
        d.rectangle([x,y-bh,x+bw,y],fill=col)
        if chim and r.random()<.5:
            d.rectangle([x+bw*.6,y-bh-40,x+bw*.6+10,y-bh],fill=col)
            cx=x+bw*.6+5
            for k in range(4): d.ellipse([cx+k*14-8-k*3,y-bh-52-k*16,cx+k*14+8+k*3,y-bh-40-k*12],fill=(165,165,168))
        if windows:
            for wy in range(int(y-bh+10),int(y-10),22):
                for wx in range(x+8,x+bw-10,16):
                    if r.random()<.6: d.rectangle([wx,wy,wx+6,wy+9],fill=windows)
        x+=bw+r.randint(0,8)

# ---------- compositions ----------
def draw(shot):
    im=Image.new("RGB",(W,H),L); d=ImageDraw.Draw(im); c=shot["comp"]; figs=shot["figs"]
    if c=="lantern_ecu":
        d.rectangle([0,0,W,H],fill=D); d.ellipse([60,-40,580,420],fill=(120,90,40))
        d.rectangle([200,20,440,340],fill=AMB2,outline=K,width=8)
        fig(d,"mother",.5,.95,2.4,AMB); d.ellipse([255,150,295,190],fill=AMB); d.ellipse([345,150,385,190],fill=AMB)
        d.rectangle([20,250,170,355],outline=L,width=2); d.text((28,256),"pull-back end frame:",fill=P)
        horizon(d,300) if False else None
        for i,xx in enumerate((40,80,120,150)): fig(d,"rich",xx/W,.97,.35,M)
    elif c in("aerial_gold","aerial_lower","aerial_dark"):
        sky = D if c!="aerial_dark" else K
        d.rectangle([0,0,W,H],fill=sky)
        d.polygon([(0,230),(W,200),(W,250),(0,290)],fill=M)  # river
        if c=="aerial_gold":
            buildings(d,220,K,3,60,170,windows=AMB); 
            for x in range(0,W,40): d.line([x,0,x-30,H],fill=M)
            d.rectangle([250,300,330,330],fill=K); d.ellipse([255,320,275,340],fill=D); d.ellipse([305,320,325,340],fill=D)
        elif c=="aerial_lower":
            buildings(d,215,(105,105,110),5,30,90,windows=None)
            buildings(d,H,K,6,40,90,chim=True)
            d.line([380,40,480,40],fill=AMB,width=3); d.polygon([(480,32),(495,40),(480,48)],fill=AMB)
        else:
            buildings(d,220,K,3,60,170,windows=(60,60,60))
            for x in range(0,300,60): d.rectangle([x,100,x+50,220],fill=(30,30,30))
            d.polygon([(0,250),(W,215),(W,232),(0,268)],fill=K)  # bridge
            for i in range(14): fig(d,"worker",(40+i*42)/W,(258-i*2.6)/H,.18,AMB)
    elif c in("street","street_return","market","sign","crowd","upper","lantern_row","officer","smash","lantern_street","wall_race"):
        upper = shot["set"].startswith("Upper") or c=="wall_race"
        vy=150; d.rectangle([0,0,W,vy],fill=(M if not upper else D))
        buildings(d,vy+20,(D if not upper else K),hash(shot["id"])%9,50,140,chim=not upper,
                  windows=AMB if upper and c not in("wall_race",) else None)
        d.rectangle([0,vy+20,W,H],fill=(L if not upper else M)); persp(d,W*.5,vy,(150,150,155),9)
        if c=="market":
            for x in (60,200,440,560): d.polygon([(x-50,170),(x+50,170),(x+40,150),(x-40,150)],fill=D); d.rectangle([x-45,170,x+45,200],fill=M,outline=K)
        if c=="sign":
            d.rectangle([330,40,620,110],fill=K); d.rectangle([336,46,614,104],outline=AMB,width=3)
            d.text((350,58),"SHADOWS PURCHASED",fill=AMB2); d.text((350,80),"IMMEDIATE PAYMENT",fill=AMB2)
            d.rectangle([520,110,600,330],fill=K)
        if c in("lantern_street","officer","smash"):
            d.rectangle([340,60,600,320],fill=D); d.rectangle([360,180,580,300],fill=AMB2 if c!="smash" else K)
            d.line([270,0,270,90],fill=K,width=5); lantern(d,270,90,1.4, inner=c!="smash")
            if c=="smash":
                for a in range(0,360,30): d.line([270,130,270+90*math.cos(math.radians(a)),130+90*math.sin(math.radians(a))],fill=K,width=2)
                fig(d,"mother",.62,.35,.8,AMB)
        if c=="lantern_row":
            for i,x in enumerate((80,200,320,440,560)): d.line([x,0,x,70],fill=K,width=3); lantern(d,x+(4 if i%2 else -4),70,1)
        if c=="officer":
            d.polygon([(480,340),(560,340),(330,40),(170,60)],fill=(55,55,60))
        if c=="wall_race":
            d.rectangle([0,0,W,vy+20],fill=D); buildings(d,vy+20,K,2,80,150,windows=(45,45,48))
            for i in range(9): fig(d,"worker",(30+i*70)/W,(130+(i%3)*12)/H,.45,AMB)
            d.rectangle([150,160,250,170],fill=K); d.rectangle([400,160,500,170],fill=K)
        if c=="street_return":
            for (k,x,gy,s) in figs: d.polygon([(x*W-10,gy*H),(x*W+10,gy*H),(x*W+70*s,gy*H+18),(x*W+50*s,gy*H+22)],fill=AMB)
        if c=="upper":
            for i in range(40): x=(i*53)%W; y=20+(i*37)%110; d.ellipse([x,y,x+7,y+9],fill=AMB2)
        for p in shot["props"]:
            if p=="carriage": d.rectangle([420,210,560,280],fill=K); d.ellipse([430,265,465,300],fill=D); d.ellipse([515,265,550,300],fill=D)
            if p=="shelter": d.polygon([(110,200),(250,200),(240,180),(120,180)],fill=K); d.line([120,200,120,310],fill=K,width=4); d.line([240,200,240,310],fill=K,width=4)
            if p=="cart": d.polygon([(470,280),(600,260),(610,300),(480,310)],fill=D); d.ellipse([480,295,510,325],outline=K,width=4)
            if p=="crate": d.rectangle([240,280,310,330],fill=(150,110,60),outline=K,width=3); d.line([240,280,310,330],fill=K,width=2)
    elif c in("window","counter"):
        d.rectangle([0,0,W,H],fill=D)
        if c=="window":
            d.rectangle([300,30,620,300],fill=AMB2,outline=K,width=8); d.line([460,30,460,300],fill=K,width=5)
            for x in (340,400,500,560): d.ellipse([x-24,230,x+24,270],fill=(190,140,70))
        else:
            d.rectangle([0,0,W,H*.55],fill=M); d.rectangle([0,H*.62,W,H],fill=K)
            for x in range(60,W,80): d.ellipse([x-25,70,x+25,105],fill=(190,140,70))
        horizon(d,H*.62)
    elif c in("machine_room","interior","machine","extraction"):
        d.rectangle([0,0,W,H],fill=D); persp(d,W*.5,H*.45,(90,90,95),9); d.rectangle([0,H*.75,W,H],fill=(60,60,65))
        if c=="machine_room":
            for x in (90,320,550):
                d.polygon([(x-20,0),(x+20,0),(x+80,300),(x-80,300)],fill=(110,95,70)); d.ellipse([x-25,40,x+25,80],fill=AMB)
                d.rectangle([x-30,250,x+30,300],fill=K)
        if c in("machine","extraction"):
            d.polygon([(260,0),(380,0),(400,110),(240,110)],fill=K)
            for r in (70,95): d.ellipse([320-r,110-r*.3,320+r,110+r*.3],outline=AMB,width=4)
            d.polygon([(260,120),(380,120),(470,330),(170,330)],fill=(150,120,70))
            d.rectangle([150,280,200,330],fill=K)  # chair under
        if c=="extraction":
            d.rectangle([420,0,W,250],fill=(85,85,90)); fig(d,"mother",.8,.68,1.7,(20,20,20))
            for i in range(5): d.line([560,120,520-i*15,60+i*20],fill=AMB,width=3)
            d.rectangle([440,180,520,300],outline=P,width=3); fig(d,"mother",.75,.8,.6,AMB)
    elif c in("apartment","wall_shadows","closeup","door_shadow","door_open","embrace"):
        d.rectangle([0,0,W,H],fill=D); d.rectangle([0,H*.78,W,H],fill=K)
        d.rectangle([60,40,580,H*.78],fill=(150,140,120))  # candle-lit wall
        if c in("apartment","wall_shadows"):
            d.rectangle([200,220,440,240],fill=K); d.rectangle([220,240,230,280],fill=K); d.rectangle([410,240,420,280],fill=K)
            d.rectangle([316,195,324,220],fill=P); d.ellipse([313,180,327,197],fill=AMB)
            d.ellipse([200,120,440,300],outline=AMB,width=2)
            d.ellipse([520,250,550,270],fill=M); d.line([535,40,535,250],fill=(120,120,170),width=1)
        if c=="wall_shadows":
            fig(d,"child",.72,.75,2.2,(70,60,50))
        if c=="closeup":
            d.rectangle([0,0,W,H],fill=K); d.ellipse([210,40,430,280],fill=M); d.polygon([(120,H),(520,H),(470,220),(170,220)],fill=D)
            d.ellipse([260,130,300,150],fill=K); d.ellipse([340,130,380,150],fill=K); d.line([200,240,440,240],fill=L,width=3)
            figs=[]
        if c in("door_shadow","door_open"):
            dc = AMB2 if c=="door_open" else K
            d.rectangle([420,60,540,H*.78],fill=dc,outline=K,width=4)
            d.ellipse([90,240,180,280],fill=AMB)  # fire
            if c=="door_shadow": d.polygon([(420,H*.79),(540,H*.79),(200,H*.86),(140,H*.84)],fill=AMB)
            else: d.polygon([(420,H*.78),(540,H*.78),(640,H),(320,H)],fill=(200,170,110))
        if c=="embrace":
            fig(d,"mother",.48,.78,2,(55,45,35)); fig(d,"child",.56,.78,2.2,(55,45,35))
            d.rectangle([0,0,90,H],fill=K); d.text((470,320),"> CUT TO BLACK: VEYR",fill=AMB2)
    elif c in("hands","hands_glass"):
        d.rectangle([0,0,W,H],fill=K if c=="hands" else D)
        if c=="hands":
            d.polygon([(140,H),(420,H),(460,240),(220,200)],fill=M)
            for i in range(6): d.ellipse([280+i*18,200-i*6,312+i*18,216-i*6],fill=P,outline=K)
            d.polygon([(640,0),(400,0),(380,140),(640,120)],fill=D)
        else:
            d.rectangle([340,0,360,H],fill=AMB2); d.rectangle([360,0,W,H],fill=(160,120,50))
            d.ellipse([230,100,340,240],fill=M); d.ellipse([360,100,470,240],fill=AMB)
            fig(d,"rich",.1,1,1.3,K)
    elif c=="floor":
        d.rectangle([0,0,W,H],fill=(80,80,85)); d.ellipse([250,20,390,80],fill=AMB)
        for x in range(0,W,60): d.line([x,0,x,H],fill=(95,95,100))
        d.ellipse([200,140,260,200],fill=K); d.ellipse([380,140,440,200],fill=K)
        d.polygon([(230,200),(260,210),(290,330),(220,340)],fill=(30,30,30))
        d.text((370,250),"(no shadow)",fill=L); d.text((150,320),"child shadow",fill=L)
    if c not in("closeup","embrace"):
        for (k,x,gy,s) in figs: fig(d,k,x,gy,s)
    light_arrow(d, shot["light"])
    d.rectangle([0,0,W-1,H-1],outline=K,width=3)
    return im

# ---------- PDF ----------
def wrap(c, text, x, y, width, font, size, lead):
    words=text.split(); line=""
    for w in words:
        t=(line+" "+w).strip()
        if c.stringWidth(t,font,size)>width: c.drawString(x,y,line); y-=lead; line=w
        else: line=t
    if line: c.drawString(x,y,line); y-=lead
    return y

def build(out):
    PW,PH=landscape(A4); c=canvas.Canvas(out,pagesize=(PW,PH)); c.setTitle("VEYR - The Shadow Market storyboard v1")
    total=sum(s["seconds"] for s in SHOTS)
    # cover
    c.setFillColor(HexColor("#18181b")); c.rect(0,0,PW,PH,fill=1)
    c.setFillColor(HexColor("#f0a528")); c.setFont("Helvetica-Bold",54); c.drawCentredString(PW/2,PH*.62,"VEYR")
    c.setFillColor(HexColor("#e8e8e4")); c.setFont("Helvetica",22); c.drawCentredString(PW/2,PH*.53,"THE SHADOW MARKET")
    c.setFont("Helvetica",12); c.drawCentredString(PW/2,PH*.44,f"Storyboard v1  |  {len(SHOTS)} shots  |  {total//60}:{total%60:02d} runtime")
    c.drawCentredString(PW/2,PH*.40,"Value sketches: greyscale + amber = shadow energy / lantern light. Amber strokes top corner = key light direction.")
    c.showPage()
    # timing summary
    c.setFont("Helvetica-Bold",20); c.drawString(40,PH-50,"Per-scene timing")
    names={1:"Gold City / Lower City",2:"Market & Bakery",3:"The Shadow Market",4:"Apartment",5:"Upper City",6:"The Uprising",7:"Return"}
    y=PH-90; t=0; c.setFont("Helvetica",12)
    for sc in range(1,8):
        ss=[s for s in SHOTS if s["scene"]==sc]; dur=sum(s["seconds"] for s in ss)
        sets=sorted({s["set"] for s in ss})
        c.drawString(40,y,f"S{sc}  {names[sc]}"); c.drawString(260,y,f"{t//60}:{t%60:02d}-{(t+dur)//60}:{(t+dur)%60:02d}")
        c.drawString(360,y,f"{dur:>3d} s  {len(ss)} shots"); c.setFillColor(HexColor("#555555")); c.drawString(470,y,", ".join(sets)[:70]); c.setFillColor(HexColor("#000000"))
        c.setFillColor(HexColor("#f0a528")); c.rect(40,y-10,dur*3.5,5,fill=1,stroke=0); c.setFillColor(HexColor("#000000"))
        y-=36; t+=dur
    c.setFont("Helvetica-Bold",12); c.drawString(40,y,f"TOTAL  {len(SHOTS)} shots  {total} s")
    y-=30; c.setFont("Helvetica-Bold",12); c.drawString(40,y,"Sets to build:"); c.setFont("Helvetica",11)
    for st in sorted({s["set"] for s in SHOTS}):
        y-=15; c.drawString(60,y,f"- {st}  ({sum(1 for s in SHOTS if s['set']==st)} shots)")
    c.showPage()
    # panels 3x2
    mx,gx=30,18; pw=(PW-2*mx-2*gx)/3; ph=pw*9/16; rowh=(PH-60)/2
    for i in range(0,len(SHOTS),6):
        c.setFont("Helvetica-Bold",10); c.drawString(mx,PH-22,"VEYR - THE SHADOW MARKET  |  storyboard v1"); c.drawRightString(PW-mx,PH-22,f"page {i//6+3}")
        for j,s in enumerate(SHOTS[i:i+6]):
            col,row=j%3,j//3; x=mx+col*(pw+gx); ytop=PH-35-row*rowh
            buf=io.BytesIO(); draw(s).save(buf,"PNG"); buf.seek(0)
            c.drawImage(ImageReader(buf),x,ytop-ph,pw,ph)
            y=ytop-ph-12; c.setFont("Helvetica-Bold",10); c.setFillColor(HexColor("#b36b00"))
            c.drawString(x,y,f"{s['id']}  S{s['scene']}  {s['seconds']}s"); c.setFillColor(HexColor("#000000"))
            c.setFont("Helvetica",7.5); c.drawRightString(x+pw,y,s["set"])
            y-=10; c.setFont("Helvetica-Oblique",7.5); c.drawString(x,y,f"{s['framing']} | {s['lens']} | {s['move']}")
            y-=10; c.setFont("Helvetica",7.5); y=wrap(c,s["action"],x,y,pw,"Helvetica",7.5,9)
            if s["dialogue"]: c.setFont("Helvetica-Bold",7.5); y=wrap(c,"DLG: "+s["dialogue"],x,y,pw,"Helvetica-Bold",7.5,9)
            c.setFont("Helvetica",7); c.setFillColor(HexColor("#555555"))
            if s["sfx"]: y=wrap(c,"SFX: "+s["sfx"],x,y,pw,"Helvetica",7,8.5)
            if s["fx"]: y=wrap(c,"FX: "+s["fx"],x,y,pw,"Helvetica",7,8.5)
            c.setFillColor(HexColor("#000000"))
        c.showPage()
    c.save()

if __name__=="__main__":
    out=os.path.join(ROOT,"review","storyboard_v1.pdf"); build(out); print(out)
