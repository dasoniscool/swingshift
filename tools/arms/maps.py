# The soldier's two pictures: relief, and in one: shade, worn edges, wide shade.  python tools/arms/maps.py <work folder>
import numpy as np, sys, os; from PIL import Image
d = np.load(sys.argv[1]+'/maps.npz'); O = os.path.dirname(os.path.abspath(__file__))+'/../../public/ffa/'; q = lambda a: np.clip(np.nan_to_num(a.astype('f4'))*255+.5,0,255).astype('u1')[::-1]
Image.fromarray(q(d['nm'])).save(O+'trooper_n.webp',quality=90,method=6); e = d['ed'].astype('f4'); print('edge',np.percentile(e,(1,5,50,95,99)).round(3)); e = .5+(e-np.median(e))*4.
Image.fromarray(np.stack([q(d['ao']),q(np.clip(e,0,1)),q(d['ao2'])],-1)).save(O+'trooper_m.webp',quality=86,method=6); print([os.path.getsize(O+f)//1024 for f in ('trooper_n.webp','trooper_m.webp')],'KB')
