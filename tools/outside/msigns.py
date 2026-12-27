# Every picture of the Wowmart map: packets, signs, screens, posters.   python tools/outside/msigns.py [sheet]  -> public/mart/signs.webp + labels/_msigns.json, and labels/m_*.png for the props
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops; import numpy as np, json, random, math, os, sys; from mpacks import PACK
HERE = os.path.dirname(os.path.abspath(__file__)); FD = 'C:/Windows/Fonts/'; W = H = 4096; A = Image.new('RGB', (W, H), (128,128,128)); POS = {}; R = random.Random(8); _f = {}
BLUE, NAVY, YEL, WHITE, INK = '#0b5fd0', '#0a2f78', '#ffc21a', '#ffffff', '#16181d'
def font(n, s): return _f.setdefault((n, int(s)), ImageFont.truetype(FD+n, int(max(6,s))))
HV, IMP, BD, CO, BH = 'seguibl.ttf', 'impact.ttf', 'segoeuib.ttf', 'comicbd.ttf', 'bahnschrift.ttf'
def rgb(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))
def mix(a, b, t): a, b = rgb(a), rgb(b); return '#%02x%02x%02x' % tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def grad(w, h, a, b, ang=0.): y, x = np.mgrid[0:h,0:w]; t = np.clip((y/h)*(1-ang)+(x/w)*ang,0,1)[...,None]; return Image.fromarray((np.array(rgb(a))*(1-t)+np.array(rgb(b))*t).astype('u1'))
def text(im, t, x, y, s, c, f=HV, mw=None, st=None, sw=0, rot=0, sh=None, a='mm'): # one line, squeezed to mw
    fo = font(f, s); b = fo.getbbox(t, stroke_width=int(sw)); w, h = b[2]-b[0]+8, b[3]-b[1]+8; L = Image.new('RGBA', (max(1,int(w)), max(1,int(h))), (0,0,0,0)); d = ImageDraw.Draw(L); d.text((4-b[0], 4-b[1]), t, font=fo, fill=c, stroke_width=int(sw), stroke_fill=st)
    if mw and w > mw: L = L.resize((max(1,int(mw)), max(1,int(h*max(mw/w, .72)))), Image.LANCZOS)
    if rot: L = L.rotate(rot, expand=True, resample=Image.BICUBIC)
    X = x-(0 if a[0] == 'l' else L.width if a[0] == 'r' else L.width/2); Y = y-L.height/2
    if sh: S = Image.new('RGBA', L.size, sh); S.putalpha(L.getchannel('A').point(lambda v: int(v*.55))); im.paste(S, (int(X+s*.05), int(Y+s*.07)), S)
    im.paste(L, (int(X), int(Y)), L); return L.width
def emoji(t, s, dark=0): # a picture, trimmed
    f = font('seguiemj.ttf', 220); L = Image.new('RGBA', (400,330), (0,0,0,0)); ImageDraw.Draw(L).text((50,40), t, font=f, embedded_color=True); L = L.crop(L.getbbox() or (0,0,10,10)); k = s/max(L.size); return L.resize((max(1,int(L.width*k)), max(1,int(L.height*k))), Image.LANCZOS)
def stick(im, t, x, y, s, rot=0, halo=None): # picture with a pale rim and a soft shadow
    e = emoji(t, s); 
    if rot: e = e.rotate(rot, expand=True, resample=Image.BICUBIC)
    p = int(s*.09)+2; C = Image.new('L', (e.width+4*p, e.height+4*p), 0); C.paste(e.getchannel('A'), (2*p,2*p)); X, Y = int(x-C.width/2), int(y-C.height/2); sh = C.filter(ImageFilter.GaussianBlur(p*.8)).point(lambda v: int(v*.45)); im.paste(Image.new('RGB', C.size, (0,0,0)), (X+p//2,Y+p), sh)
    if halo: k = C.filter(ImageFilter.GaussianBlur(p*.42)).point(lambda v: 255 if v > 26 else 0).filter(ImageFilter.GaussianBlur(1)); im.paste(Image.new('RGB', C.size, halo), (X,Y), k)
    im.paste(e, (X+2*p,Y+2*p), e)
def lum(c): r, g, b = rgb(c); return .3*r+.59*g+.11*b
def pack(p, h): # one packet front
    w = max(40, round(h*p['w']/p['h'])); q = 2; h = int(h*{'t':.72,'j':.76}.get(p['k'],1));  w, h = w*q, h*q; a, b = p['bg'][0], p['bg'][-1]; im = grad(w, h, a, b); d = ImageDraw.Draw(im, 'RGBA'); m = min(w, h); cx, cy = w/2, h*.62; pt = p['pat']; pale = mix(a, '#ffffff', .45); dark = mix(b, '#000000', .35); wide = w > h*1.25
    if wide: cx, cy = w*.77, h*.52
    if pt == 'rays': [d.polygon([(cx,cy),(cx+3*max(w,h)*math.cos(k*PI/9),cy+3*max(w,h)*math.sin(k*PI/9)),(cx+3*max(w,h)*math.cos((k+.5)*PI/9),cy+3*max(w,h)*math.sin((k+.5)*PI/9))], fill=(*rgb(pale),70)) for k in range(18)]
    elif pt == 'dots': [d.ellipse((x-m*.035,y-m*.035,x+m*.035,y+m*.035), fill=(255,255,255,60)) for j in range(int(h/(m*.17))+1) for i in range(int(w/(m*.17))+1) for x, y in [((i+(j%2)*.5)*m*.17, j*m*.17)]]
    elif pt == 'stripes': n = 9; [d.rectangle((w*i/n,0,w*(i+.5)/n,h), fill=(255,255,255,90)) for i in range(n)]
    elif pt == 'swoosh': d.ellipse((-w*.5,h*.46,w*1.25,h*1.7), fill=(*rgb(pale),110)); d.ellipse((-w*.42,h*.54,w*1.45,h*1.8), fill=(*rgb(b),255))
    elif pt == 'half': d.rectangle((0,h*.42,w,h), fill=(*rgb(mix(b,'#ffffff',.82)),255)); d.rectangle((0,h*.40,w,h*.42), fill=(*rgb(p['ink']),255)); 
    elif pt == 'band': d.rectangle((0,h*.09,w,h*.44), fill=(*rgb(dark if lum(p['ink']) > 120 else mix(a,'#ffffff',.6)),255)); d.line((0,h*.09,w,h*.09), fill=(*rgb(p['ink']),200), width=max(2,int(m*.012))); d.line((0,h*.44,w,h*.44), fill=(*rgb(p['ink']),200), width=max(2,int(m*.012)))
    # the picture sits on a pale disc
    s = m*(.60 if not wide else .62); 
    if h > 2.2*w: s = w*.72
    if pt in ('rays','swoosh','dots','half','band','stripes'): r = s*.60; d.ellipse((cx-r,cy-r,cx+r,cy+r), fill=(255,255,255,215 if pt != 'half' else 0)); d.ellipse((cx-r*.9,cy-r*.9,cx+r*.9,cy+r*.9), outline=(*rgb(b),150 if pt != 'half' else 0), width=max(2,int(m*.012)))
    stick(im, p['pic'], cx, cy, s*.92, R.uniform(-9,9), '#ffffff')
    if p['cat'] in ('cereal','snacks','frozen') and not wide: [stick(im, p['pic'], w*x, h*y, s*.26, R.uniform(-40,40)) for x, y in ((.13,.84),(.88,.46),(.87,.87),(.12,.50))]
    # name: up to three lines
    ink = p['ink']; st = dark if lum(ink) > 120 else '#ffffff'; tw = w*.90 if not wide else w*.54; tx = w/2 if not wide else w*.30; words = p['name'].split(); L = [p['name']]
    if len(words) > 1 and tw/h < .95: L = [words[0], ' '.join(words[1:])] if len(words) < 4 else [' '.join(words[:2]), ' '.join(words[2:])]
    room = h*(.30 if not wide else .56); fs = min(room/len(L)*.92, h*.30); fs = max(min(fs, tw/max(font(IMP,100).getlength(q)/100 for q in L)), fs*.42); y0 = (h*.255 if not wide else h*.42)-(len(L)-1)*fs*.48
    for i, q in enumerate(L): text(im, q, tx, y0+i*fs*.98, fs, ink, IMP, tw, st, max(2,fs*.07), 3 if pt in ('rays','dots') else 0, '#000000')
    y1 = y0+(len(L)-.42)*fs*.98+fs*.26; sc = ink if pt != 'half' else ink; text(im, p['sub'], tx, min(y1, h*.47) if not wide else y1+h*.02, h*(.050 if not wide else .11), sc, BD, tw)
    # small print, corner star, edge
    d = ImageDraw.Draw(im, 'RGBA'); bh = h*.075 if not wide else h*.12; d.rectangle((0,h-bh,w,h), fill=(*rgb(dark),255)); text(im, 'WOWMART  GOOD TURTLE' if R.random() < .25 else R.choice(('NET WT 12 OZ','NET WT 1 LB','BIG VALUE','NOW WITH MORE','SINCE TUESDAY','MADE SOMEWHERE','FAMILY SIZE')), w*.05, h-bh*.5, bh*.55, '#ffffff', BD, w*.6, a='lm'); [d.rectangle((w*.74+i*w*.011,h-bh*.86,w*.74+i*w*.011+w*R.choice((.003,.006)),h-bh*.16), fill=(255,255,255,255)) for i in range(18)]
    if R.random() < .34 and not wide and h < 2*w: c = (w*.84, h*.075); r = m*.105; d.polygon([(c[0]+r*(1 if k%2 else .78)*math.cos(k*PI/12), c[1]+r*(1 if k%2 else .78)*math.sin(k*PI/12)) for k in range(24)], fill=(*rgb(YEL if lum(a) < 170 else '#e8281c'),255)); text(im, R.choice(('NEW','WOW','+20%','2X')), c[0], c[1], r*.78, INK if lum(a) < 170 else '#ffffff', IMP, r*1.6, rot=12)
    d.rectangle((0,0,w-1,h-1), outline=(*rgb(dark),255), width=max(2,int(m*.010))); return im
PI = math.pi; SHEET = []; D = {}
def sg(n, w, h): # a sign drawn by the function below it
    def f(fn): im = Image.new('RGB', (w, h), WHITE); r = fn(im, ImageDraw.Draw(im, 'RGBA'), w, h); D[n] = r or im; return fn
    return f
def turtle(d, x, y, s, c=YEL, k=NAVY): # the store's emblem: a turtle from above, six shell plates like a sun
    for a in (0.62,2.52,3.76,5.66): d.ellipse((x+math.cos(a)*s*.86-s*.20,y+math.sin(a)*s*.74-s*.20,x+math.cos(a)*s*.86+s*.20,y+math.sin(a)*s*.74+s*.20), fill=c)
    d.ellipse((x+s*.72,y-s*.24,x+s*1.26,y+s*.24), fill=c); d.polygon([(x-s*.7,y-s*.10),(x-s*1.12,y),(x-s*.7,y+s*.10)], fill=c); d.ellipse((x-s*.84,y-s*.70,x+s*.84,y+s*.70), fill=c); d.ellipse((x-s*.72,y-s*.58,x+s*.72,y+s*.58), outline=k, width=max(2,int(s*.05))); q = [(x+math.cos(i*PI/3)*s*.34, y+math.sin(i*PI/3)*s*.28) for i in range(6)]; d.polygon(q, outline=k, width=max(2,int(s*.05))); [d.line((*q[i],x+math.cos(i*PI/3)*s*.70,y+math.sin(i*PI/3)*s*.57), fill=k, width=max(2,int(s*.05))) for i in range(6)]; d.ellipse((x+s*1.0,y-s*.14,x+s*1.08,y-s*.06), fill=k)
@sg('logo',1500,300)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill=BLUE); text(im, 'Wowmart', 560, h*.50, 250, WHITE, HV, 1040); turtle(d, 1270, h*.5, 122)
@sg('logoTall',420,300)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill=BLUE); turtle(d, w*.48, h*.36, 92); text(im, 'Wowmart', w/2, h*.82, 76, WHITE)
@sg('slogan',900,110)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill=NAVY); text(im, 'Save money. Hide better.', w/2, h*.5, 66, WHITE, BD)
def big(n, t, bg=BLUE, ink=WHITE, w=760, h=130, em=None, sub=None):
    im = grad(w, h, bg, mix(bg,'#000000',.18)); d = ImageDraw.Draw(im); x = w/2+(h*.45 if em else 0); text(im, t, x, h*(.5 if not sub else .40), h*(.62 if not sub else .52), ink, HV, w*.90-(h*1.0 if em else 0)); sub and text(im, sub, x, h*.80, h*.22, ink, BD, w*.8); em and stick(im, em, h*.62, h*.5, h*.72, 0, WHITE); D[n] = im
for q in (('market','Market','#2a8a3a',WHITE,620,130,'🥦'),('home','Home & Living',BLUE,WHITE,820,130,'🛋️'),('produce','Fresh Produce','#2a8a3a',WHITE,860,130,'🥕'),('bakery','Bakery','#8a4a1c','#ffe8c0',620,130,'🥐'),('deli','Deli','#a8281c','#fff0d8',480,130,'🥪'),('meat','Meat & Seafood','#8a1c28',WHITE,860,130,'🥩'),('dairy','Dairy','#2a78c8',WHITE,520,130,'🥛'),('frozen','Frozen','#1ca0d8',WHITE,560,130,'🧊'),('pharmacy','Pharmacy','#1c6ad0',WHITE,680,130,'💊'),('electronics','Electronics','#1c2030','#58d8ff',760,130,'🎧'),('toys','Toys','#e8341c','#ffe83a',480,130,'🧸'),('pets','Pets','#e88a1c',WHITE,480,130,'🐢'),('sport','Sport & Outdoors','#1c6a4a',WHITE,900,130,'⛺'),('apparel','Clothing','#7a3a90',WHITE,640,130,'👕'),('shoes','Shoes','#7a3a90',WHITE,480,130,'👟'),('garden','Garden Center','#2f7a34',WHITE,860,130,'🌻'),('tire','Tire & Lube','#1c2a50','#ffd23a',760,130,'🛞'),('service','Customer Service','#0b5fd0',WHITE,920,130,'🙋'),('pickup','Pickup','#ff7a0c',WHITE,560,130,'📦'),('snackbar','SHELL SHACK','#d8281c','#ffe03a',860,150,'🍔'),('optic','Vision Center','#1c8a90',WHITE,760,130,'👓'),('hair','Quick Cuts','#d82a78',WHITE,640,130,'💇'),('fitting','Fitting Rooms','#3a3f4c',WHITE,640,90),('exit','EXIT','#0c7a2c',WHITE,240,96),('entrance','ENTER','#0b5fd0',WHITE,300,96),('employees','Team only',"#c81c1c",WHITE,420,90),('restroom','Restrooms','#1c2a50',WHITE,520,96,'🚻'),('selfco','Self Checkout','#0b5fd0',WHITE,820,130,'🛒'),('hardware','Hardware & Paint','#c8501c',WHITE,900,130,'🔨'),('automotive','Automotive','#28303c','#ffd23a',760,130,'🚗'),('books','Books & Magazines','#4a2a78',WHITE,900,130,'📚'),('seasonal','Summer Fun','#ff9a0c',WHITE,720,130,'🏖️'),('layaway','Money Center','#1c7a4a',WHITE,720,130,'💵'),('truckbay','RECEIVING','#28303c','#ffd23a',620,110),('clear','CLEARANCE','#ffd21c','#d81c1c',620,130),('carwash','Fuel & Go','#d8281c',WHITE,560,130,'⛽')): big(*q)
AISLE = {}
def aisle(n, items): # the hanging sign over an aisle
    w, h = 250, 330; im = Image.new('RGB', (w, h), WHITE); d = ImageDraw.Draw(im); d.rectangle((0,0,w,118), fill=BLUE); text(im, str(n), w/2, 58, 104, WHITE); d.rectangle((0,118,w,126), fill=YEL); [text(im, t, 18, 158+i*41, 32, NAVY, BD, w-34, a='lm') for i, t in enumerate(items)]; D['aisle%s' % n] = im
AI = [('A1',('Cereal','Oatmeal','Syrup','Breakfast')),('A2',('Canned food','Soup','Beans','Tuna')),('A3',('Pasta','Rice','Tacos','Sauce')),('A4',('Chips','Popcorn','Cookies','Crackers')),('A5',('Peanut butter','Baking','Oil','Sugar')),('A6',('Coffee','Tea','Creamer','Cocoa')),('A7',('Soda','Water','Juice','Energy')),('A8',('Paper towels','Toilet paper','Plates','Bags')),('A9',('Laundry','Cleaning','Sponges','Bug spray')),('B1',('Shampoo','Soap','Lotion','Toothpaste')),('B2',('Vitamins','Medicine','Baby','Diapers')),('F1',('Pizza','Dinners','Burritos','Fries')),('F2',('Ice cream','Waffles','Ice pops','Desserts')),('F3',('Vegetables','Nuggets','Breakfast','More pizza')),('T1',('Blocks','Puzzles','Games','Cards')),('T2',('Dolls','Dinosaurs','Cars','Robots')),('S1',('Camping','Fishing','Fitness','Balls')),('H1',('Kitchen','Small appliances','Pans','Storage')),('H2',('Pillows','Rugs','Candles','Frames')),('K1',('Tools','Paint','Tape','Bulbs')),('K2',('Motor oil','Car care','Batteries','Fluids')),('P1',('Dog food','Cat food','Turtle food','Treats'))]
[aisle(*q) for q in AI]
for i in range(1,13): im = Image.new('RGB',(120,120),BLUE if i%2 else '#e8f0ff'); text(im,str(i),60,58,96,WHITE if i%2 else BLUE); D['lane%d'%i] = im
@sg('tags',1024,40) # a strip of shelf prices
def _(im, d, w, h):
    d.rectangle((0,0,w,h), fill='#e8eaee')
    for i in range(12): x = 8+i*85; c = YEL if i in (2,7,8) else WHITE; d.rectangle((x,3,x+76,37), fill=c, outline='#9aa0aa'); text(im, R.choice(('1','2','3','4','5','8'))+'.'+R.choice(('98','47','24','88')), x+40, 16, 22, '#c81c1c' if c == YEL else INK, HV, 60); [d.rectangle((x+8+k*3,28,x+9+k*3,34), fill=INK) for k in range(18)]
def price(n, t, a, b, sub='', bg=YEL): 
    im = Image.new('RGB',(300,220),bg); d = ImageDraw.Draw(im); d.rectangle((0,0,300,48), fill='#d81c1c'); text(im,t,150,24,32,WHITE,HV,280); text(im,'$',34,96,56,INK); wd = text(im,a,58,128,140,INK,HV,150,a='lm'); text(im,b,64+wd,100,64,INK,HV,a='lm'); text(im,sub or 'every day',150,202,24,INK,BD,270); D[n] = im
for q in (('pr1','ROLLBACK','2','98','was more'),('pr2','WOW!','5','00','for a thing'),('pr3','ROLLBACK','1','47','each'),('pr4','CLEARANCE','0','88','do not ask why'),('pr5','SPECIAL','12','97','two for thirteen'),('pr6','WOW!','3','24','per pound'),('pr7','GIANT DEAL','498','','some assembly')): price(*q)
def poster(n, w, h, a, b, em, t, sub, ink=WHITE, s=.5): im = grad(w, h, a, b); d = ImageDraw.Draw(im,'RGBA'); [d.polygon([(w/2,h*.56),(w/2+2*h*math.cos(k*PI/8),h*.56+2*h*math.sin(k*PI/8)),(w/2+2*h*math.cos((k+.5)*PI/8),h*.56+2*h*math.sin((k+.5)*PI/8))], fill=(255,255,255,34)) for k in range(16)]; stick(im, em, w/2, h*.57, min(w,h)*s*1.25, 0, WHITE); text(im, t, w/2, h*.16, h*.17, ink, IMP, w*.92, '#000000', 3, 0); text(im, sub, w/2, h*.92, h*.07, ink, BD, w*.92); D[n] = im
for q in (('ps1',300,400,'#ff7a1c','#d81c4a','🍔','LUNCH?','Shell Shack, up front'),('ps2',300,400,'#1c90e8','#0c2a80','🐢','ADOPT ME','ask in Pets'),('ps3',300,400,'#38b84a','#0c5a2a','🥦','EAT THIS','it is good for you'),('ps4',300,400,'#8a3ae0','#2a0c60','🎮','PLAY ALL DAY','aisle by the TVs'),('ps5',300,400,'#ffc81c','#f0780c','🌻','GROW A LOT','Garden Center'),('ps6',300,400,'#e8305a','#7a0c3a','👗','NEW LOOK','under 10'),('ps7',300,400,'#28303c','#0c1018','👀','WE SEE YOU','smile'),('ps8',400,260,'#d8f0ff','#58b0e8','💧','SPILL?','walk like a turtle','#0c3a7a'),('door',300,400,'#eaf4ff','#b8d8f8','🕒','OPEN','24 hours, mostly','#0b5fd0')): poster(*q)
# screens
def tv(n, f): im = Image.new('RGB',(384,216)); f(im, ImageDraw.Draw(im,'RGBA'), 384, 216); D[n] = im
def hills(cs, sky, sun=None):
    def f(im, d, w, h):
        im.paste(grad(w,h,*sky)); sun and d.ellipse((w*.62,h*.14,w*.62+56,h*.14+56), fill=sun)
        for i, c in enumerate(cs): y = h*(.42+i*.14); d.polygon([(0,h)]+[(x, y+22*math.sin(x*.021*(1+i*.3)+i*2)+10*math.sin(x*.06+i)) for x in range(0,w+8,8)]+[(w,h)], fill=c)
    return f
tv('tv1', hills(('#8a5ac8','#5a3aa0','#2f1c6a'),('#ff9a5a','#ffe0a0'),'#fff4c0')); tv('tv2', hills(('#58b0a0','#2a8a5a','#14502f'),('#3a9af0','#c8ecff'),'#ffffff')); tv('tv3', hills(('#3a78d8','#1c50b0','#0c2a70'),('#0c1440','#5a3a90'),'#f0f0ff'))
def fish(im, d, w, h): im.paste(grad(w,h,'#28b0e8','#0c2a80')); [d.polygon([(x,0),(x+30,0),(x+90,h),(x+20,h)], fill=(255,255,255,22)) for x in (20,130,250)]; [stick(im,e,x,y,s) for e, x, y, s in (('🐢',200,110,110),('🐠',70,60,46),('🐡',320,70,50),('🐟',310,170,44),('🪸',60,190,60),('🐙',130,180,46))]
def race(im, d, w, h): im.paste(grad(w,h,'#58b8ff','#d8f0ff')); d.rectangle((0,h*.45,w,h), fill='#4aa83a'); d.polygon([(w*.44,h*.45),(w*.56,h*.45),(w*1.05,h),(-w*.05,h)], fill='#4a4e58'); [d.polygon([(w*.5-1-k*5,h*(.5+k*.14)),(w*.5+1+k*5,h*(.5+k*.14)),(w*.5+3+k*7,h*(.57+k*.14)),(w*.5-3-k*7,h*(.57+k*.14))], fill='#fff') for k in range(3)]; stick(im,'🏎️',150,165,96); stick(im,'🐢',250,120,50); text(im,'2nd',44,30,40,'#ffe03a',HV,st='#000',sw=4); text(im,'LAP 3/3',330,24,24,'#fff',HV,st='#000',sw=3)
def news(im, d, w, h): im.paste(grad(w,h,'#1c3a90','#0a1440')); stick(im,'🧑‍💼'[0],110,110,150); d.rectangle((190,36,366,136), fill='#7ac0f0'); stick(im,'📦',280,88,84); d.rectangle((0,152,w,186), fill='#d81c1c'); text(im,'BOX SEEN DRIVING CAR',w/2,168,28,'#fff',HV,370); d.rectangle((0,186,w,h), fill='#fff'); text(im,'more at eleven, if it comes back',w/2,200,18,INK,BD)
def cook(im, d, w, h): im.paste(grad(w,h,'#ffe0b0','#f0a860')); d.rectangle((0,150,w,h), fill='#8a4a24'); stick(im,'🧑'[0],190,90,140); stick(im,'🍲',190,165,80); stick(im,'🥕',70,165,50); stick(im,'🧅',310,168,46)
tv('tv4',fish); tv('tv5',race); tv('tv6',news); tv('tv7',cook)
@sg('register',256,180)
def _(im, d, w, h): im.paste(grad(w,h,'#1c50b0','#0c2a70')); [d.rectangle((10,14+i*22,150,30+i*22), fill=(255,255,255,40)) for i in range(5)]; text(im,'14.92',80,146,40,'#7affa0',HV); [d.rectangle((162+(i%3)*30,14+(i//3)*34,186+(i%3)*30,42+(i//3)*34), fill=('#38b84a','#ffc21a','#e8e8f0')[i%3]) for i in range(12)]
@sg('selfscreen',256,200)
def _(im, d, w, h): im.paste(grad(w,h,'#eaf4ff','#b8d8f8')); d.rectangle((0,0,w,40), fill=BLUE); text(im,'Unexpected item',w/2,20,24,WHITE,HV); text(im,'in the bagging area',w/2,62,20,NAVY,BD); stick(im,'🐢',w/2,112,64); d.rounded_rectangle((40,158,216,190), 10, fill='#38b84a'); text(im,'PAY NOW',w/2,174,24,WHITE)
def board(n, t, items, bg, ink='#ffffff', w=420, h=260): im = grad(w,h,bg,mix(bg,'#000000',.3)); text(im,t,w/2,30,40,YEL,HV); [(text(im,a,20,72+i*32,26,ink,BD,w*.62,a='lm'), text(im,b,w-20,72+i*32,26,YEL,HV,a='rm')) for i, (a, b) in enumerate(items)]; D[n] = im
board('menu1','BURGERS',(('Shell Burger','4.50'),('Double Shell','6.25'),('Slow Cooked','7.00'),('Little Hatchling','3.10'),('Fries, large','2.75'),('Fries, too many','4.00')),'#2a1c18'); board('menu2','DRINKS',(('Gulp Cola','1.80'),('Limelight','1.80'),('Shake','3.50'),('Coffee','1.20'),('Water, sort of','0.00'),('Ice','free')),'#2a1c18'); board('menu3','DELI',(('Turkey','8.98 lb'),('Ham','6.47 lb'),('Swiss','7.24 lb'),('Cheddar','5.98 lb'),('Potato salad','3.24 lb'),('Rotisserie','5.97')),'#5a140c'); board('menu4','OIL & TIRES',(('Oil change','29.88'),('New tires','from 64'),('Old tires','please no'),('Rotation','free'),('Battery','89.00')),'#14203a')
@sg('gas',360,620)
def _(im, d, w, h):
    d.rectangle((0,0,w,h), fill=NAVY); d.rectangle((0,0,w,130), fill=BLUE); turtle(d,60,64,40); text(im,'Fuel & Go',220,64,54,WHITE,HV,240)
    for i, (t, p) in enumerate((('Regular','2.89'),('Plus','3.24'),('Premium','3.59'),('Diesel','3.79'))): y = 150+i*116; d.rectangle((16,y,w-16,y+104), fill='#0c0e14'); text(im,t,28,y+52,34,WHITE,BD,130,a='lm'); text(im,p,w-26,y+52,82,'#ff5a2a' if i%2 == 0 else '#58ff8a',BH,190,a='rm')
@sg('pump',200,300)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#eef1f6'); d.rectangle((0,0,w,50), fill=BLUE); text(im,'PUMP',w/2,25,34,WHITE); d.rectangle((20,66,180,130), fill='#9fd8a0'); text(im,'0.00',100,98,50,'#12301c',BH); [d.rounded_rectangle((14+i*60,150,66+i*60,200),6,fill=c) for i, c in enumerate(('#38b84a','#ffc21a','#d81c1c'))]; [text(im,t,40+i*60,175,26,WHITE,HV) for i, t in enumerate(('87','89','93'))]; [d.rectangle((60+(i%3)*28,214+(i//3)*20,82+(i%3)*28,230+(i//3)*20), fill='#5a6474') for i in range(12)]
@sg('ice',420,300)
def _(im, d, w, h): im.paste(grad(w,h,'#e8f8ff','#58b8f0')); text(im,'ICE',w/2,h*.40,190,'#0c5ac0',IMP,st=WHITE,sw=8); text(im,'very cold water',w/2,h*.80,46,'#d81c1c',HV,380)
@sg('propane',420,150)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#d81c1c'); text(im,'PROPANE',w/2,56,82,WHITE,IMP); text(im,'NO SMOKING. REALLY.',w/2,120,32,YEL,HV,380)
@sg('trailer',1200,330)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#f2f4f8'); d.polygon([(0,h),(w*.42,h),(w*.62,0),(0,0)], fill=BLUE); d.polygon([(w*.42,h),(w*.46,h),(w*.66,0),(w*.62,0)], fill=YEL); text(im,'Wowmart',w*.255,h*.44,150,WHITE,HV,520); text(im,'on its way, no rush',w*.27,h*.78,44,WHITE,BD); turtle(d,w*.82,h*.5,118,'#38a84a','#0c5a24')
@sg('bus',900,110)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#ffb80c'); text(im,'PIGEON VALLEY SCHOOLS',w/2,h*.5,72,INK,HV,860)
@sg('food',620,260)
def _(im, d, w, h): im.paste(grad(w,h,'#ff6a2a','#d81c5a')); [d.ellipse((R.uniform(0,w)-9,R.uniform(0,h)-9,R.uniform(0,w)+9,R.uniform(0,h)+9), fill=(255,255,255,0)) for i in range(1)]; text(im,'TACO TORTUGA',w*.56,h*.38,92,'#ffe83a',IMP,430,'#5a0c1c',8); text(im,'fast food, slow turtle',w*.56,h*.74,38,WHITE,HV,400); stick(im,'🌮',86,h*.5,140,8,WHITE)
@sg('rv',620,90)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#f0ead8'); d.polygon([(0,60),(420,60),(620,20),(620,44),(440,82),(0,82)], fill='#c8501c'); d.polygon([(0,40),(400,40),(620,0),(620,14),(420,56),(0,56)], fill='#2a8a90'); text(im,'WANDER SLOW',150,24,34,'#5a3018',CO)
@sg('stop',300,300)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#c8221c'); d.polygon([(150+146*math.cos(PI/8+i*PI/4),150+146*math.sin(PI/8+i*PI/4)) for i in range(8)], fill=WHITE); d.polygon([(150+134*math.cos(PI/8+i*PI/4),150+134*math.sin(PI/8+i*PI/4)) for i in range(8)], fill='#c8221c'); text(im,'STOP',150,150,104,WHITE,HV,230)
@sg('handi',200,200)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#1c60c8'); stick(im,'♿',100,100,150)
@sg('speed',200,260)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill=WHITE); d.rounded_rectangle((8,8,192,252),12,outline=INK,width=8); text(im,'SPEED',100,48,40,INK); text(im,'LIMIT',100,88,40,INK); text(im,'8½',100,170,120,INK,HV,150)
@sg('cartret',360,150)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill=BLUE); text(im,'CARTS SLEEP',w/2,52,52,WHITE,HV,330); text(im,'HERE',w/2,108,48,YEL)
@sg('bale',256,160)
def _(im, d, w, h):
    d.rectangle((0,0,w,h), fill='#b98a52'); r = random.Random(3)
    for i in range(60): x, y = r.uniform(-20,w), r.uniform(0,h); d.polygon([(x,y),(x+r.uniform(20,80),y+r.uniform(-6,6)),(x+r.uniform(20,80),y+r.uniform(4,14)),(x,y+r.uniform(4,10))], fill=r.choice(('#c89a62','#a87a42','#8a6234','#d8b078','#6a4a28')))
@sg('cartonW',256,220)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#c99a62'); d.rectangle((0,h*.44,w,h*.56), fill='#dcb888'); turtle(d,66,52,34,'#7a4a20','#c99a62'); text(im,'Wowmart',170,52,40,'#7a4a20',HV,130); text(im,'THIS SIDE UP',w/2,180,30,'#7a4a20',HV)
@sg('cartonK',256,220)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#b98850'); d.rectangle((0,h*.44,w,h*.56), fill='#d0aa78'); text(im,'FRAGILE',w/2,54,52,'#a8281c',IMP); [d.rectangle((40+i*8,160,40+i*8+R.choice((2,4)),200), fill='#3a2412') for i in range(22)]
@sg('mags',512,170)
def _(im, d, w, h):
    for i, (a, b, t, e) in enumerate((('#ff5a8a','#ffffff','GLAM','💄'),('#1c60d0','#0c2050','TURTLE','🐢'),('#ffd21c','#ffffff','GOSSIP','🤫'),('#28303c','#000000','CARS','🏎️'))): im.paste(grad(120,162,a,b),(4+i*128,4)); text(im,t,64+i*128,26,36,WHITE if i != 2 else '#d81c1c',IMP,112,'#000',2); stick(im,e,64+i*128,92,80); text(im,'he did WHAT?',64+i*128,150,15,INK if i in (0,2) else WHITE,BD,112)
@sg('books4',512,170)
def _(im, d, w, h):
    for i, (a, b, t, e) in enumerate((('#0c2a4a','#1c6a8a','THE LAMP','🛋️'),('#7a1c1c','#2a0808','AISLE 9','🔪'),('#2a7a4a','#a8d870','SLOW','🐢'),('#e8a01c','#c8401c','LOST CART','🛒'))): im.paste(grad(120,162,a,b),(4+i*128,4)); text(im,t,64+i*128,28,34,WHITE,'georgiab.ttf',108); stick(im,e,64+i*128,90,76); text(im,'A. Turtle',64+i*128,148,18,WHITE,'georgiab.ttf')
@sg('denim',128,128)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#34507a'); [d.line((i*4-128,0,i*4,128), fill=(255,255,255,26)) for i in range(64)]
@sg('plaid',128,128)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#b8322a'); [(d.rectangle((i*32,0,i*32+12,h), fill=(20,20,30,110)), d.rectangle((0,i*32,w,i*32+12), fill=(20,20,30,110)), d.line((i*32+22,0,i*32+22,h), fill=(255,230,160,160), width=2), d.line((0,i*32+22,w,i*32+22), fill=(255,230,160,160), width=2)) for i in range(4)]
for i, (a, b, e) in enumerate((('#f4f4f0','#e0e0dc','🐢'),('#2a78c8','#1c5aa0','🚀'),('#e8b01c','#d09010','🌵'),('#1c1e24','#101218','💀'),('#e85a8a','#c83a6a','🌸'),('#38a85a','#1c7a3a','🦖'))): im = grad(150,190,a,b); stick(im,e,75,86,78); D['tee%d'%i] = im
@sg('greet',300,120)
def _(im, d, w, h): d.rectangle((0,0,w,h), fill=YEL); text(im,'HOW MAY I',w/2,38,44,NAVY); text(im,'HIDE YOU?',w/2,84,44,NAVY)
@sg('billboard',900,420)
def _(im, d, w, h): im.paste(grad(w,h,'#38b0f8','#c8f0ff')); d.ellipse((-200,270,1100,700), fill='#4ab03a'); text(im,'STILL LOOKING?',w*.36,90,110,'#ffe03a',IMP,560,'#0c3a8a',10); text(im,'so are they',w*.32,180,64,WHITE,HV,st='#0c3a8a',sw=5); stick(im,'🐢',690,270,250,0,WHITE); stick(im,'📦',240,310,130,-6,WHITE); stick(im,'🛒',430,320,130,0,WHITE)
for i, t in enumerate(('TRTL 01','SLO MO','8BIT GO','HNK 2','VROOM','1 DAY')): im = Image.new('RGB',(200,96),WHITE); d = ImageDraw.Draw(im); d.rectangle((0,0,200,96),outline='#1c50b0',width=7); d.rectangle((0,0,200,24),fill='#1c50b0'); text(im,'PIGEON VALLEY',100,12,15,WHITE,BD); text(im,t,100,60,56,'#1c2a50',BH,180); D['pl%d'%(i+1)] = im
@sg('grid',256,256) # tyres on a rack, seen from the front
def _(im, d, w, h): d.rectangle((0,0,w,h), fill='#17181c'); [(d.ellipse((x*128+6,y*128+6,x*128+122,y*128+122), fill='#26282e'), d.ellipse((x*128+34,y*128+34,x*128+94,y*128+94), fill='#c8ccd4'), [d.line((x*128+64,y*128+64,x*128+64+29*math.cos(k*PI/2.5),y*128+64+29*math.sin(k*PI/2.5)), fill='#5a606c', width=7) for k in range(5)], d.ellipse((x*128+56,y*128+56,x*128+72,y*128+72), fill='#3a3f4a')) for x in (0,1) for y in (0,1)]
def fruit(n, em, bg): im = Image.new('RGB',(256,128),bg); [stick(im,em,x*30+((y%2)*15)-6,y*26+4,36,R.uniform(-50,50)) for y in range(6) for x in range(10)]; D[n] = im
# swatches: plain colours for caps, lids and edges
SW = ['#ffffff','#e8eaee','#c0c4cc','#8a909c','#4a505c','#22252c','#0c0d10','#d81c1c','#8a0c10','#ff7a1c','#ffb81c','#ffe03a','#8ad04a','#38a83a','#14601c','#28b8a8','#58c0f0','#1c78e0','#0c3a90','#101c50','#a83ae0','#5a1c90','#ff8ac8','#e83a78','#7a3a1c','#b87a3c','#e0b878','#f8e8c8','#5a2a14','#f0a878','#b8e0ff','#d8ffd0']
im = Image.new('RGB',(16*len(SW),16)); [ImageDraw.Draw(im).rectangle((i*16,0,i*16+15,15),fill=c) for i, c in enumerate(SW)]; D['swatch'] = im
if __name__ == '__main__':
    os.makedirs(HERE+'/labels', exist_ok=True); PX = {}
    for n, p in PACK.items(): h = int(max(120, min(330, 105+p['h']*6.4))); h = int(h*(.80 if p['w'] > p['h']*1.5 else 1)); h = min(h, int(330*p['h']/p['w'])) if p['w'] > p['h'] else h; im = pack(p, h); im.save(HERE+'/labels/m_%s.png' % n); D['p_'+n] = im.resize((int(im.width*.355), int(im.height*.355)), Image.LANCZOS)
    for n in 'logo menu1 register selfscreen ice propane tv5 mags cartonW ps1 ps4 swatch tee0 tee1 tee3 pump greet'.split(): D[n].save(HERE+'/labels/m_%s.png' % n)
    for n in D:
        if n.startswith('aisle') or D[n].height in (90,96,110,130) and D[n].width > 400: D[n] = D[n].resize((int(D[n].width*.8), int(D[n].height*.8)), Image.LANCZOS)
    x = y = rh = 0; g = 4
    for n, im in sorted(D.items(), key=lambda q: (-q[1].height, -q[1].width)):
        if x+im.width+g > W: x = 0; y += rh+g; rh = 0
        if y+im.height > H: print('FULL at', n, y); break
        A.paste(im, (x, y)); e = 1.; POS[n] = [round((x+e)/W,5), round(1-(y+im.height-e)/H,5), round((x+im.width-e)/W,5), round(1-(y+e)/H,5), round(im.width/im.height,4)]; x += im.width+g; rh = max(rh, im.height)
    print(len(D), 'pictures, used', y+rh, 'of', H); os.makedirs(HERE+'/../../public/mart', exist_ok=True); A.save(HERE+'/../../public/mart/signs.webp', quality=86, method=5); json.dump(POS, open(HERE+'/labels/_msigns.json','w')); print(os.path.getsize(HERE+'/../../public/mart/signs.webp')//1024, 'KB')
    if len(sys.argv) > 1: A.resize((2048,2048), Image.LANCZOS).crop((0,0,2048,1024)).save(sys.argv[1]+'/ma.jpg', quality=88); A.resize((2048,2048), Image.LANCZOS).crop((0,1024,2048,2048)).save(sys.argv[1]+'/mb.jpg', quality=88)
