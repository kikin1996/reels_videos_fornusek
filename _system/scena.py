"""Kreslene b-rolly, pozadi karet a kryci prechody v ruznych stylech (vola reel.py, styly a palety jsou ve vzhledy.py).
Scena se kresli jednou, vzhled urcuje Kr.tvar(): plna / papir / neon / sklo / blok. Barvy jsou role: bg bg2 akc druha text naakc."""
import math,zlib
import numpy as np,skia
W,H=1080,1920
TXT=None  # _txt z reel.py
cl=lambda x:max(0.,min(1.,x)); out=lambda x:1-(1-cl(x))**4
io=lambda x:(lambda v:v*v*(3-2*v))(cl(x))
def pop(x): x=cl(x); return 1+2.70158*(x-1)**3+1.70158*(x-1)**2
def rgb(h): h=h[-6:]; return [int(h[i:i+2],16) for i in(0,2,4)]
def mix(a,b,k): return '#'+''.join(f'{round(x+(y-x)*k):02x}' for x,y in zip(rgb(a),rgb(b)))
def svit(h): return sum(v*k for v,k in zip(rgb(h),(.299,.587,.114)))/255
def col(h,a=1.): return skia.ColorSetARGB(int(255*cl(a)),*rgb(h))
def path(p,z=True):
    q=skia.Path(); q.moveTo(*p[0]); [q.lineTo(*x) for x in p[1:]]
    if z: q.close()
    return q
def obd(x,y,w,h,r=0): q=skia.Path(); q.addRRect(skia.RRect.MakeRectXY(skia.Rect(x-w/2,y-h/2,x+w/2,y+h/2),r,r)); return q
def kruh(x,y,r): q=skia.Path(); q.addCircle(x,y,r); return q
def trhany(x0,y0,x1,y1,seed=1,a=9,krok=26):
    """obdelnik s natrzenymi okraji"""
    g=np.random.default_rng(seed); p=[]
    for (ax,ay),(bx,by) in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
        n=max(2,int(math.hypot(bx-ax,by-ay)/krok)); d=g.uniform(-a,a,n)
        for i in range(n): k=i/n; p.append((ax+(bx-ax)*k+(d[i] if ax==bx else 0),ay+(by-ay)*k+(d[i] if ay==by else 0)))
    return path(p)
def blur(p,s): p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,s)); return p
class Kr:
    def __init__(s,c,st,B,pismo='inter'): s.c,s.st,s.B,s.pismo=c,st,B,pismo
    def b(s,r): return s.B.get(r,r)
    def tvar(s,q,role,hloubka=1.):
        c=s.c; h=s.b(role); F=lambda a=1.,k=h:skia.Paint(AntiAlias=True,Color=col(k,a)); S=lambda w,k,a=1.:skia.Paint(AntiAlias=True,Color=col(k,a),Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeJoin=skia.Paint.kRound_Join,StrokeCap=skia.Paint.kRound_Cap)
        if s.st=='papir':
            c.save(); c.translate(6*hloubka,13*hloubka); c.drawPath(q,blur(F(.42,'#000000'),11*hloubka)); c.restore()
            c.drawPath(q,S(17*hloubka,'#fbf7ee')); c.drawPath(q,F())
        elif s.st=='neon':
            c.drawPath(q,F(.94,mix(s.B['bg'],h,.12))); c.drawPath(q,blur(S(20,h,.5),14)); c.drawPath(q,S(7,h)); c.drawPath(q,S(2.5,mix(h,'#ffffff',.75)))
        elif s.st=='sklo':
            r=q.getBounds(); c.save(); c.translate(0,18*hloubka); c.drawPath(q,blur(F(.3,'#000000'),22*hloubka)); c.restore()
            c.drawPath(q,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(r.left(),r.top()),(r.right(),r.bottom())],[col(mix(h,'#ffffff',.45),.96),col(h,.9),col(mix(h,s.B['bg'],.35),.92)],[0,.5,1])))
            c.drawPath(q,S(2.5,'#ffffff',.6))
        elif s.st=='blok':
            c.save(); c.translate(13*hloubka,13*hloubka); c.drawPath(q,F(1,'#0b0b0b')); c.drawPath(q,S(9,'#0b0b0b')); c.restore(); c.drawPath(q,F()); c.drawPath(q,S(9,'#0b0b0b'))
        else: c.drawPath(q,F())
    def cara(s,q,role,w=12,k=1.,carky=None):
        """cara, ktera se kresli (k = 0-1)"""
        if k<=.002: return
        h=s.b(role); P=lambda w,kk,a=1.:skia.Paint(AntiAlias=True,Color=col(kk,a),Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeJoin=skia.Paint.kRound_Join,StrokeCap=skia.Paint.kRound_Cap)
        L=([P(w+12,'#0b0b0b')] if s.st=='blok' else [blur(P(w*2.4,h,.5),w*1.1)] if s.st=='neon' else [P(w+12,'#fbf7ee')] if s.st=='papir' else [])+[P(w,h)]
        if carky: L=L[-1:]
        for p in L:
            e=skia.DashPathEffect.Make([carky,carky*.8],0) if carky else None; tr=skia.TrimPathEffect.Make(0,k) if k<1 else None
            if tr and e: p.setPathEffect(skia.PathEffect.MakeCompose(e,tr))
            elif tr or e: p.setPathEffect(tr or e)
            s.c.drawPath(q,p)
    def text(s,x,y,vel,role,t,zar='s',vaha='bold',a=1.): TXT(s.c,t,x,y,vel,vaha,col(s.b(role),a),zar,s.pismo)
    def na(s,x,y,m=1.,r=0.):
        s.c.save(); s.c.translate(x,y); s.c.rotate(r); s.c.scale(max(.001,m),max(.001,m)); return s
    def __enter__(s): return s
    def __exit__(s,*a): s.c.restore()
# ---------- sceny: u = cas od zacatku, d = delka; stred (0,0), kresba zhruba +-420
def dum(k,u,d):
    u*=max(1,1.5/max(.6,d-.2))
    for i,(x,y,m) in enumerate(((-330,-330,1.),(310,-250,.75))):  # mraky
        with k.na(x+u*26*(1-2*i),y,m*pop((u-.1*i)/.4)): q=kruh(-55,10,44); [q.addPath(z) for z in(kruh(0,-14,62),kruh(62,12,42),obd(3,30,200,48,24))]; q.setFillType(skia.PathFillType.kWinding); k.tvar(skia.Simplify(q) or q,'druha',.7)
    with k.na(0,330,pop(u/.35)): k.tvar(obd(0,20,820,44,22),'bg2',.6)
    with k.na(0,310,1,0):
        k.c.scale(1,max(.001,pop((u-.08)/.38))); k.tvar(obd(0,-180,500,360,8),'list')
    with k.na(0,-50-(1-out((u-.28)/.3))*420,1,0):
        if u>.28: k.tvar(obd(150,-120,62,150,4),'druha'); k.tvar(path([(-330,10),(0,-250),(330,10)]),'akc')
    with k.na(0,310,pop((u-.5)/.3)): k.tvar(obd(0,-105,120,210,10),'akc'); k.tvar(kruh(34,-100,9),'naakc',.2)
    for i,x in enumerate((-160,160)):
        with k.na(x,160,pop((u-.58-.08*i)/.3)): k.tvar(obd(0,0,100,100,8),'druha',.6); k.cara(path([(0,-44),(0,44)],False),'text',6); k.cara(path([(-44,0),(44,0)],False),'text',6)
def kalendar(k,u,d):
    n=min(30,max(1,math.ceil(30*io((u-.15)/max(.6,min(1.5,d-.7)))))); f=(30*io((u-.15)/max(.6,min(1.5,d-.7))))%1 if n<30 else 1
    with k.na(0,20,pop(u/.4),-3*math.sin(u*2)):
        for i in(2,1): k.tvar(obd(i*13,i*15+20,600,620,34),'bg2',.5)
        k.tvar(obd(0,20,600,620,34),'list'); k.c.save(); k.c.clipPath(obd(0,20,600,620,34),True); k.c.drawRect(skia.Rect(-300,-290,300,-130),skia.Paint(AntiAlias=True,Color=col(k.b('akc')))); k.c.restore()
        for x in(-160,160): k.tvar(obd(x,-300,30,100,15),'druha',.5)
        k.text(0,-180,74,'naakc','ROK'); tm='#ffffff' if k.st=='neon' else '#14161c'
        k.text(0,205,330,tm,str(n),vaha='black')
        if f<.9 and n<30:  # odletajici list
            k.c.save(); k.c.translate(0,-120); k.c.scale(1,1-f); k.c.drawRect(skia.Rect(-300,0,300,450),skia.Paint(AntiAlias=True,Color=col(mix(k.b('list') if k.st!='neon' else k.b('bg2'),'#000000',.12),.9*(1-f)))); k.c.restore()
def mince(k,x,y,r,z='Kč',m=1.):
    with k.na(x,y,m): k.tvar(kruh(0,0,r),'akc'); k.cara(kruh(0,0,r*.76),'naakc',max(3,r*.05)) if k.st not in('neon','papir','blok') else None; k.text(0,r*.27,r*.72,'naakc' if k.st!='neon' else 'text',z,vaha='black')
def splatky(k,u,d):
    """sloupec dluhu se po kazde mimoradne splatce zkrati"""
    n=4; kr=min(.34,(d-.5)/n); hot=sum(out((u-.42-i*kr)/.22) for i in range(n)); v=640-105*hot
    with k.na(150,340,1): k.c.scale(pop(u/.3),pop(u/.35)); k.tvar(obd(0,-v/2,290,v,20),'druha'); k.text(0,-v/2+18,52,'#14161c' if svit(k.b('druha'))>.55 else '#ffffff','DLUH',vaha='black') if k.st!='neon' else k.text(0,-v/2+18,52,'text','DLUH',vaha='black')
    k.cara(path([(-430,352),(430,352)],False),'text',10,out(u/.4))
    for i in range(n):
        q=(u-.16-i*kr)/.27
        if q<=0: continue
        y=270-i*62; mince(k,-230+(12 if i%2 else -8),y-(1-io(q))*760,118)
    if hot>.2: k.cara(path([(375,-280),(375,-280+105*hot+60)],False),'akc',16); k.cara(path([(330,-262+105*hot),(375,-212+105*hot),(420,-262+105*hot)],False),'akc',16)
def graf(k,u,d):
    """bez cisel: bezne splaceni a splaceni s mimoradnymi splatkami (schematicky)"""
    u=u*max(1,1.75/max(.8,d-.35))  # v kratke scene se nakresli rychleji
    k.cara(path([(-390,-360),(-390,330),(420,330)],False),'text',11,out(u/.4)); a=skia.Path(); a.moveTo(-385,-290); a.cubicTo(-40,-260,240,-60,400,322); b=skia.Path(); b.moveTo(-385,-290); b.cubicTo(-210,-250,-60,-20,90,322)
    k.cara(a,'druha',13,io((u-.15)/.8),26); v=io((u-.5)/.9); k.cara(b,'akc',22,v)
    if v>.01:
        p,_=skia.PathMeasure(b,False).getPosTan(skia.PathMeasure(b,False).getLength()*v); k.tvar(kruh(p.x(),p.y(),27),'akc')
    k.text(405,392,42,'text','čas','p','semibold',cl(u/.3)); k.text(-372,-388,42,'text','dluh','l','semibold',cl(u/.3)); k.text(300,-150,44,'druha','běžně','s','bold',cl((u-.6)/.3)); k.text(-165,215,48,'akc','dřív','s','black',cl((u-1.1)/.3))
def uroky(k,u,d):
    """velke procento se zmensuje, kousky odletuji"""
    z=io((u-.35)/max(.4,d-.7)); 
    for i in range(7):
        q=(u-.35-i*.09)/.75
        if 0<q<1: an=-2.8+i*.42; mince(k,math.cos(an)*(250+420*q),math.sin(an)*(200+260*q)+620*q*q,48,'Kč',1-q*.5)
    with k.na(0,0,pop(u/.35)*(1-.42*z),-14*z):
        k.tvar(kruh(0,0,330),'akc'); t='naakc' if k.st!='neon' else 'text'; k.cara(path([(120,-150),(-120,150)],False),t,44) if k.st not in('papir','blok') else k.text(0,150,430,t,'%',vaha='black')
        if k.st not in('papir','blok'): k.cara(kruh(-125,-105,52),t,36); k.cara(kruh(125,105,52),t,36)
def smlouva(k,u,d):
    dr='druha' if abs(svit(k.b('druha'))-svit(k.b('list')))>.12 or k.st in('neon','blok') else 'akc'
    with k.na(0,10,pop(u/.38),-4+2*u/d):
        k.tvar(path([(-290,-400),(170,-400),(290,-280),(290,410),(-290,410)]),'list'); ink='#ffffff' if k.st=='neon' else '#1a1d25'
        k.tvar(path([(170,-400),(290,-280),(170,-280)]),dr,.3); k.text(-230,-270,54,ink,'SMLOUVA','l','black')
        P=lambda a:skia.Paint(AntiAlias=True,Color=col(ink,a))
        for i in range(6): w=(440,470,390,460,300,420)[i]*out((u-.2-.07*i)/.3); w>2 and k.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230,-195+i*62,-230+w,-177+i*62),9,9),P(.32))
        k.c.drawRect(skia.Rect(-230,330,230,334),P(.5)); s=skia.Path(); s.moveTo(-190,300); s.cubicTo(-150,190,-110,200,-120,300); s.cubicTo(-60,180,-40,230,-30,300); s.cubicTo(20,220,60,250,70,296); s.cubicTo(110,250,150,290,200,262)
        po=skia.Paint(AntiAlias=True,Color=col(k.b('akc') if svit(k.b('akc'))<.7 or k.st=='neon' else k.b('druha') if svit(k.b('druha'))<.7 else '#2456d6'),Style=skia.Paint.kStroke_Style,StrokeWidth=11,StrokeCap=skia.Paint.kRound_Cap); v=io((u-d+.95)/.6)
        if v>.01: po.setPathEffect(skia.TrimPathEffect.Make(0,v)) if v<1 else None; k.c.drawPath(s,po)
    q=cl((u-.35)/max(.5,d-1.2)); x=-150+330*io(q)+60*math.sin(q*9); y=-190+350*q
    if u>.3:
        with k.na(x,y,pop((u-.3)/.3)*(1-io((u-d+.9)/.25)),0): k.cara(path([(88,88),(190,190)],False),dr,42); r=kruh(0,0,125); k.c.drawPath(r,skia.Paint(AntiAlias=True,Color=col('#ffffff',.28))); k.cara(r,'akc',24)
def telefon(k,u,d):
    with k.na(0,10,pop(u/.4),5*math.sin(u*2.2)):
        k.tvar(obd(0,0,460,830,64),'text'); k.c.drawPath(obd(0,0,404,770,42),skia.Paint(AntiAlias=True,Color=col(k.b('bg')))); k.c.drawPath(obd(0,-355,120,26,13),skia.Paint(AntiAlias=True,Color=col(k.b('text'),.5)))
        for i,(y,w,s,r) in enumerate(((-210,270,-1,'bg2'),(-80,300,1,'akc'),(60,220,-1,'bg2'))):
            with k.na(s*(187-w/2),y,pop((u-.3-.28*i)/.3)):
                k.c.drawPath(obd(0,0,w,92,40),skia.Paint(AntiAlias=True,Color=col(k.b(r) if r=='akc' else mix(k.b('bg'),k.b('text'),.2))))
                if i==2: [k.c.drawCircle(-44+44*j,0+9*math.sin(u*9-j),12,skia.Paint(AntiAlias=True,Color=col(k.b('text')))) for j in range(3)]
                else: k.c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-w/2+38,-9,w/2-(60 if i else 90),9),9,9),skia.Paint(AntiAlias=True,Color=col(k.b('naakc' if i else 'text'),.75)))
SCENY=dict(dum=dum,kalendar=kalendar,splatky=splatky,graf=graf,uroky=uroky,smlouva=smlouva,telefon=telefon)
# ---------- pozadi
def _platno(e):
    """nehybna cast pozadi, kresli se jednou"""
    st,B=e['kresba'],e['barvy']; s=skia.Surface(W+160,H+160); c=s.getCanvas(); c.translate(80,80); R=skia.Rect(-80,-80,W+80,H+80); F=lambda h,a=1.:skia.Paint(AntiAlias=True,Color=col(h,a)); bg=B['bg']
    if st=='papir':
        c.drawRect(R,F(bg)); g=np.random.default_rng(5); import cv2
        z=cv2.resize(g.normal(0,1,(260,160)).astype(np.float32),(W+160,H+160),interpolation=cv2.INTER_CUBIC)*9+g.normal(0,9,(H+160,W+160)).astype(np.float32); v=np.clip(128+z,0,255).astype(np.uint8)
        c.drawImage(skia.Image.fromarray(np.ascontiguousarray(np.dstack([v,v,v,np.full_like(v,255)]))),-80,-80,skia.SamplingOptions(),skia.Paint(BlendMode=skia.BlendMode.kOverlay,Alphaf=.75))
        for y in range(0,34):
            for x in range(0,26): r=15*max(0,1-math.hypot(x*44/W-1,y*44/H*1.5-.1)/.85); r>1 and c.drawCircle(x*44+(22 if y%2 else 0),y*44,r,F(B['akc'],.5))
        q=trhany(-120,1330,W+120,H+140,3,17,30); c.drawPath(q,blur(F('#000000',.35),16)); c.save(); c.translate(0,-13); c.drawPath(q,F('#fbf7ee')); c.restore(); c.drawPath(q,F(B['bg2']))
    elif st=='neon':
        c.drawRect(R,skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,H)],[col(mix(bg,'#000000',.45)),col(bg),col(mix(bg,B['akc'],.3))],[0,.62,1])))
        p=skia.Paint(AntiAlias=True,Color=col(B['druha'],.36),Style=skia.Paint.kStroke_Style,StrokeWidth=3); hz=1290
        for i in range(-14,15): c.drawLine(W/2+i*46,hz,W/2+i*330,H+80,p)
        c.drawRect(skia.Rect(-80,hz-2,W+80,hz+3),blur(F(B['akc'],.9),7)); c.drawRect(skia.Rect(-80,hz-1,W+80,hz+1),F('#ffffff',.8))
    elif st=='sklo':
        c.drawRect(R,skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(W,H)],[col(mix(bg,B['bg2'],.7)),col(bg),col(mix(bg,'#000000',.25 if svit(bg)<.5 else .08))])))
    elif st=='blok':
        c.drawRect(R,F(bg)); n=22
        for i in range(n): a=2*math.pi*i/n; b=a+math.pi/n; c.drawPath(path([(W/2,H*.47),(W/2+2200*math.cos(a),H*.47+2200*math.sin(a)),(W/2+2200*math.cos(b),H*.47+2200*math.sin(b))]),F(B['bg2']))
    else: c.drawRect(R,skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,H)],[col(B['bg2']),col(bg)])))
    return s.makeImageSnapshot()
def pozadi(c,e,t):
    if '_bg' not in e: e['_bg']=_platno(e)
    c.drawImage(e['_bg'],-80,-80); st,B=e['kresba'],e['barvy']; u=t-e['od']
    if st=='neon':
        for i in range(6): y=1290+((i+u*1.2)%6/6)**2.4*720; c.drawRect(skia.Rect(-80,y,W+80,y+3),skia.Paint(Color=col(B['druha'],.36)))
    elif st=='sklo':
        for x,y,r,h in((200+60*u,420,430,'akc'),(930-50*u,1350,520,'druha')): c.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((x,y),r,[col(B[h],.42),col(B[h],0)])))
        p=skia.Paint(AntiAlias=True,Color=col(B['akc'],.4),Style=skia.Paint.kStroke_Style,StrokeWidth=2); [c.drawCircle(W/2,H*.44,430+i*95+14*u,p) for i in range(3)]
    elif st=='plna':
        c.drawCircle(W/2,H*.45,470+30*u,skia.Paint(AntiAlias=True,Color=col(B['text'],.07))); c.drawCircle(W/2,H*.45,690+45*u,skia.Paint(AntiAlias=True,Color=col(B['text'],.045)))
def kresli(c,e,t):
    """scena na karte"""
    u=t-e['od']
    if e['kresba']=='papir': u=math.floor(u*12+1e-6)/12  # koláž: trhany pohyb jako stop-motion
    c.save(); c.translate(W/2,e.get('scena_y',830)); m=e.get('scena_m',1.); c.scale(m,m); SCENY[e['scena']](Kr(c,e['kresba'],e['barvy'],e.get('pismo','inter')),max(0,u),max(.8,e['do']-e['od'])); c.restore()
# ---------- podklad textu na postave
def podklad(c,e,w,V,op):
    q=e['podklad']; px=V*q.get('okraj',.28); r=skia.Rect(-w/2-px,-V*q.get('nad',.98),w/2+px,V*q.get('pod',.34)); F=lambda h,a=1.:skia.Paint(AntiAlias=True,Color=col(h,a*op)); s=zlib.crc32(e['text'].encode())%997
    if q['typ']=='papir':
        z=trhany(r.left(),r.top(),r.right(),r.bottom(),s,V*.045,V*.2); c.save(); c.translate(4,9); c.drawPath(z,blur(F('#000000',.5),10)); c.restore(); c.drawPath(z,F(q['barva']))
    elif q['typ']=='blok': c.drawRect(r.makeOffset(V*.1,V*.1),F('#0b0b0b')); c.drawRect(r,F(q['barva'])); c.drawRect(r,skia.Paint(AntiAlias=True,Color=col('#0b0b0b',op),Style=skia.Paint.kStroke_Style,StrokeWidth=V*.07))
    else: c.drawRRect(skia.RRect.MakeRectXY(r,V*.24,V*.24),F(q['barva'],q.get('kryti',1)))
# ---------- kryci prechody: uprostred zakryji cely obraz, pod nimi se strihne
def zakryt(c,e,t):
    p=(t-e['od'])/(e['do']-e['od']); B=e['barvy']; A=[B['akc'],B['druha'],B['bg']]; F=lambda h,a=1.:skia.Paint(AntiAlias=True,Color=col(h,a)); d=e['druh']
    if not 0<=p<=1: return
    if d=='pruhy':
        n=7; h=(H+160)/n
        for k,hh in enumerate((A[1],A[0])):
            for i in range(n): q=cl((p-.05*k-.025*abs(i-3))/.8); x=(-1+io(q/.5))*(W+200) if q<.5 else io((q-.5)/.5)*(W+200); x=x if i%2 else -x; c.drawRect(skia.Rect(-100+x,-80+i*h-1,W+100+x,-80+(i+1)*h+1),F(hh))
    elif d=='papir':
        for k,hh in enumerate((A[1],'#fbf7ee',A[0])):
            q=cl((p-.045*k)/.91); y=(1-io(q/.5))*(H+330) if q<.5 else -io((q-.5)/.5)*(H+330); z=trhany(-60,y-130,W+60,y+H+130,11+k,24,34); c.drawPath(z,blur(F('#000000',.4),18)); c.drawPath(z,F(hh))
    elif d=='kruh':
        R=1180
        for k,hh in enumerate((A[1],A[0])):
            a=io((p-.04*k)/.46)*R; b=io((p-.54+.04*k)/.46)*R
            if a>b: q=kruh(W/2,H*.45,a*1.05+1); q.addCircle(W/2,H*.45,b) if b>1 else None; q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q,F(hh))
    elif d=='bloky':
        n,m=5,9; w,h=(W+160)/n,(H+160)/m
        for i in range(n):
            for j in range(m):
                z=(i+j)/(n+m-2)*.22; a=io((p-z)/.24); b=io((p-.54-z)/.24); s=a-b
                if s>.01: x,y=-80+(i+.5)*w,-80+(j+.5)*h; c.drawRect(skia.Rect(x-w*s/2-1,y-h*s/2-1,x+w*s/2+1,y+h*s/2+1),F(A[0] if (i+j)%3 else A[1]))
    else:  # svetlo
        s=math.sin(math.pi*p)**1.1; x=-300+(W+600)*p; c.drawRect(skia.Rect(-80,-80,W+80,H+80),F('#ffffff',cl((s-.55)/.4)))
        for dx,r,h in((0,1250,A[0]),(260,800,A[1])): c.drawCircle(x-dx,H*.4+dx,r,skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kPlus,Shader=skia.GradientShader.MakeRadial((x-dx,H*.4+dx),r,[col('#ffffff',s*.95),col(h,s*.7),col(h,0)],[0,.3,1])))
