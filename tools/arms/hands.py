# The soldier's arm: the same finger bones as every hand in the game, dressed new: a knitted glove with a leather palm, rubber knuckles, a strap, the sleeve of a winter jacket
from base import *
def build():
    mat('glove',(54,58,56),.90); mat('glove2',(30,32,32),.92); mat('palm',(66,54,42),.72); mat('rubber',(24,24,25),.85); mat('polymer',(30,31,33),.65); mat('polyedge',(58,60,62),.55); mat('black',(20,20,22),.8); mat('g_guard',(36,38,40),.62); mat('g_sleeve',(142,146,140),.95); mat('g_sleeve2',(96,102,96),.95); mat('g_cuff',(46,49,47),.95); mat('g_tag',(188,120,44),.8)
    t = open(ROOT+'/tools/models/hand.py',encoding='utf8').read(); t = t.replace("['sleeve','orange','sleeve2']","['g_sleeve','g_tag','g_sleeve2']").replace("'cuff'","'g_cuff'").replace("'orange'","'g_guard'").replace("'cyan'","'g_tag'")
    G = {'__name__':'hand_ffa'}; exec(compile(t,'hand_ffa','exec'),G); a = G['build'](); a.name = 'SoldierArm'; return ['SoldierArm']
VIEWS = [((.30,-.30,.34),(0,-.02,.0)),((-.24,.12,-.36),(0,.02,0))]
