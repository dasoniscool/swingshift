# The leaf clump picture for onetree.py, drawn like leafPic() in src/outside.js.
import math, random, os, numpy as np; from PIL import Image, ImageDraw; PI = math.pi; HERE = os.path.dirname(os.path.abspath(__file__))
n, S = 512, 4; N = n*S; im = Image.new('RGBA',(N,N),(150,150,150,0)); R = random.Random(7); u = N/256
def bez(a, b, c, d, k=16): return [tuple(sum(w*p[i] for w, p in zip(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3),(a,b,c,d))) for i in (0,1)) for t in [j/k for j in range(k+1)]]
for k, r, l, w, v in ((17,52,66,19,150),(15,34,62,19,190),(12,16,56,18,222),(8,2,46,15,250)):
    for i in range(k):
        a = (i+R.random()*.6)/k*2*PI; rr, L, V = r*(.8+R.random()*.4), l*(.8+R.random()*.35), v*(.86+R.random()*.14); t = (R.random()-.5)*1.1; lay = Image.new('L',(N,N),0); d = ImageDraw.Draw(lay); P = bez((0,0),(L*.3,-w),(L*.75,-w*.8),(L,0))+bez((L,0),(L*.75,w*.8),(L*.3,w),(0,0)); c, s = math.cos(a+t), math.sin(a+t); T = lambda x, y: ((128+math.cos(a)*rr+x*c-y*s)*u,(128+math.sin(a)*rr+x*s+y*c)*u); d.polygon([T(*p) for p in P],fill=255)
        A = np.asarray(lay); ys, xs = np.nonzero(A); x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1; Y, X = np.mgrid[y0:y1,x0:x1]; q = np.clip(((X/u-128-math.cos(a)*rr)*c+(Y/u-128-math.sin(a)*rr)*s)/L,0,1); g8 = (V*(.55+.45*q)).astype('u1'); im.paste(Image.fromarray(np.dstack([g8,g8,g8,np.full_like(g8,255)])),(int(x0),int(y0)),lay.crop((int(x0),int(y0),int(x1),int(y1)))); ImageDraw.Draw(im).line([T(L*.06,0),T(L*.9,0)],fill=(int(V*.62),)*3+(255,),width=int(1.1*u))
im = im.resize((n,n),Image.LANCZOS); f = HERE+'/pinkleaf.png'; im.save(f)
