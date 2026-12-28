# ── flamingo lake, tigers, pandas, farm, crocodiles, meerkats, tortoises, outback, northwoods
def plank(P, w, rail=True, m='deckZ', lift=0.): # a wooden way through points (x, y, z)
    for (a, b) in zip(P, P[1:]):
        dx, dy, dz = b[0]-a[0], b[1]-a[1], b[2]-a[2]; h = math.hypot(dx,dz); L = math.sqrt(h*h+dy*dy); yw = yaw_(dx,dz); tl = math.atan2(dy,h); c = tuple((p+q)/2 for p, q in zip(a,b)); tilted((c[0],c[1]-.09,c[2]),(L+.05,.18,w),(0,yw,tl)); n = max(1,round(L/.42)); ux, uz = -dz/h, dx/h
        for i in range(n): t = (i+.5)/n; tb((a[0]+dx*t,a[1]+dy*t-.05,a[2]+dz*t),(L/n-.04,.1,w),(0,yw,tl),m,.0,False)
        for s in (-1,1):
            o = lambda q, k: (q[0]+ux*s*(w/2-.08),q[1]+k,q[2]+uz*s*(w/2-.08)); rod(o(a,-.2),o(b,-.2),.09,'darkX',6)
            if rail: rod(o(a,1.15),o(b,1.15),.06,'darkX',6); rod(o(a,.6),o(b,.6),.035,'rope',5); rod(o(a,-1.0),o(a,1.25),.09,'darkY',7); tilted((c[0]+ux*s*(w/2-.08),c[1]+.62,c[2]+uz*s*(w/2-.08)),(L,1.1,.1),(0,yw,tl))
    if rail: [rod((b[0]+ux*s*(w/2-.08),b[1]-1.0,b[2]+uz*s*(w/2-.08)),(b[0]+ux*s*(w/2-.08),b[1]+1.25,b[2]+uz*s*(w/2-.08)),.09,'darkY',7) for s in (-1,1)]
pond_water(8,-18,21.5,14.4,'water'); arch_ = lambda x0, x1, z0, z1, h, n=9: [(x0+(x1-x0)*i/n,.12+h*math.sin(PI*i/n),z0+(z1-z0)*i/n) for i in range(n+1)]
q_ = lambda x0, x1, z0, z1, y0, y1, h, n=9: [(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n+h*math.sin(PI*i/n),z0+(z1-z0)*i/n) for i in range(n+1)]
plank(q_(-14.6,3.2,-18,-18,.10,.85,1.5),2.6); plank(q_(12.8,31.4,-18,-18,.85,.10,1.5),2.6); tree(6.4,-20.4,7.6,3.4,3,gy(6.4,-20.4),0,n=200); bush(11,-16.4,.9,gy(11,-16.4),3,4,False); rocks([(4,-15.6,1.2,1.),(11.8,-20,1.7,.4)],'rockG'); surfg('isle',4,12,-20.6,-15.4)
WL = random.Random(3)
for i in range(46):
    a = WL.random()*PI2; r = WL.uniform(.95,1.05); x, z = 8+math.cos(a)*21.5*r, -18+math.sin(a)*14.4*r
    if abs(z+18) < 2.6: continue
    reeds(x,z,7,i) if i%3 else tuft(x,z,14,1.1,0,i)
for i in range(40): # lily pads
    a = WL.random()*PI2; r = WL.uniform(.55,.93); x, z = 8+math.cos(a)*21.5*r, -18+math.sin(a)*14.4*r
    if abs(z+18) < 2 or gy(x,z) > -.3: continue
    s = WL.uniform(.28,.5); k = 14; quads([(x,-.12,z)]+[(x+math.cos(b)*s,-.12+.02*(j%2),z+math.sin(b)*s) for j, b in enumerate([i+.25+j*(PI2-.5)/(k-1) for j in range(k)])],[(0,j+2,j+1) for j in range(k-1)],'lily')
    if i%4 == 0: [quads([(x,-.1,z),(x+math.cos(b-.35)*.13,.04,z+math.sin(b-.35)*.13),(x+math.cos(b)*.2,.13,z+math.sin(b)*.2),(x+math.cos(b+.35)*.13,.04,z+math.sin(b+.35)*.13)],[(0,1,2,3),(3,2,1,0)],('petP','petW')[i%8 == 0]) for b in [j*PI2/7 for j in range(7)]]
board('lake',-19.6-2.6,-12.6,-PI/2,4.6); panel_('pFlamingo',-21.6,-15.6,-PI/2) if False else panel_('pFlamingo',4.6,1.9-.9,0) if False else panel_('pFlamingo',-7.6,3.2,0); board('lake',8,7.0,0,5.0,2.6) if False else None
fl_ = [(-4.5,-27.6),(-2.4,-28.8),(-.6,-27.4),(-6.4,-25.8),(1.6,-29.4),(-3.6,-25.4),(3.8,-28.6),(-1.8,-30.4),(20.6,-9.4),(22.4,-10.8),(18.6,-7.8),(24.0,-8.6),(5.4,-21.4),(10.6,-15.4)]; many('flamingo flamingoDrink flamingo flamingo',fl_,.95,3)
for i, (n, x, z, a) in enumerate((('duck',0,-9,.4),('duckling',.9,-9.6,.5),('duckling',1.6,-9.2,.6),('duckling',2.3,-9.8,.5),('duck',14,-26,2.),('duck',12.6,-27,1.),('duckling',13.4,-28,1.2),('goose',20,-22.6,-1.),('goose',21.6,-21.4,-.8),('duck',-8,-13,1.),('pelican',18,-26.6,-.6),('kayak',9.6,-7.6,1.2),('kayak',12.4,-8.6,.8),('otter',-4,-13.6,.4),('duck',4,-26,.2),('goose',-9.6,-21.6,1.4),('duckling',-7.4,-12.2,1.),('beachball',25,-20.6,0))): fix(n,x,-.24,z,a,.95)
many('goose goose capybara capybara pelican pelican duck duckling duckling frog frog',[(-12.8,-26.6,.6),(-14.2,-24.8,1.),(25.6,-27.8,-.6),(27.4,-26,-.9),(29.2,-11,-1.2),(28,-8.6,-.6),(-13.4,-11.6,.4),(-12.6,-10.8,.5),(-11.8,-10,.6),(16.2,-1.6+-1.,.2),(6.4,-17,1.)])
plank([(7,.12,-1.0),(7,.12,-7.4)],2.2,False,'deckX'); [rod((7+s*1.0,-1,z),(7+s*1.0,.7,z),.11,'darkY',7) for s in (-1,1) for z in (-7.2,-4.4)]; fix('lifebuoy',6.4,.13,-6.6,0); surfg('shore0',-14,-9,-30,-23); surfg('shore1',26,31,-29,-22)
# tiger temple: broken walls, columns and a stepped shrine
fence([(-92,11.4),(-59,11.4),(-59,-14),(-92,-14)],'bam',[(0,12,3.4),(1,18,3.2)],True,1.25); board('tigers',-80,12.2,0,6.0,3.4); panel_('pTiger',-73,12.4,0); panel_('pTiger',-58.2,3,PI/2); face('quiet',-86,1.4,11.62,0,1.3)
tcx, tcz = -83.5, -2.; ty0 = 0.
for i in range(5): h = i*1.05; w = 6.4-i*1.05; [hewn((tcx+u,gy(tcx,tcz)+h+.45,tcz),(b-a-.03,1.12,w*2),'ruin',i*31+j,.08,1,.05) if i < 5 else None for j, (a, b) in enumerate(rows_ if False else [(-w+k*(2*w/5),-w+(k+1)*(2*w/5)) for k in range(5)]) for u in [(a+b)/2]]; solid(tcx-w,tcx+w,gy(tcx,tcz)+h-.4,gy(tcx,tcz)+h+1.0,tcz-w,tcz+w)
b_ = gy(tcx,tcz); [bx(tcx+6.4-i*.42,tcx+6.9-i*.42+.0,b_-.3,b_+.42*(i+1)-.0,tcz-1.5,tcz+1.5,'ruin',.05) for i in range(12)]; bt = b_+5.2
[ (bx(tcx+a*1.8-.32,tcx+a*1.8+.32,bt,bt+2.6,tcz+b*1.6-.32,tcz+b*1.6+.32,'ruin',.06)) for a in (-1,1) for b in (-1,1)]; bx(tcx-2.6,tcx+2.6,bt+2.6,bt+3.1,tcz-2.4,tcz+2.4,'ruin',.1); [bx(tcx-2.2+i*.55,tcx+2.2-i*.55,bt+3.1+i*.5,bt+3.62+i*.5,tcz-2.0+i*.5,tcz+2.0-i*.5,'ruin',.08) for i in range(4)]; fix('tigerRest',tcx+.2,bt+.02,tcz,1.5)
for i, (x, z, h) in enumerate(((-72,-10.6,4.2),(-68.6,-10.6,2.4),(-65.2,-10.6,4.4),(-61.8,-10.6,3.2),(-72,7.6,3.6),(-68,8.4,1.4),(-64,8.2,4.0))): # columns
    y = gy(x,z); bx(x-.75,x+.75,y-.3,y+.35,z-.75,z+.75,'ruin',.08); [hewn((x,y+.35+k*.9+.45,z),(1.0-.02*k,.9,1.0-.02*k),'ruin',i*17+k,.16,1,.05,.1*k) for k in range(int(h/.9))]; solid(x-.5,x+.5,y,y+.35+int(h/.9)*.9,z-.5,z+.5); h > 3.9 and bx(x-.8,x+.8,y+.35+int(h/.9)*.9,y+.7+int(h/.9)*.9,z-.8,z+.8,'ruin',.08)
y = gy(-70,-10.6)+.7+3.6; hewn((-66.9 if False else -68.6,y+.0,-10.6),(8.4,.7,1.3),'ruin',5,.12,1,.08); solid(-72.8,-64.4,y-.35,y+.35,-11.25,-9.95)
for x0, x1, z, h in ((-90.6,-86,8.6,2.2),(-79,-75.6,8.8,1.3)): [hewn(((a+b)/2,gy(x0,z)+k*.7+.3,z),(b-a-.02,.7,.9),'ruin',int(k*9+a*3),.09,1,.06) for k in range(int(h/.7)+1) for a, b in [(x0+(x1-x0)*j/4+.0,x0+(x1-x0)*(j+1)/4) for j in range(4-k%2)]]; solid(x0,x1,gy(x0,z)-.3,gy(x0,z)+h+.3,z-.45,z+.45)
pond_water(-83,-9,5.2,3,'waterG'); rocks([(-77.6,-10.6,1.7,.3),(-88.6,-12,1.7,1.),(-62.4,-3,2.3,2.),(-90,2.6,2.3,.5),(-74.4,3.8,1.2,1.2)],'rockM')
for i, (x, z, n, h) in enumerate(((-90.4,-7,12,7.),(-78,-12.6,10,6.4),(-61,-7.4,9,6.),(-61.4,8.8,12,7.),(-75,10,8,5.4),(-91,10,9,6.2),(-60.8,3,8,5.6))): bamboo(x,z,n,h,i+1,1.1)
for i, (x, z) in enumerate(((-70,-2),(-88.8,-4.6),(-66,4.8),(-77,-6.8),(-81,7.6),(-63,-12))): broad(x,z,11,1.9,i,(0,1)[i%2],None,.3,.5)
palm(-86.4,-12.4,7,.1,1.,71,n=14); palm(-64.6,1.2,8,.1,3.,72,n=14); tree(-73,-5.4,8,3.2,14,gy(-73,-5.4),1,n=190)
many('tiger tiger tigerRest tigerWhite tigerWhite tigerCub tigerCub tigerCub snowLeopard snowLeopard leopard tigerRest',[(-68,-6.4,.8),(-73.6,.4,.4),(-65.4,-7.6,.2),(-76.4,-3,1.2),(-70.6,5.4,.3),(-71.4,-2.4+-1.4,.5),(-69.4,1.8,1.),(-67.6,2.6,2.),(-86.4,6.4,.6),(-89.4,-.6,1.2),(-61.8,-.4,-.8),(-79.4,-10.2,.2)]); many('meatBowl tyreSwing tyre',[(-66.6,9.6,0),(-76.6,6,.4),(-72.4,-7.6,1.)]); surfg('tig0',-76,-61,-9,7); surfg('tig1',-91,-86,3,8)
# panda garden
fence([(-50,11.4),(-22,11.4),(-22,-13),(-50,-13)],'bam',[(0,14,3.6),(3,11,3.2)],True,1.2); board('pandas',-42,12.2,0,5.4,3.2); panel_('pPanda',-31.6,12.4,0); panel_('pPanda',-50.9,-4,-PI/2); face('po5',-46.6,1.9,11.6,0,1.2)
mgx, mgz = -36, 10.2; f = Field((-4.6,-.5,-.9),(4.6,5.6,.9),.13); f.put(sbox((0,2.2,0),(4.2,2.6,.42),.1),0); f.put(ell((0,2.0,0),(1.95,1.95,9)),0,cut=True) ; f.put(sbox((0,.2,0),(1.2,.5,3),0),0,cut=True); put(f,'plW',(mgx,gy(mgx,mgz)-.1,mgz),0,.05,.26); gable(mgx-4.3,mgx+4.3,mgz-.5,mgz+.5,gy(mgx,mgz)+4.65,.5,'roofG','x',.45)
px, pz = -44, -7.; pb = gy(px,pz); bx(px-3.4,px+3.4,pb-.4,pb+.45,pz-3.4,pz+3.4,'stone',.06); [bx(px+3.4+.4*i,px+3.8+.4*i,pb-.4,pb+.3-.15*i,pz-1.4,pz+1.4,'stone',.03) for i in range(2)]
def pagoda_roof(y, r, h): # four curved sides
    n = 6; P = lambda s, t, k: None
    for q in range(4):
        a = q*PI/2; R2 = lambda u, v: (px+u*math.cos(a)+v*math.sin(a), pz-u*math.sin(a)+v*math.cos(a)); vs = []; fs = []
        for i in range(n+1): t = i/n; rr = r*(1-t*.86); yy = y+h*t**1.55; [vs.append((R2(rr*s,rr)[0],yy+.42*abs(s)**3*(1-t)**3,R2(rr*s,rr)[1])) for s in (-1,-.6,-.2,.2,.6,1)]
        for i in range(n):
            for j in range(5): fs.append((i*6+j,i*6+j+1,i*6+j+7,i*6+j+6))
        quads(vs,fs,'roofR'); quads([(x_,y_-.16,z_) for x_, y_, z_ in vs],[f_[::-1] for f_ in fs],'red')
    solid(px-r*.9,px+r*.9,y-.1,y+h*.3,pz-r*.9,pz+r*.9); solid(px-r*.55,px+r*.55,y+h*.3,y+h*.62,pz-r*.55,pz+r*.55)
[(rod((px+a*2.8,pb+.45,pz+b*2.8),(px+a*2.8,pb+3.9,pz+b*2.8),.19,'red',10), solid(px+a*2.8-.18,px+a*2.8+.18,pb,pb+3.9,pz+b*2.8-.18,pz+b*2.8+.18)) for a in (-1,1) for b in (-1,1)]; bx(px-3.2,px+3.2,pb+3.7,pb+4.0,pz-3.2,pz+3.2,'redX',.05); pagoda_roof(pb+3.9,4.7,1.7); bx(px-1.9,px+1.9,pb+4.9,pb+6.6,pz-1.9,pz+1.9,'plW',.03); [bx(px+a*1.9-.1,px+a*1.9+.1,pb+4.9,pb+6.6,pz+b*1.9-.1,pz+b*1.9+.1,'red',.0,False) for a in (-1,1) for b in (-1,1)]; pagoda_roof(pb+6.5,3.3,2.0); turned([(0,0),(.3,.1),(.16,.5),(.26,.8),(.05,1.4),(0,1.6)],px,pb+8.3,pz,'gold',14); [ (rod((px+a*3.6,pb+4.2,pz+b*3.6),(px+a*3.6,pb+3.7,pz+b*3.6),.015,'black',4), sphere(.26,px+a*3.6,pb+3.45,pz+b*3.6,'lampR',(1,1.15,1),12)) for a in (-1,1) for b in (-1,1)]; fix('panda',px,pb+.47,pz,1.5); SURF.append(dict(n='pagoda',y=round(pb+.46,3),r=[px-2.4,px+2.4,pz-2.4,pz+2.4],h=3.))
pond_water(-30,6.4,4.4,2.6,'water'); plank(q_(-30,-30,9.4,3.4,gy(-30,9.4)+.1,gy(-30,3.4)+.1,.9,7),1.7,True,'redX')
for i, (x, z, n, h) in enumerate(((-48.6,9.8,11,7.),(-24,9.6,10,6.6),(-23.6,-11.4,12,7.4),(-34,-11.6,10,7.),(-48.6,-11.8,9,6.),(-24,-3,9,6.6),(-38.4,-11.8,8,6.4),(-48.8,1.4,8,6.),(-24.4,3.6,7,5.6))): bamboo(x,z,n,h,30+i,1.2)
tree(-27.6,-7.6,6.2,2.6,5,gy(-27.6,-7.6),3,n=200); tree(-40.8,6.4,5.8,2.4,8,gy(-40.8,6.4),3,n=180); rocks([(-33.8,3.6,1.7,.4),(-26.6,8.4,1.2,1.),(-37,-8,1.7,2.),(-46,3.6,1.7,.2),(-31,-9.6,1.2,1.)],'rockG'); [bush(x,z,.8,gy(x,z),h,i,False,50) for i, (x, z, h) in enumerate(((-26,1,3),(-39,-3,1),(-46.6,6.6,3),(-33,-6.4,1)))]
cpx, cpz = -31.4, -3.; cb = gy(cpx,cpz); deck(cpx-1.6,cpx+1.6,cb+2.4,cpz-1.4,cpz+1.4,[]); deck(cpx+1.6,cpx+4.2,cb+1.3,cpz-1.,cpz+1.,[]); [rod((cpx+a,cb-.2,cpz+b),(cpx+a,cb+3.6,cpz+b),.13,'bark',7) for a in (-1.5,1.5) for b in (-1.3,1.3)]; fix('redPanda',cpx,cb+2.43,cpz,.6); fix('redPanda',cpx+3,cb+1.33,cpz,1.); fix('pandaWalk',cpx-.4,cb,cpz+2.6,.8,.9)
many('panda panda pandaWalk panda pandaWalk redPanda redPanda panda bambooPot bambooPot',[(-37.6,1.8,.4),(-35.6,3.4,.1),(-41.6,.6,.9),(-28.4,-10.6,.3),(-36.6,-4.6,-.6),(-25.6,-8.6,-.8),(-41.4,-11.4,.4),(-45.4,9,.2),(-40,11-.6,0),(-32,11-.6,0)]); surfg('pan0',-42,-33,-3,7); surfg('pan1',-39,-27,-12,-8)
# petting farm
board('farm',-51.2,30,PI/2,5.4,3.0); board('farm',-72,18.9,0,5.6,3.0) if False else board('farm',-76,18.8,0,5.4,3.0); fence([(-92,20),(-52,20),(-52,75),(-92,75)],'pad',[(0,20,3.6),(1,10,3.6),(1,38,3.4)],True,1.15)
fence([(-90.6,21.6),(-74.6,21.6),(-74.6,34),(-90.6,34)],'pad',[(1,9.4,2.6),(2,6,2.6)],True,1.1); fence([(-70,22),(-55,22),(-55,31),(-70,31)],'pad',[(2,8,2.6)],True,1.1); fence([(-70,37.6),(-55,37.6),(-55,48.6),(-70,48.6)],'pad',[(0,8,2.6),(3,5,2.6)],True,1.1); face('feed',-70.6,1.5,34.6-.2,0,1.4) if False else None
bx0, bx1, bz0, bz1 = -90,-72,52.6,70; room(bx0,bx1,bz0,bz1,6.4,'redY','woodX','dirt',{'n':[(6.4,11.6,0,5.0)],'e':[(6,10,0,4.2)],'s':[(2.4,5,2,4,'whiteX'),(13,15.6,2,4,'whiteX')],'w':[(3,5.6,2,4,'whiteX'),(11.8,14.4,2,4,'whiteX')]},'woodZ',.4)
for a, b, r in ((bx0,bx0+4.2,3.4),(bx1-4.2,bx1,3.4)): pass
gw = 9.; gb = 6.3 # gambrel roof
for s in (-1,1):
    for (u0, v0), (u1, v1) in (((gw+.7,gb-.5),(gw-3.2,gb+3.6)),((gw-3.2,gb+3.6),(0,gb+5.6))): L = math.hypot(u1-u0,v1-v0); a = math.atan2(v1-v0,u0-u1); tb((-81+s*(u0+u1)/2,(v0+v1)/2+.1,(bz0+bz1)/2),(L+.1,.2,bz1-bz0+1.6),(0,0,-s*a),'corr',.02)
for z, e in ((bz0,-1),(bz1,1)): p = [(-81-gw,gb,z),(-81+gw,gb,z),(-81+gw-3.2,gb+3.6,z),(-81,gb+5.6,z),(-81-gw+3.2,gb+3.6,z)]; quads(p if e > 0 else p[::-1],[(0,1,2,3,4)],'redY'); solid(-81-gw+3.2,-81+gw-3.2,gb,gb+3.4,z-.15,z+.15); s = Side('s' if e > 0 else 'n',bx0,bx1,bz0,bz1); s.bx(7.6,10.4,gb+.9,gb+3.3,.0,.12,'darkY',.02); [s.bx(q0,q1,y0,y1,.05,.2,'whiteX',.02) for q0, q1, y0, y1 in ((7.4,7.6,gb+.7,gb+3.5),(10.4,10.6,gb+.7,gb+3.5),(7.4,10.6,gb+.7,gb+.9),(7.4,10.6,gb+3.3,gb+3.5))]
s = Side('n',bx0,bx1,bz0,bz1); [s.bx(a,b,0,5.2,0,.14,'whiteX',.02) for a, b in ((6.1,6.4),(11.6,11.9))]; s.bx(6.1,11.9,5.0,5.3,0,.14,'whiteX',.02)
for u0, u1 in ((2.6,6.0),(12.0,15.4)): s.bx(u0,u1,.1,4.9,.12,.26,'redX',.02,True); [s.bx(a,b,c,d,.26,.32,'whiteX',0) for a, b, c, d in ((u0,u1,.1,.3),(u0,u1,4.7,4.9),(u0,u0+.2,.1,4.9),(u1-.2,u1,.1,4.9),(u0,u1,2.4,2.6))]
[bx(-89.4,-83,AF,AF+1.25,z-.07,z+.07,'woodX',.02) for z in (57.4,61.8,66)]; bx(-89.5,-74,3.7,3.9,65,69.5,'woodX',.03); ramp(-79,-74,0,0,0,0) if False else None
for i in range(11): bx(-73.9-.42*(i+1)-.0+0*i,-73.9-.42*i,AF,AF+(11-i)*.0+.33*(i+1),63.2,64.9,'woodX',.0,False) if False else None
tilted((-76.4,2.0,64.1),(5.4,.2,1.6),(0,0,-.72)) if False else ramp(-74.6-5.2,-74.6,.175,3.9,63.2,64.9,'woodX') if False else None
for i in range(11): bx(-82.4+i*.42,-82.4+(i+1)*.42,AF,AF+(3.9-AF)*(i+1)/11,63.3,64.9,'woodX',.0,False)
tilted((-80.1,2.0,64.1),(math.hypot(4.6,3.72)+.1,.2,1.6),(0,0,math.atan2(3.72,4.6))); surfg('barn',-82,-74,54,62); SURF.append(dict(n='loft',y=3.92,r=[-89,-74.4,65.6,69.2],h=2.3)); [hang(x,6.1,4.8,z,.4,'red',380) for x, z in ((-86,60),(-77,58))]; many('cow cow pony',[(-86.6,59.6,1.5),(-86.8,55.2,1.5),(-86.4,64,1.5)]); [fix('haybale',x,3.92,z,a) for x, z, a in ((-88,67,.2),(-88,68.8,.1),(-86,67.6,1.5),(-77,68,.4))]; many('haybale haybale trough churn churn grainSack',[(-74,55.4,.3),(-74.2,57.4,1.4),(-88.4,69-.4,1.5),(-83.4,53.6,0),(-82.4,53.8,1.),(-74,61.6,-1.2)])
# windmill, silo, tractor
wx, wz = -57.6, 66.; wy = gy(wx,wz); [turned([(3.0-i*.32,0),(3.0-(i+1)*.32,1.5)],wx,wy+i*1.5-.1,wz,('plW','whiteX')[i%1],20) for i in range(5)]; turned([(1.7,0),(1.75,.3),(1.2,1.3),(.4,1.9),(0,2.0)],wx,wy+7.3,wz,'roofR',20); cylsolid(wx,wz,2.5,wy-.2,wy+4); cylsolid(wx,wz,1.8,wy+4,wy+8.6); s_ = Side('n',wx-1,wx+1,wz-2.86,wz); s_.bx(.35,1.65,0,2.5,-.3,.12,'darkY',.04); turned([(3.5,0),(3.7,0),(3.7,.12),(3.5,.12),(2.0,.12)],wx,wy+3.6,wz,'woodX',24); [rod((wx+math.cos(a)*3.55,wy+3.7,wz+math.sin(a)*3.55),(wx+math.cos(a)*3.55,wy+4.7,wz+math.sin(a)*3.55),.05,'whiteY',5) for a in [i*PI/8 for i in range(16)]]; hy = wy+7.6; rod((wx,hy,wz-1.2),(wx,hy,wz-2.6),.2,'darkZ',8)
for k in range(4): # sails
    a = k*PI/2+.35; ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux; p = lambda r, w: (wx+ux*r+vx*w, hy+uy*r+vy*w, wz-2.55); rod(p(0,0),p(5.6,0),.10,'darkY',6,.05); [rod(p(1.2,w),p(5.4,w),.035,'woodY',5) for w in (.05,1.2)]; [rod(p(r,0),p(r,1.2),.03,'woodY',4) for r in [1.2+j*.6 for j in range(8)]]; quads([p(1.2,.1),p(5.4,.1),p(5.4,1.2),p(1.2,1.2)],[(0,1,2,3),(3,2,1,0)],'sail')
sx_, sz_ = -68.6, 62.; turned([(0,0),(2.1,0),(2.1,9),(1.8,10),(1.1,10.8),(0,11.1)],sx_,0,sz_,'corr',22); cylsolid(sx_,sz_,2.05,0,10); [rod((sx_+1.0*s,0,sz_-2.2),(sx_+1.0*s,9.4,sz_-2.2),.04,'steel',5) for s in (-.3,.3)]; [turned([(2.1,0),(2.18,.06),(2.1,.12)],sx_,y,sz_,'steel',22) for y in (1.5,3.5,5.5,7.5)]
def tractor(x, z, a): # small, red, old
    n0 = len(OB); y = gy(x,z)
    bx(-1.0,2.3,.95,1.75,-.55,.55,'red',.14,False); bx(-1.9,-.7,.8,1.3,-.8,.8,'red',.1,False); bx(-1.7,-1.0,1.3,1.6,-.4,.4,'black',.08,False); bx(-1.75,-1.6,1.6,2.1,-.4,.4,'black',.06,False); rod((-.6,1.6,0),(-.95,2.1,0),.05,'black',6); [rod((1.4,1.7,.2),(1.4,2.7,.2),.07,'steel',8), bx(2.28,2.36,1.0,1.65,-.4,.4,'steel',.02,False)]; [sphere(.13,2.3,1.5,s*.42,'lampW',n=10) for s in (-1,1)]
    for s in (-1,1):
        for u, r, w in ((-1.3,.98,.42),(1.7,.55,.28)): v = s*(.95 if u < 0 else .75); o = spin([(r*.5,-w/2),(r*.94,-w/2),(r,-w/4),(r,w/4),(r*.94,w/2),(r*.5,w/2)],0,0,0,'rub',22); o.transform(Matrix.Rotation(PI/2,4,'X')); o.location = g(u,r,v); OB.append(o); rod((u,r,v-w*.4),(u,r,v+w*.4),r*.52,'yellow',16)
        bx(-2.0,-.6,1.95,2.05,s*.95-.28,s*.95+.28,'red',.03,False)
    R3 = Matrix.Rotation(a,4,'Z')
    for o in OB[n0:]: o.data.transform(R3@Matrix.Translation(o.location)); o.location = g(x,y,z)
    tilted((x,y+.9,z),(4.2,1.8,2.2),(0,a,0))
tractor(-64.6,54.4,.5); board('nofeed',-62,20.5,0,1.0) if False else None
bx(-91,-86,0,3.0,24,30,'woodX',.05) if False else None; room(-91,-86,24,30,3.4,'woodX','woodX','straw',{'e':[(1.6,4.4,0,2.6)]},'woodX',.25); gable(-91,-86,24,30,3.35,1.4,'corrR','z',.5,'woodX') # goat shed
hx, hz = -57.6, 54.6; hy_ = gy(hx,hz); [bx(hx+a-.07,hx+a+.07,hy_-.2,hy_+.9,hz+b-.07,hz+b+.07,'darkY',.01,False) for a in (-1.6,1.6) for b in (-1.0,1.0)]; bx(hx-1.8,hx+1.8,hy_+.8,hy_+.9,hz-1.2,hz+1.2,'woodX',.02); bx(hx-1.8,hx+1.8,hy_+.9,hy_+2.2,hz+.1,hz+1.2,'redX',.03); gable(hx-1.8,hx+1.8,hz-1.2,hz+1.2,hy_+2.2,.8,'corr','x',.25,'redX',.1); tb((hx-2.7,hy_+.42,hz-.6),(2.0,.08,.7),(0,0,.44),'woodX',.01) # hen house
pond_water(-62,34,3.4,2.4,'waterG'); fix('duck',-62.6,-.24,34.2,.6); fix('duckling',-61.4,-.24,33.6,.9); fix('goose',-60.6,-.24,34.8,-1.)
for x, z, h, r, s in ((-54.4,34.4,6.4,2.8,1),(-90,38.6,7,3.0,2),(-72,37.4,6.2,2.6,3),(-54.4,58.4,6.6,2.8,4),(-90,73,6.4,2.6,5),(-66,72.6,6.4,2.8,6)): tree(x,z,h,r,s+20,gy(x,z),(0,1)[s%2],n=190)
for i in range(6): # rows of vegetables
    for j in range(9): x, z = -88.6+j*1.5, 40.2+i*1.25; broad(x,z,7,.62,i*9+j,(0,1)[i%2],None,.42,.08) if (i+j)%3 else sphere(.24,x,gy(x,z)+.16,z,('orange','petR')[i%2],(1,.8,1),12)
bx(-89.6,-75.6,-.3,.10,39.5,39.62,'darkX',.0,False); [rod((-82,gy(-82,46.6)-.2,46.6),(-82,gy(-82,46.6)+2.4,46.6),.07,'darkY',6), rod((-83,gy(-82,46.6)+1.7,46.6),(-81,gy(-82,46.6)+1.7,46.6),.06,'darkX',6), sphere(.3,-82,gy(-82,46.6)+2.5,46.6,'sail',n=14), turned([(.55,0),(.5,.05),(.24,.08),(.2,.45),(0,.5)],-82,gy(-82,46.6)+2.65,46.6,'straw',16), bx(-82.45,-81.55,gy(-82,46.6)+1.0,gy(-82,46.6)+2.0,46.45,46.75,'clothB',.1,False)]
many('cow cow buffalo cow sheep sheep sheep sheep goat goat goat pig pig piglet piglet piglet pony donkey llama llama rabbit rabbitWhite rabbit rabbitWhite chicken chicken chickenWhite chickenWhite chicken goose sheep goat pig pony',[(-86,31.6,.8),(-80,24.6,.4),(-83.4,28.6,-1.),(-77.4,31.4,2.),(-67.6,24.6,.6),(-64.4,28,.2),(-60.6,25,-.6),(-57.4,28.4,.9),(-79,28.6,.3),(-88.6,23,1.2),(-84,23.4,.5),(-67.6,40.4,.6),(-63,45.6,1.),(-65.4,42.4,.4),(-64.2,43,.8),(-66.4,44.6,1.6),(-58.4,40.6,-.6),(-57.4,45.4,-1.),(-69,33.6,.4),(-66,34.6,.8),(-57,33.6,.3),(-55.6,36,.9),(-58.4,35.4,2.),(-59.6,57.6,.2),(-55.8,53.6,.4),(-60.2,54.8,1.),(-59.6,52.4,.3),(-55.4,56.6,2.),(-61.6,58.4,1.),(-71.4,45,.6),(-59.6,29.6,.3),(-76.4,38,.2),(-60.6,47,.3),(-86.4,49.8,1.)]); many('trough trough wheelbarrow churn grainSack pumpkin pumpkin sunflowers sunflowers crateApples haybale haybale nestEggs',[(-79,32.6,1.57),(-58,24,1.57),(-73.6,49.8,.6),(-71.6,54,.2),(-71.2,56,.8),(-74,43,.1),(-74.4,41.6,1.),(-91-.0+1,47,.2),(-90,49,.6),(-70.6,50.4,.3),(-66,65.4,.4),(-64,66.6,1.2),(-57.6,56.8,0)]); surfg('farm0',-84,-73,46,51.6); surfg('farm1',-70,-62,50,60); surfg('farm2',-70,-55,22.6,30.6); surfg('farm3',-70,-55,38.4,48); surfg('farm4',-89.6,-75.4,22.4,33.4); surfg('farm5',-90,-56,71.4,74.4)
# crocodile creek with a boardwalk
fence([(-44,54),(-20,54),(-20,41),(-44,41)],'rope',[(0,3,3.),(1,2.2,2.8),(3,2.6,2.8)],True,1.15); board('croc',-32,55.0,0,5.0,3.0); panel_('pCroc',-25.4,55.0,0); pond_water(-32,47.6,9.4,4.7,'waterG'); plank([(-41.6,gy(-41.6,52)+.12,52),(-38.6,.5,48.6),(-32,.75,46.4),(-25.6,.5,48.0),(-22.2,gy(-22.2,52)+.12,52)] if False else [(-43.6+.6,gy(-43,43.2)+.14,43.2),(-37,.62,45.0),(-30,.62,48.4),(-24.4,.62,47.2),(-20.8,gy(-20.8,43.6)+.14,43.6)],2.2,True)
[reeds(-32+math.cos(a)*9.3,47.6+math.sin(a)*4.6,9,i+90) for i, a in enumerate((.4,1.2,1.9,2.6,3.6,4.4,5.1,5.8))]; rocks([(-42,46,1.7,.3),(-23,51,1.7,1.),(-40,52,1.2,2.)],'rockM'); palm(-42.4,50,7,.12,.4,81,n=13); palm(-21.6,49.8,6.4,.12,2.4,82,n=13); broad(-36,52.6,10,1.6,3); broad(-27,42,10,1.6,4)
many('crocodile crocodile crocodile crocBaby crocBaby crocBaby',[(-38,51.6,.6),(-28.6,51.6,-.5),(-33,42.8,1.),(-35.6,51.2,.4),(-31,52,.9),(-26,51,.2)]); fix('crocodile',-35.4,-.44,49.4,1.4); fix('crocodile',-28.4,-.46,45.4,-1.2); fix('frog',-33.4,-.1,46,.3,.6); surfg('croc0',-42,-23,50.6,53.4)
# meerkats and giant tortoises
def ringfence(x, z, r, s, gate, h=1.1, n=16): P = [(x+math.cos(a)*r,z+math.sin(a)*r) for a in [i*PI2/n+gate+PI/n*3 for i in range(n-1)]]; fence(P,s,(),False,h)
ringfence(-11,28,6.0,'glass',0.); board('meerkats',-5.4-.2,22.4,PI/2,3.8,2.4); rocks([(-13,26,1.7,.4),(-8.4,30.6,1.2,1.),(-12.4,31.2,1.2,2.)]); an('tyre',-8.6,25.4); [wire([(-11.6,gy(-11.6,28.6)-.1,28.6),(-11.2,gy(-11,28)+1.0,28.2),(-10.2,gy(-11,28)+1.5,27.6)],[.16,.12,.07],'bark',7,3)]
many('meerkat',[(-10.6,29,.4),(-12,28.4,-.6),(-9.4,27.4,1.),(-13.4,29.6,2.),(-14,27.6,.3),(-10,25,.6),(-11.6,24.2,.1),(-7.6,28.4,1.4),(-14.4,31,-.8),(-9.2,32,.2)]); surfg('meer',-15,-8,24.6,31.6)
ringfence(-11,43.6,5.6,'rock' if False else 'rope',0.); board('tortoise',-5.4-.2,37.8,PI/2,3.8,2.4); many('tortoiseGiant tortoiseGiant tortoiseGiant tortoiseGiant melon crateLettuce iguana',[(-12.4,42.4,.6),(-9,45,.2),(-13.6,45.4,1.2),(-9.6,41.4,-.7),(-11,43.6,0),(-7.6,43.4,.4),(-13.6,40.6,.6)]); [tuft(-11+math.cos(i*2.4)*4.4,43.6+math.sin(i*2.4)*4,8,.5,1,i) for i in range(12)]; palm(-14.8,48,5.4,.1,1.,83,n=12) if False else None; surfg('tort',-15,-8,40.6,46.6)
# outback
fence([(53,43.6),(92,43.6),(92,16.4),(53,16.4)],'log',[(0,26,3.6),(2,18,3.6),(3,13.6,3.6)],True,1.2); board('outback',70,15.4,PI,5.6,3.2); board('outback',74,44.6,0,5.6,3.2); panel_('pKanga',64,15.2,PI); panel_('pKoala',80,15.2,PI); panel_('pKoala',66,44.8,0)
def uluru(): f = Field((-9.5,-1.,-5.2),(9.5,7.6,5.2),.27); f.put(ell((0,.6,0),(8.2,5.4,4.1)),0); f.put(ell((-3.6,.4,.6),(4.6,4.2,3.8)),1.6); f.put(ell((4.6,.2,-.4),(3.8,4.4,3.4)),1.6); f.put(ell((-1,1.0,4.0),(1.7,1.7,2.4)),.4,cut=True); f.put(ell((5.4,1.,3.2),(1.2,1.4,1.8)),.4,cut=True); f.add(lambda x,y,z: np.sin(x*2.0+fbm(x*.3,y*.2,z*.3,3,2)*7)*.17*np.clip(y/1.5,0,1)+(fbm(x*.7,y*.7,z*.7,8,3)-.5)*.5); return f.ground(-.8)
put(uluru(),'rockO',(80.6,gy(80,31)-.6,31),.25,.06,.42)
def gum(x, z, h, seed): # a pale eucalyptus, thin crown in tufts
    R = random.Random(seed); y = gy(x,z); wire([(x,y-.3,z),(x+.2,y+h*.35,z),(x-.1,y+h*.6,z+.2)],[.38,.27,.2],'barkG',9,3); B = []
    for i in range(6): a = i*2.4+seed; q = R.uniform(1.0,2.6); e = (x+math.cos(a)*q,y+h*R.uniform(.70,1.0),z+math.sin(a)*q); wire([(x,y+h*(.38+.04*i),z),(x+math.cos(a)*q*.6,y+h*.62,z+math.sin(a)*q*.6),e],[.14,.10,.05],'barkG',6,3); B.append((*e,R.uniform(.8,1.25)))
    foliage(B,120,.8,0,seed,.62,.72); solid(x-.28,x+.28,y,y+h*.62,z-.28,z+.28)
for i, (x, z, h) in enumerate(((57,20.6,7.6),(62.4,24,8.4),(58.4,39.6,7.2),(88.6,20.4,8.2),(89.4,39.4,7.6),(68.6,40.6,8.),(74,19.6,6.8),(54.8,30,7.))): gum(x,z,h,i+2)
for x, z, y, a in ((57.3,20.9,2.6,.6),(62.6,24.4,3.4,.2),(58.2,39.9,2.4,-.4),(88.4,20.9,3.2,-.8),(68.4,40.2,2.9,2.8)): fix('koala',x,gy(x,z)+y,z+.35,a,.95)
many('koala koala',[(60,22.4,.5),(56.6,37.4,.9)]); many('kangaroo kangaroo kangaroo kangaroo kangaroo emu emu emu kangaroo camel camel',[(66,28,.6),(69.6,31.6,.2),(63.4,33,1.),(66.6,36.4,-.4),(60.4,29.4,.9),(76,39.6,.3),(79,40.6,.8),(83.4,41,-.6),(86,24.6,-.8),(71.6,23,.4),(75.4,24.4,.9)]); rocks([(66,20.6,1.7,.3),(90,29,2.3,1.),(60.6,36,1.2,2.),(72.6,36.4,1.7,.8),(86.4,37.6,1.7,2.)],'rockO'); [tuft(jr.uniform(54,91),jr.uniform(17.4,42.6),14,.75,4,i) for i in range(70)]
wpx, wpz = 90, 24.6-0; [rod((90+a*.9,gy(90,25)-.2,25+b*.9),(90+a*.25,gy(90,25)+7.,25+b*.25),.07,'steel',6) for a in (-1,1) for b in (-1,1)]; wy_ = gy(90,25)+7.1; [quads([(90+math.cos(a)*.3,wy_+math.sin(a)*.3,24.3),(90+math.cos(a-.1)*1.7,wy_+math.sin(a-.1)*1.7,24.45),(90+math.cos(a+.13)*1.7,wy_+math.sin(a+.13)*1.7,24.2)],[(0,1,2),(2,1,0)],'corr') for a in [i*PI/8 for i in range(16)]]; rod((90,wy_,24.2),(90,wy_,26.6),.05,'steel',6); solid(89.2,90.8,0,5,24.2,25.8); turned([(0,0),(1.9,0),(1.9,2.0),(0,2.1)],87,gy(87,28)-.1,28.6+-.4,'corr',20); cylsolid(87,28.2,1.85,0,gy(87,28)+1.9)
surfg('out0',55,72,25,41); surfg('out1',74,90,36.8,42.6); surfg('out2',64,86,17.4,24)
# northwoods
fence([(6,39.6),(45,39.6),(45,8),(6,8)],'log',[(0,12,3.6),(1,16,3.4),(2,20,3.6),(3,14,3.4)],True,1.2); fence([(26,39.6),(26,27),(26.4,20)],'log',[(0,6,3.)],False,1.2); board('woods',14,40.5,0,5.4,3.0); board('woods',30,7.0,PI,5.4,3.0); panel_('pBear',24,40.6,0); panel_('pWolf',34,40.6,0); panel_('pWolf',46,20,PI/2); panel_('pBear',4.9,26,-PI/2)
def den(): f = Field((-5.6,-.9,-3.8),(5.6,5.2,4.6),.22); [f.put(ell(c,r),.9) for c, r in (((-1,1.4,-.6),(4.2,2.7,2.7)),((2.6,1.0,.2),(2.6,2.2,2.6)),((-3.4,.6,1.),(1.8,1.6,1.8)))]; f.put(scap((-.6,.9,0),(-.6,.8,4.4),1.35),.4,cut=True); f.put(ell((-.6,1.2,-.4),(2.3,1.7,1.8)),.4,cut=True); return rockify(f,.35,21,1.4).ground(-.7)
DN = soft(den(),1); put(DN,'rockG',(13.6,gy(13.6,13)-.4,13.2),.15,.08,.36); put(DN,'rockG',(38.4,gy(38.4,12)-.4,12.6),-.3,.08,.36); pond_water(27,22.6,4.4,2.6,'water'); rocks([(22.4,21,1.7,.4),(31.6,24,2.3,1.),(28.6,19.4,1.2,2.),(8.4,34,2.3,.3),(42,27,1.7,1.4),(20,36,1.2,.6),(17,30,1.7,2.),(42.6,17,1.7,.2)],'rockG')
PN = []; wr = random.Random(12)
while len(PN) < 26:
    x, z = wr.uniform(7.4,43.8), wr.uniform(9.4,38.4)
    if all(math.hypot(x-a,z-b) > 3.0 for a, b in PN) and float(shore(np.array([x]),np.array([z]))[0]) > 1.4 and not (9 < x < 19 and 9 < z < 22) and not (33 < x < 43 and 9 < z < 19) and abs(x-26) > 1.2 and not (17 < x < 20 or 28 < x < 31.4 and z > 25): PN.append((x,z))
for i, (x, z) in enumerate(PN): pine(x,z,wr.uniform(6.4,10.8),wr.uniform(1.7,2.5),i,None,62)
wire([(16.4,gy(16,26)+.3,26),(18.8,gy(19,27)+.5,27),(21.6,gy(21,27.4)+.3,27.4)],[.36,.34,.28],'bark',9,3); tilted((19,gy(19,27)+.3,26.8),(5.4,.7,.7),(0,-.27,0)); [broad(wr.uniform(7,44),wr.uniform(9,38.6),9,.8,200+i,0,None,.16,.08) for i in range(34)]
many('bear bear bearUp bear bearUp wolf wolf wolfHowl wolf wolf fox fox fox stag stag doe doe doe moose moose owl otter otter bison',[(13.2,17.6,.2),(19,31.4,.6),(10,23,.9),(21,16,-.5),(15.4,24,.3),(35.4,18.4,-.3),(38.6,20.4,.2),(41.6,22.6,-.8),(33,22,.8),(36.6,33.4,.4),(29.4,34.6,.3),(31,37,-.4),(41.4,36,.9),(33.4,29,.5),(36.6,26.4,1.1),(38.8,30,.2),(31,30.6,-.6),(40.6,32.8,-.9),(10.6,29.6,.8),(12,36,.2),(43.6,11-.6,0),(24.4,24.6,.3),(29.6,20.4,-.4),(22.4,11.4,.4)]); y = gy(13.6,13); fix('bear',13.0,round(gy(13,13.6)-.02,2),12.4,.1); many('log stump stump mushrooms mushrooms mushrooms log beehive lantern',[(23,31,.4),(17.6,22,0),(34.6,15.6,0),(20.4,22.6,.3),(39.6,24,1.),(9,27,.6),(35,36.4,1.4),(24.2,34.6,0),(18,38,0)])
for x, z, n in ((8.4,20.4,'owl'),(24.4,14.4,'owlSnowy'),(32.6,33.4,'owl'),(43,20,'eagle'),(8,37,'eagle')): y = gy(x,z); rod((x,y-.3,z),(x,y+2.6,z),.24,'bark',9,.2); solid(x-.2,x+.2,y,y+2.58,z-.2,z+.2); fix(n,x,y+2.6,z,x,.95)
surfg('wood0',8,24,22,37); surfg('wood1',28,43,19,37); surfg('wood2',19,33,9.4,18)
