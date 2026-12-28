# The soldier's two pictures: relief, and in one: shade, worn edges, wide shade.  python tools/arms/maps.py <work folder>
import numpy as np, sys, os; from PIL import Image
d = np.load(sys.argv[1]+'/maps.npz'); O = os.path.dirname(os.path.abspath(__file__))+'/../../public/ffa/'; q = lambda a: np.clip(np.nan_to_num(a.astype('f4'))*255+.5,0,255).astype('u1')[::-1]
nm = d['nm'].astype('f4'); ao = d['ao'].astype('f4'); ao2 = d['ao2'].astype('f4'); back = nm[...,2] < .56; print('missed',back.mean().round(3)); nm[back] = (.5,.5,1.); ao[back] = .8 # looked at the back of something: keep it plain
Image.fromarray(q(nm)).save(O+'trooper_n.webp',quality=90,method=6); e = d['ed'].astype('f4'); h = e > .01; print('edge',np.percentile(e[h],(1,5,50,95,99)).round(3)); e = np.where(h,.5+(e-np.median(e[h]))*4.,.5)
Image.fromarray(np.stack([q(ao),q(np.clip(e,0,1)),q(d['ao2'])],-1)).save(O+'trooper_m.webp',quality=86,method=6); print([os.path.getsize(O+f)//1024 for f in ('trooper_n.webp','trooper_m.webp')],'KB')
