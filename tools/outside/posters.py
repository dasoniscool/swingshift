# The boards of Snowline as pictures: mountains worked out as a landscape and photographed, our own words on them. python tools/outside/posters.py  -> public/snow/posters.webp (2048 x 2048)
import numpy as np, sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from surfmaps import nz, S, N; from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.dirname(os.path.abspath(__file__))+'/../../public/snow/posters.webp'; F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/'+('bahnschrift.ttf' if b else 'georgiab.ttf'), s)
CELLS = [(0,0,1000,1000),(1024,0,2024,536),(1024,544,2024,1080),(0,1024,1000,1560),(1024,1088,2024,1624)]
def land(seed): # sharp ridges, softer valleys
    h = 0; a = 1.; w = 1.
    for o in range(7): n = 1-np.abs(nz(seed+o,2**o*1.5,2**o*4,1.2))/2.2; n = np.clip(n,0,1)**2; h = h+n*a*w; w = np.clip(n*1.5,0,1); a *= .42
    return (h-h.min())/(h.max()-h.min())
def view(H, w, h, cam=(500,0), up=.62, hor=.42, rel=210., fov=.9, sun=(-.6,.55,-.35), night=0., sky=((.16,.32,.58),(.80,.84,.86)), far=900, warm=(1.,.93,.80), tilt=0.): # look over it from cam towards +y
    z = np.linspace(26,far,1100)**1.0; c = (np.arange(w)/w-.5)*fov; X = cam[0]+z[:,None]*c[None]; Y = cam[1]+z[:,None]+0*X
    def at(A): i = np.floor(X).astype(int); j = np.floor(Y).astype(int); u = X-i; v = Y-j; return (A[j%N,i%N]*(1-u)+A[j%N,(i+1)%N]*u)*(1-v)+(A[(j+1)%N,i%N]*(1-u)+A[(j+1)%N,(i+1)%N]*u)*v
    env = np.clip((z-60)/260,0,1)[:,None]**1.2; hh = at(H)*rel*.80*(.16+.84*env); hc = rel*.86*up; sy = hor*h+(hc-hh)/z[:,None]*w/fov*1.0; gx = np.gradient(hh,axis=1)/np.maximum(z[:,None]*fov/w,.05); gz = np.gradient(hh,axis=0)/(z[1]-z[0]); n = np.stack([-gx,np.ones_like(gx),-gz],-1); n /= np.linalg.norm(n,axis=-1,keepdims=True); L = np.array(sun)/np.linalg.norm(sun); lit = np.clip((n*L).sum(-1),0,1); steep = n[...,1]
    rough = at(nz(777,30,400,.7)); snow = S(.24,.44,steep+rough*.05); tree = S(.36,.30,hh/rel+rough*.03)*S(.38,.52,steep)*S(-.4,.4,at(nz(778,4,120,.9))); col = np.array([.30,.29,.29])*(1+.25*rough[...,None])*(1-snow[...,None])+np.array([.93,.95,.98])*snow[...,None]; col = col*(1-tree[...,None])+np.array([.075,.115,.085])*(1+.5*rough[...,None])*tree[...,None]; W_ = np.array(warm); amb = np.array([.30,.38,.52]); c3 = col*(lit[...,None]*W_*1.05+amb*(.55+.45*steep[...,None])); k = 1-np.exp(-z/far*.95)[:,None,None]; hz = np.array(sky[1]); c3 = c3*(1-k*.75)+hz*k*.75
    if night: c3 = c3*np.array([.30,.40,.62])
    rows = np.arange(h); v = np.clip(rows/(hor*h),0,1)[:,None,None]; im = np.array(sky[0])*(1-v)+np.array(sky[1])*v; im = np.repeat(im,w,1); ci = nz(12,2,60,1.5,ax=.5)[:h,:w]; im = im+(S(.2,1.9,ci)*.22*(.15 if night else 1))[...,None]; run = np.minimum.accumulate(sy,0)
    for x in range(w): i = np.searchsorted(-run[:,x], -rows, side='left'); ok = i < len(z); im[rows[ok],x] = c3[i[ok],x]
    return np.clip(im,0,1.2)
def pic(a, grain=.018): r = np.random.default_rng(1); a = np.clip(a,0,None); a = np.clip(a*.95,0,1)**.86; a = a+(r.standard_normal(a.shape[:2])*grain)[...,None]; return Image.fromarray((np.clip(a,0,1)*255).astype('u1'))
def text(d, xy, t, s, col, anchor='ls', b=True, sp=0): 
    f = F(s,b)
    if not sp: d.text(xy, t, font=f, fill=col, anchor=anchor); return
    x = xy[0]
    for ch in t: d.text((x,xy[1]), ch, font=f, fill=col, anchor='ls'); x += d.textlength(ch,font=f)+sp
def cabin(d, x, y, s, col=(150,38,28)): # a cable car on its rope
    d.line((x-s*.0,y-s*1.0,x,y-s*.45), fill=(24,26,30), width=max(2,int(s*.05))); d.rounded_rectangle((x-s*.75,y-s*.45,x+s*.75,y+s*.45), s*.16, fill=col); d.rectangle((x-s*.66,y-s*.30,x+s*.66,y+s*.05), fill=(38,52,62)); [d.rectangle((x+s*q-s*.025,y-s*.32,x+s*q+s*.025,y+s*.07), fill=col) for q in (-.33,0,.33)]; d.rectangle((x-s*.75,y+s*.16,x+s*.75,y+s*.22), fill=(228,224,212)); d.rounded_rectangle((x-s*.25,y-s*1.08,x+s*.25,y-s*.95), s*.05, fill=(24,26,30))
def wear(im, seed): # years outside: faded, dirty towards the bottom, creases of the paper sheets
    a = np.asarray(im).astype('f4')/255; h, w = a.shape[:2]; n = nz(seed,2,60,1.2)[:h,:w]; r = np.maximum(0,nz(seed+1,3,90,.8,ay=12)[:h,:w]); a = a*.90+.055; a *= (1-.07*np.clip(n,-1,2)-.12*S(.8,2.4,r))[...,None]; y = np.linspace(0,1,h)[:,None,None]; a *= 1-.18*S(.80,1.,y)
    for q in (1/3,2/3): x = int(w*q); a[:,x:x+2] *= .80; a[:,x+2:x+4] *= 1.08
    a[h//2:h//2+2] *= .84; sc = S(2.5,2.8,nz(seed+2,8,300,.9)[:h,:w])[...,None]; a = a*(1-sc)+np.array([.62,.60,.56])*sc; return Image.fromarray((np.clip(a,0,1)*255).astype('u1'))
A = Image.new('RGB',(2048,2048),(60,60,60)); HA, HB = land(201), land(231); put = lambda i, im, s: A.paste(wear(im,s), CELLS[i][:2])
im = pic(view(HA,1000,1000,(300,120),.66,.44,240.)); d = ImageDraw.Draw(im); d.line((0,250,1000,400), fill=(30,32,36), width=4); cabin(d,610,430,88); d.rectangle((0,850,1000,1000), fill=(28,44,54)); text(d,(48,948),'SNOWLINE',92,(238,234,222),sp=9); text(d,(955,915),'CABLE CAR',32,(214,150,60),'rs'); text(d,(955,955),'2 840 m',32,(238,234,222),'rs'); put(0,im,301)
im = pic(view(HB,1000,536,(620,300),.60,.40,190.,1.25,sky=((.02,.035,.08),(.10,.14,.24)),night=1.),.012); a = np.asarray(im).astype('f4'); g = np.random.default_rng(4); 
for _ in range(240): x, y = int(g.random()*1000), int(g.random()**1.5*170); a[y,x] = np.maximum(a[y,x], 120+g.random()*130)
for x, y, r_ in ((640,455,120),(745,415,90),(835,382,70),(905,355,50)): yy, xx = np.mgrid[0:536,0:1000]; q = np.exp(-((xx-x)**2+((yy-y)*1.7)**2)/(r_*r_)); a = a*(1+q[...,None]*np.array([2.2,1.7,.8]))+q[...,None]*np.array([70,52,26])
im = Image.fromarray(np.clip(a,0,255).astype('u1')); d = ImageDraw.Draw(im); [(d.line((x,y,x,y-r_*.62), fill=(20,22,28), width=4), d.ellipse((x-r_*.07,y-r_*.70,x+r_*.07,y-r_*.56), fill=(255,238,196))) for x, y, r_ in ((640,455,120),(745,415,90),(835,382,70),(905,355,50))]; text(d,(44,392),'NIGHT',128,(240,232,210)); text(d,(44,492),'SKIING',108,(222,160,66)); text(d,(470,496),'every Friday, until the lamps go out',26,(222,218,205),b=False); put(1,im,311)
im = pic(view(HA,1000,536,(860,430),.72,.36,200.,1.15,sun=(.8,.35,-.2),sky=((.24,.30,.50),(.92,.66,.48)),warm=(1.15,.78,.52))); d = ImageDraw.Draw(im); d.line((0,96,1000,20), fill=(30,30,34), width=3); cabin(d,300,160,62,(46,84,96)); g_ = Image.new('L',(1,536)); g_.putdata([int(max(0,(y-250)/286)**.8*205) for y in range(536)]); im.paste((40,34,44),(0,0),g_.resize((1000,536))); d = ImageDraw.Draw(im); text(d,(40,440),'FIRST CABIN',74,(250,240,222)); text(d,(40,506),'leaves at 7:40',44,(250,240,222),b=False); text(d,(960,506),'SNOWLINE',40,(250,240,222),'rs'); put(2,im,321)
im = pic(view(HB,1000,536,(120,640),.64,.42,200.,1.1)); d = ImageDraw.Draw(im); d.polygon(((0,0),(470,0),(330,536),(0,536)), fill=(126,46,34)); d.polygon(((470,0),(500,0),(360,536),(330,536)), fill=(226,220,204)); [text(d,(38,130+i*104),t,88,(236,230,214)) for i, t in enumerate(('RENT','WAX','REPAIR'))]; text(d,(40,440),'The ski shop,',34,(222,170,90),b=False); text(d,(40,484),'across the square',34,(222,170,90),b=False); put(3,im,331)
im = pic(view(HA,1000,536,(420,40),1.12,.13,230.,1.05,far=760)); d = ImageDraw.Draw(im); rng = np.random.default_rng(6)
def run(x0, y0, x1, y1, col, no): # a run down the hill
    t = np.linspace(0,1,40); x = x0+(x1-x0)*t+np.sin(t*9+no)*34*(.3+t)*np.sin(np.pi*t)**.5; y = y0+(y1-y0)*t; p = [*zip(x,y)]; d.line(p, fill=(244,244,240), width=11, joint='curve'); d.line(p, fill=col, width=6, joint='curve'); m = p[22]; d.ellipse((m[0]-13,m[1]-13,m[0]+13,m[1]+13), fill=col, outline=(244,244,240), width=2); text(d,m,str(no),18,(255,255,255),'mm')
RD, BL, BK, GR = (176,40,32), (34,78,140), (26,26,30), (40,110,66); [run(*q) for q in ((520,150,430,470,RD,1),(520,150,610,465,BL,2),(250,190,300,455,BK,3),(250,190,170,440,BL,4),(790,175,760,460,GR,5),(790,175,880,440,RD,6))]
for (x0,y0),(x1,y1) in (((470,480),(520,140)),((225,460),(250,180)),((820,470),(790,165))): d.line((x0,y0,x1,y1), fill=(20,20,24), width=3); [d.rectangle((x-5,y-5,x+5,y+5), fill=(20,20,24)) for x, y in ((x0,y0),(x1,y1),((x0+x1)/2,(y0+y1)/2))]
d.rectangle((0,0,1000,62), fill=(28,44,54)); text(d,(24,46),'SNOWLINE',42,(238,234,222),sp=4); text(d,(976,43),'6 runs   3 lifts   2 840 m',26,(222,170,90),'rs'); d.rectangle((0,496,1000,536), fill=(28,44,54)); x = 24
for c, t in ((GR,'learn'),(BL,'easy'),(RD,'steep'),(BK,'very steep')): d.ellipse((x,506,x+20,526), fill=c, outline=(238,234,222), width=2); text(d,(x+30,524),t,22,(238,234,222)); x += 130
text(d,(976,524),'You are here: the square',22,(238,234,222),'rs'); put(4,im,341)
A.save(OUT, quality=80, method=5); print(os.path.getsize(OUT)//1024,'KB'); os.environ.get('LOOK') and A.resize((1200,1200)).save(os.environ['LOOK']+'/posters.jpg')
