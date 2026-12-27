# The painted things of the desert map: walls of hieroglyphs, figures, ceilings of stars, rugs, cloth, signs.   python tools/outside/dsigns.py   -> public/desert/signs.webp + labels/_dsigns.json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops; import numpy as np, json, random, math, os; HERE = os.path.dirname(os.path.abspath(__file__)); F = 'C:/Windows/Fonts/seguihis.ttf'; W, H = 4096, 3072; A = Image.new('RGB', (W, H), (214,184,140)); R = random.Random(4); POS = {}
RED, BLUE, GREEN, GOLD, WHITE, BLACK, SKIN, SKINF = (176,62,40), (44,104,150), (58,128,92), (232,172,58), (244,232,206), (40,32,34), (166,84,52), (222,170,106)
G = lambda s: [c for c in s]
BIRDS = G('𓅃𓅆𓅓𓅐𓅞𓅱𓆀𓅂𓄿𓅡𓅭𓅮'); BEASTS = G('𓃒𓃠𓃭𓃰𓃵𓃱𓃾𓄂𓃥𓆌𓆏𓆈𓆊𓆣𓆤𓆓𓆙𓆛𓆟'); PLANT = G('𓆭𓇋𓆼𓇅𓇗𓇛𓆰𓆸𓇓𓇉'); SKY = G('𓇯𓇳𓇶𓇼𓇹𓇿𓈉𓈅𓈇𓈖𓈗'); HOUSE = G('𓉐𓉔𓉗𓉠𓉻𓊁𓊃𓉴𓊖𓊝𓊞'); THING = G('𓋴𓋹𓋾𓋿𓌀𓌂𓌳𓎛𓎟𓎡𓎼𓏏𓊵𓊽𓋔𓋑𓋞𓌻𓍝𓍯𓍿𓎆𓏇𓎺𓐍𓏠𓂀𓂋𓂓𓂝𓃀𓁹𓁶'); FOLK = G('𓀀𓀁𓀃𓀉𓀎𓀔𓀗𓀙𓀛𓀠𓀥𓀭𓁐𓁈𓁗')
GODS = G('𓁟𓁢𓁣𓁤𓁥𓁦𓁧𓁨𓁩𓁪𓁫𓁬𓁰𓁱𓁲𓁴'); ALL = BIRDS*3+BEASTS*2+PLANT*2+SKY*3+HOUSE*2+THING*3+FOLK
def parts(free): # connected parts of a mask: the smallest number spreads along rows and columns
    lab = np.where(free, np.arange(1, free.size+1).reshape(free.shape), 0)
    def run(L):
        f = L.ravel(); edge = np.flatnonzero(np.concatenate([[True], ((f[1:] > 0) != (f[:-1] > 0)) | (np.arange(1,f.size)%L.shape[1] == 0)])); return np.repeat(np.minimum.reduceat(f, edge), np.diff(np.append(edge, f.size))).reshape(L.shape)
    while True:
        n = run(run(lab).T.copy()).T
        if (n == lab).all(): return lab
        lab = n
def glyph(c, h, line, fills, lw=0): # one sign: dark outline, the closed parts filled with paint
    f = ImageFont.truetype(F, int(h)); b = f.getbbox(c); w, hh = b[2]-b[0]+16, b[3]-b[1]+16; m = Image.new('L', (max(w,20), max(hh,20)), 0); ImageDraw.Draw(m).text((8-b[0], 8-b[1]), c, font=f, fill=255, stroke_width=lw); big = h > 200; k = 3 if big else 1; q = m.resize((max(1,m.width//k), max(1,m.height//k)), Image.BOX).point(lambda v: 255 if v > 80 else 0)
    if big: q = q.filter(ImageFilter.MaxFilter(5)); y1 = q.height-8//k-2; ImageDraw.Draw(q).line((10//k,y1,q.width-10//k,y1), fill=255, width=2)
    L_ = parts(np.array(q) == 0); out = {L_[0,0], L_[-1,-1], L_[0,-1], L_[-1,0], 0}; Z = np.zeros((*L_.shape,4),'u1'); ids, cnt = np.unique(L_, return_counts=True); n = 0
    for i, z in sorted(zip(ids.tolist(), cnt.tolist()), key=lambda e: -e[1]):
        if i in out: continue
        g_ = L_ == i; 
        if big: g_ = np.array(Image.fromarray((g_*255).astype('u1')).filter(ImageFilter.MaxFilter(7))) > 0
        Z[g_ & (Z[...,3] == 0)] = (*fills[n%len(fills)],255); n += 1
    o = Image.fromarray(Z).resize(m.size, Image.NEAREST); L = Image.new('RGBA', m.size, (*line,0)); L.putalpha(m); return Image.alpha_composite(o, L)
def stone(w, h, c=(222,192,146), v=16): # plastered limestone
    n = sum(np.array(Image.fromarray((np.random.RandomState(w+h+k).rand(h//k+2, w//k+2)*255).astype('u1')).resize((w, h), Image.BICUBIC), 'f4')/255*g for k, g in ((64,.5),(16,.3),(4,.2))); return Image.fromarray(np.clip(np.array(c)[None,None]+(n[...,None]-.5)*v*2, 0, 255).astype('u1'))
def place(name, im, x, y): A.paste(im, (x, y)); e = 3; POS[name] = [round((x+e)/W,5), round(1-(y+im.height-e)/H,5), round((x+im.width-e)/W,5), round(1-(y+e)/H,5), round(im.width/im.height,4)]
def band(d, x, y, w, h, cols): # block border
    n = max(1, round(w/(h*1.5))); [d.rectangle((x+w*i/n+2, y+2, x+w*(i+1)/n-3, y+h-2), fill=cols[i%len(cols)]) for i in range(n)]; d.line((x,y,x+w,y),fill=BLACK,width=4); d.line((x,y+h,x+w,y+h),fill=BLACK,width=4)
def kheker(d, x, y, w, h, n): # bundles of reeds along the top
    for i in range(n): c = x+w*(i+.5)/n; r = w/n*.42; d.polygon([(c-r*.8,y+h),(c-r*.35,y+h*.55),(c-r*.95,y+h*.08),(c+r*.95,y+h*.08),(c+r*.35,y+h*.55),(c+r*.8,y+h)], fill=(BLUE,GREEN,RED)[i%3], outline=BLACK); d.ellipse((c-r*.5,y+h*.42,c+r*.5,y+h*.66), fill=GOLD, outline=BLACK, width=3); d.line((c-r*.5,y+h*.84,c+r*.5,y+h*.84), fill=WHITE, width=5)
def columns(w, h, cols, bg=(228,200,154), top=True, ink=(70,44,30)): # a wall of writing
    im = stone(w, h, bg).convert('RGBA'); d = ImageDraw.Draw(im); y0 = 26
    if top: band(d, 0, 10, w, 26, (BLUE,GOLD,RED,GOLD,GREEN,GOLD)); y0 = 52
    cw = (w-20)/cols; [d.line((10+cw*i, y0, 10+cw*i, h-46), fill=(92,60,40,255), width=5) for i in range(cols+1)]
    for i in range(cols):
        y = y0+12
        while y < h-70:
            two = R.random() < .4; hh = cw*(.44 if two else R.uniform(.62,.86)); 
            for k in range(2 if two else 1):
                c = R.choice(ALL); g = glyph(c, hh*1.15, ink, R.sample([RED,BLUE,GREEN,GOLD,WHITE,SKIN], 4)); mw = cw*(.44 if two else .86); s = min(mw/g.width, hh/g.height, 1.3); g = g.resize((max(4,int(g.width*s)), max(4,int(g.height*s))), Image.LANCZOS); X = 10+cw*i+(cw*(.27+.46*k) if two else cw/2)-g.width/2; im.alpha_composite(g, (int(max(0,X)), int(y+(hh-g.height)/2)))
            y += hh+cw*.10
            if y > h-70-cw*.5: break
    band(d, 0, h-38, w, 26, (GREEN,GOLD,BLUE,GOLD,RED,GOLD)); return im.convert('RGB')
def scene(w, h, n, folk, bg=(236,212,168), rows=1): # rows: more than one line of figures
    if rows > 1: a = scene(w, h//2, n, folk, bg); b = scene(w, h-h//2, n, folk[::-1], bg).crop((0,100,w,h-h//2)); im = Image.new('RGB',(w,h)); b = b.resize((w,h-h//2)); im.paste(a,(0,0)); im.paste(b,(0,h//2)); return im
    return scene1(w, h, n, folk, bg)
def scene1(w, h, n, folk, bg): # big figures with writing above
    im = stone(w, h, bg).convert('RGBA'); d = ImageDraw.Draw(im); kheker(d, 0, 6, w, 88, max(4,w//58)); band(d, 0, 100, w, 24, (BLUE,GOLD,RED,GOLD,GREEN,GOLD)); fh = h*(.66 if h > 500 else .46)
    for i in range(n):
        c = folk[i%len(folk)]; g = glyph(c, fh*1.05, (58,34,26), [(SKIN,SKINF,GREEN,SKIN)[i%4],WHITE,GOLD,(BLUE,RED,GREEN)[i%3],WHITE,RED,GOLD,BLUE], 2); s = min(w/n*.96/g.width, fh/g.height); g = g.resize((int(g.width*s), int(g.height*s)), Image.LANCZOS); x = w*(i+.5)/n-g.width/2; im.alpha_composite(g, (int(max(0,x)), int(h-60-g.height)))
        for k in range(3):
            y = 138+k*0; q = glyph(R.choice(ALL), 74, (70,44,30), [RED,BLUE,GREEN,GOLD]); q.thumbnail((78,78)); im.alpha_composite(q, (int(min(w-80,max(0,w*(i+.5)/n-120+k*84))), y))
    d.rectangle((0,h-56,w,h-50), fill=BLACK); band(d, 0, h-44, w, 34, (RED,GOLD,BLUE,GOLD)); return im.convert('RGB')
def wings(w, h, bg=(222,192,146)): # the winged sun
    im = stone(w, h, bg); d = ImageDraw.Draw(im); cx, cy = w/2, h*.52
    for s in (-1,1):
        for row, (r0, r1, n, cs) in enumerate(((.16,.98,15,(BLUE,GREEN)),(.14,.70,12,(GOLD,RED)),(.12,.42,9,(GREEN,BLUE)))):
            for i in range(n): t = i/(n-1); a = .52*t-.10; L = w*.5*(r1-.25*t*(r1-.3)); p = lambda r, da: (cx+s*r*math.cos(a+da), cy-h*.16+r*math.sin(a+da)*.62); e = .035; d.polygon([p(w*.03,0), p(L,-e), p(L*1.015,0), p(L,e)], fill=cs[i%2], outline=BLACK)
    d.ellipse((cx-h*.26,cy-h*.30,cx+h*.26,cy+h*.22), fill=RED, outline=BLACK, width=6); d.ellipse((cx-h*.19,cy-h*.23,cx+h*.19,cy+h*.15), fill=(210,88,48)); 
    for s in (-1,1): pts = [(cx+s*h*(.27+.05*math.sin(k*.9)), cy+h*.05+k*h*.045) for k in range(8)]; d.line(pts, fill=GOLD, width=18); d.line(pts, fill=BLACK, width=3); d.ellipse((pts[-1][0]-14,pts[-1][1]-16,pts[-1][0]+14,pts[-1][1]+10), fill=GOLD, outline=BLACK, width=3)
    return im
def stars(w, h, n): # ceiling of the tombs
    im = stone(w, h, (30,52,104), 9); d = ImageDraw.Draw(im); s = w/n
    for j in range(int(h/s)):
        for i in range(n): c = (s*(i+.5+(j%2)*.5)%w, s*(j+.5)); r = s*.36; d.polygon([(c[0]+math.sin(k*PI_)*(r if k%2 == 0 else r*.30), c[1]-math.cos(k*PI_)*(r if k%2 == 0 else r*.30)) for k in range(10)], fill=(238,190,84)); d.ellipse((c[0]-r*.16,c[1]-r*.16,c[0]+r*.16,c[1]+r*.16), fill=RED)
    return im
PI_ = math.pi/5
def rug(w, h, a, b, c, e, seed): # woven carpet
    r = random.Random(seed); im = Image.new('RGB', (w, h), a); d = ImageDraw.Draw(im); q = w//32
    def frame(m, col, mot, k): 
        d.rectangle((m,m,w-m,h-m), outline=col, width=k); n = int((w-2*m)/(k*1.4)); step = (w-2*m)/n; M = int((h-2*m)/step)
        for i in range(n): x = m+step*(i+.5); [d.polygon([(x-k*.32,y),(x,y-k*.32),(x+k*.32,y),(x,y+k*.32)], fill=mot) for y in (m+k/2, h-m-k/2)]
        for i in range(M): y = m+step*(i+.5); [d.polygon([(x-k*.32,y),(x,y-k*.32),(x+k*.32,y),(x,y+k*.32)], fill=mot) for x in (m+k/2, w-m-k/2)]
    frame(8, b, c, q); frame(8+q+8, e, a, q*2); frame(8+q*3+16, b, e, q)
    m = 8+q*4+30; cx = w/2; n = 3; hh = (h-2*m)/n
    for i in range(n):
        cy = m+hh*(i+.5)
        for k, col in ((1.,b),(.80,a),(.66,e),(.46,c),(.28,a),(.14,b)):
            X, Y = (w/2-m)*k*.94, hh*.47*k; st = 7; pts = []
            for s in range(st): t = s/st; pts += [(cx+X*(1-t), cy+Y*t), (cx+X*(1-t), cy+Y*(t+1/st))]
            pts += [(cx-(x-cx), y) for x, y in pts[::-1]]; pts += [(x, cy-(y-cy)) for x, y in pts[::-1]]; d.polygon(pts, fill=col)
        for sx in (-1,1):
            for sy in (-1,1): X, Y = cx+sx*(w/2-m-q*1.2), cy+sy*(hh/2-q*1.3); d.polygon([(X-q,Y),(X,Y-q),(X+q,Y),(X,Y+q)], fill=c); d.polygon([(X-q*.45,Y),(X,Y-q*.45),(X+q*.45,Y),(X,Y+q*.45)], fill=e)
    n_ = np.array(im,'f4'); y, x = np.mgrid[0:h,0:w]; n_ *= (.90+.10*((x//3+y//3)%2))[...,None]*(.94+.06*np.sin(y*.9))[...,None]; return Image.fromarray(np.clip(n_,0,255).astype('u1'))
def cloth(w, h, cs): # striped stuff for awnings and tents
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im); x = 0
    while x < w:
        for c, k in cs: d.rectangle((x,0,x+k,h), fill=c); x += k
    n_ = np.array(im,'f4'); y, x = np.mgrid[0:h,0:w]; return Image.fromarray(np.clip(n_*(.93+.07*((x//2+y//2)%2))[...,None],0,255).astype('u1'))
def board(w, h, draw, bg=(150,98,54)): im = stone(w, h, bg, 20); d = ImageDraw.Draw(im); d.rectangle((8,8,w-9,h-9), outline=(88,52,28), width=10); draw(d); return im
def mapboard(w, h): # the expedition's map
    im = stone(w, h, (232,214,170), 12); d = ImageDraw.Draw(im); 
    for k in range(9): y = h*(.14+.09*k); d.line([(x, y+18*math.sin(x*.011+k*.9)+9*math.sin(x*.031+k*2)) for x in range(20, w-20, 8)], fill=(196,164,112), width=3)
    d.line([(w*.88+30*math.sin(y*.012), y) for y in range(20, h-20, 8)], fill=(86,142,176), width=16)
    for x, y, r in ((.24,.40,.11),(.42,.28,.07),(.52,.24,.045)): X, Y, q = w*x, h*y, w*r; d.polygon([(X-q,Y+q*.6),(X+q,Y+q*.6),(X,Y-q*.8)], fill=(222,180,112), outline=(92,62,40)); d.polygon([(X+q*.2,Y+q*.6),(X+q,Y+q*.6),(X,Y-q*.8)], fill=(186,140,82), outline=(92,62,40))
    pts = [(w*.12,h*.84),(w*.26,h*.74),(w*.36,h*.80),(w*.48,h*.62),(w*.62,h*.66),(w*.70,h*.52)]; [d.line([(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t), (a[0]+(b[0]-a[0])*(t+.09), a[1]+(b[1]-a[1])*(t+.09))], fill=RED, width=9) for a, b in zip(pts, pts[1:]) for t in (0,.2,.4,.6,.8)]; X, Y = pts[-1]; [d.line((X-26*s, Y-26, X+26*s, Y+26), fill=RED, width=13) for s in (-1,1)]
    X, Y, r = w*.80, h*.80, w*.07; d.ellipse((X-r,Y-r,X+r,Y+r), outline=(92,62,40), width=5); [d.polygon([(X+math.cos(a)*r*1.1,Y+math.sin(a)*r*1.1),(X+math.cos(a+.8)*r*.25,Y+math.sin(a+.8)*r*.25),(X+math.cos(a-.8)*r*.25,Y+math.sin(a-.8)*r*.25)], fill=(92,62,40)) for a in (0,math.pi/2,math.pi,math.pi*1.5)]; d.rectangle((6,6,w-7,h-7), outline=(120,84,52), width=8); return im
np.random.seed(1); y = 0
place('hierA', columns(640,1024,5), 0, 0); place('hierB', columns(640,1024,6,(216,186,140)), 648, 0); place('hierC', columns(480,1024,3,(232,206,160)), 1296, 0); place('hierD', columns(320,1024,2,(224,196,150)), 1784, 0)
place('sceneA', scene(1280,768,5,G('𓁟𓁢𓁦𓁥𓁣')), 2112, 0); place('sceneB', scene(696,768,3,G('𓁨𓁧𓁩')), 3400, 0)
place('sceneC', scene(1280,768,6,G('𓀛𓀙𓀎𓀉𓁈𓀠'),(228,198,150),2), 0, 1032); place('beasts', scene(1000,768,5,G('𓃰𓃒𓃭𓃵𓃱'),(238,216,172),2), 1288, 1032)
place('godA', scene(520,1024,1,G('𓁢')), 2112, 776); place('godB', scene(520,1024,1,G('𓁥')), 2640, 776); place('godC', scene(520,1024,1,G('𓁟')), 3168, 776); place('stars', stars(400,1000,5), 3696, 776)
place('wings', wings(1280,384), 0, 1808); place('frieze', (lambda im: (kheker(ImageDraw.Draw(im),0,8,800,120,16), band(ImageDraw.Draw(im),0,136,800,30,(BLUE,GOLD,RED,GOLD)), im)[-1])(stone(800,176)), 1288, 1808)
def cart(): im = stone(384,768,(226,196,150)); d = ImageDraw.Draw(im); d.rounded_rectangle((60,40,324,690), 130, fill=(240,214,150), outline=BLACK, width=16); d.rectangle((40,696,344,722), fill=GOLD, outline=BLACK, width=5); im = im.convert('RGBA'); [im.alpha_composite((lambda g: (g.thumbnail((190,160)), g)[1])(glyph(c, 190, (70,44,30), [RED,BLUE,GOLD,GREEN])), (100, 90+k*146)) for k, c in enumerate('𓇳𓆣𓋹𓅓')]; return im.convert('RGB')
place('cartouche', cart(), 2112, 1808)
place('rug1', rug(512,768,(150,36,34),(232,196,132),(34,62,96),(214,120,52),1), 0, 2200); place('rug2', rug(512,768,(32,62,98),(236,206,150),(176,52,40),(214,160,66),2), 520, 2200); place('rug3', rug(512,768,(196,140,70),(70,34,30),(240,222,180),(150,50,38),3), 1040, 2200); place('rug4', rug(512,768,(44,92,82),(240,214,160),(196,72,44),(226,168,72),4), 1560, 2200)
place('map', mapboard(768,560), 2504, 1808); C1 = cloth(384,512,((BLACK,34),((222,200,160),22),(RED,12),((222,200,160),22))); place('tentK', C1, 3280, 1808); place('clothA', cloth(384,512,(((206,74,46),40),((242,224,186),40))), 3672, 1808)
place('clothB', cloth(384,512,(((38,96,128),30),((242,224,186),18),((232,172,58),8),((242,224,186),18))), 2112, 2584); place('clothC', cloth(384,512,(((214,146,48),44),((130,46,36),10),((242,224,186),20),((130,46,36),10))), 2504, 2400)
place('sPot', board(384,384,lambda d: (d.polygon([(150,96),(234,96),(224,130),(292,200),(270,292),(114,292),(92,200),(160,130)], fill=(210,112,62), outline=(60,30,20)), d.rectangle((140,78,244,98), fill=(210,112,62), outline=(60,30,20)), d.line((98,196,286,196), fill=WHITE, width=10))), 2896, 2400)
place('sFish', board(384,384,lambda d: (d.ellipse((70,130,270,254), fill=(84,150,172), outline=(30,40,60), width=6), d.polygon([(254,192),(322,124),(322,260)], fill=(84,150,172), outline=(30,40,60)), d.ellipse((104,168,128,192), fill=WHITE, outline=BLACK, width=5))), 3288, 2400)
place('sBread', board(384,384,lambda d: [d.ellipse((74+i*46,120+i*34,220+i*46,214+i*34), fill=(224,164,88), outline=(96,56,26), width=6) for i in (0,1,2)]), 3680, 2400)
os.makedirs(HERE+'/../../public/desert', exist_ok=True); A.save(HERE+'/../../public/desert/signs.webp', quality=84, method=5); json.dump(POS, open(HERE+'/labels/_dsigns.json','w')); print(len(POS), os.path.getsize(HERE+'/../../public/desert/signs.webp')//1024, 'KB')
