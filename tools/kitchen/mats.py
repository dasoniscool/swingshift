# Materials for the kitchen: every one is a small procedural colour recipe that gets baked into the props' shared texture.
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../models'); sys.dont_write_bytecode = True
import kit; from kit import *
def hx(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def rgba(h): return (*lin(hx(h)), 1)
class NT: # tiny node helper
    def __init__(s, m): s.t = m.node_tree; s.co = s.n('ShaderNodeTexCoord').outputs['Object']
    def n(s, k, **a):
        x = s.t.nodes.new(k)
        for q, v in a.items(): setattr(x, q, v)
        return x
    def link(s, a, b): s.t.links.new(a, b)
    def map(s, scale, src=None):
        x = s.n('ShaderNodeMapping'); s.link(src or s.co, x.inputs['Vector']); x.inputs['Scale'].default_value = scale if isinstance(scale, tuple) else (scale,)*3; return x.outputs[0]
    def noise(s, scale, detail=4, rough=.55, dist=0., stretch=(1,1,1)):
        x = s.n('ShaderNodeTexNoise'); s.link(s.map(tuple(scale*k for k in stretch)), x.inputs['Vector']); x.inputs['Scale'].default_value = 1; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist; return x.outputs[0]
    def vor(s, scale, stretch=(1,1,1), rnd=1.):
        x = s.n('ShaderNodeTexVoronoi'); s.link(s.map(tuple(scale*k for k in stretch)), x.inputs['Vector']); x.inputs['Scale'].default_value = 1; x.inputs['Randomness'].default_value = rnd; return x.outputs['Distance']
    def ramp(s, f, stops):
        x = s.n('ShaderNodeValToRGB'); s.link(f, x.inputs[0]); e = x.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = rgba(c) if isinstance(c, str) else (c, c, c, 1)
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, str): x.inputs[i].default_value = rgba(v)
            elif isinstance(v, (int, float)): x.inputs[i].default_value = v if i == 0 else (v, v, v, 1)
            else: s.link(v, x.inputs[i])
        return x.outputs[2]
    def math(s, op, a, b=0.):
        x = s.n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.link(v, x.inputs[i])
        return x.outputs[0]
    def axis(s, k, src=None): x = s.n('ShaderNodeSeparateXYZ'); s.link(src or s.co, x.inputs[0]); return x.outputs[k]
    def nz(s): g = s.n('ShaderNodeNewGeometry'); return s.axis(2, g.outputs['Normal'])
INFO = {} # name -> (roughness, metal)
def pm(name, fn, rough=.5, metal=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = NT(m); c = fn(t); b = m.node_tree.nodes['Principled BSDF']; e = t.n('ShaderNodeEmission')
    if isinstance(c, str): b.inputs['Base Color'].default_value = rgba(c); e.inputs[0].default_value = rgba(c)
    else: t.link(c, b.inputs['Base Color']); t.link(c, e.inputs[0])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; e.name = 'BAKE'; m.diffuse_color = (.6,.6,.6,1); M[name] = m; INFO[name] = (rough, metal); return m
def flat(name, c, rough=.5, metal=0., v=.10, sc=1.6): return pm(name, lambda t: t.mix(t.ramp(t.noise(sc, 5), [(.3, 1-v), (.7, 1.)]), '#000000', c), rough, metal)
def label(name, img=None, rough=.45):
    def f(t):
        x = t.n('ShaderNodeTexImage'); x.image = bpy.data.images.load(HERE+'/labels/'+(img or name)+'.png', check_existing=True); x.extension = 'EXTEND'; u = t.n('ShaderNodeUVMap'); u.uv_map = 'L'; t.link(u.outputs[0], x.inputs[0]); return x.outputs[0]
    return pm(name, f, rough)
def skin(name, a, b, dot=None, sc=.9, rough=.38, streak=(3.2,3.2,.35), dsc=5., amt=(.38,.62)):
    def f(t):
        c = t.ramp(t.noise(sc, 5, .6, .4, streak), [(amt[0], a), (amt[1], b)])
        return t.mix(t.ramp(t.vor(dsc), [(.07, .75), (.15, 0.)]), c, dot) if dot else c
    return pm(name, f, rough)
def wood(name, a, b, c, axis=0, sc=1., rough=.55): # grain runs along the axis
    st = [1.,1.,1.]; st[axis] = .09
    def f(t):
        g = t.ramp(t.noise(3.2*sc, 6, .62, 1.1, tuple(st)), [(.28, a), (.5, b), (.72, c)]); st2 = [9.,9.,9.]; st2[axis] = .35
        return t.mix(t.ramp(t.noise(3*sc, 2, .5, 0, tuple(st2)), [(.36, .45), (.5, 0.)]), g, a)
    return pm(name, f, rough)
def crust(name, top, side, rough=.72, sc=1.2, flour=None):
    def f(t):
        z = t.math('ADD', t.nz(), t.math('MULTIPLY', t.math('SUBTRACT', t.noise(sc, 5), .5), 1.6)); c = t.ramp(t.math('ADD', t.math('MULTIPLY', z, .5), .5), [(.18, side), (.78, top)]); c = t.mix(t.ramp(t.noise(sc*7, 4), [(.35, .22), (.6, 0.)]), c, '#3a1a08')
        return t.mix(t.math('MULTIPLY', t.ramp(t.noise(sc*2.2, 6, .7), [(.52, 0.), (.68, 1.)]), t.ramp(t.nz(), [(.2, 0.), (.8, .7)])), c, flour) if flour else c
    return pm(name, f, rough)
def metal(name, c, rough=.25, ax=2): st = [8.,8.,8.]; st[ax] = .25; return pm(name, lambda t: t.mix(t.ramp(t.noise(2, 3, .6, 0, tuple(st)), [(.3, .84), (.7, 1.)]), '#0c0c10', c), rough, 1.)
def speck(name, c, dot, rough=.3, sc=3.4, amt=.10): return pm(name, lambda t: t.mix(t.ramp(t.vor(sc), [(amt*.6, 1.), (amt, 0.)]), t.mix(t.ramp(t.noise(1.2, 4), [(.3, .92), (.7, 1.)]), '#000000', c), dot), rough)
def two(name, a, b, z0, z1, rough=.3): # colour changes with height
    return pm(name, lambda t: t.ramp(t.math('ADD', t.math('DIVIDE', t.math('SUBTRACT', t.axis(2), z0), z1-z0), t.math('MULTIPLY', t.math('SUBTRACT', t.noise(2.4, 5), .5), .55)), [(.25, a), (.75, b)]), rough)
def all_materials():
    # food
    skin('apple','#b3121b','#d9382a','#f2c98c',.8,.26,(3,3,.3),4.6); skin('appleg','#6fa51f','#a5cc3d','#eaf3b6',.8,.26,(3,3,.3),4.6); skin('orange','#f07c0c','#ff9a1e','#d96504',2.,.42,(1,1,1),5.5,(.3,.7)); skin('lemon','#f3c514','#ffe04a','#d9a90a',1.8,.4,(1,1,1),5.,(.3,.7)); skin('pear','#b9bd3a','#d8cf5a','#8c7a2a',1.,.42,(2,2,.6),5.2); skin('tomato','#c81a12','#e8381f',None,.8,.18); skin('banana','#f0c21c','#ffdf4d','#6b4312',1.,.45,(1,1,1),2.1); flat('bantip','#5b4a1c',.7)
    skin('carrot','#e8650f','#ff8a26','#b54a06',1.6,.5,(1,1,7),6.); skin('onion','#b8702a','#e0a35a',None,1.3,.3,(5,5,.12)); skin('eggplant','#2a0f38','#4a1c5c',None,.8,.14); skin('pumpkin','#e07010','#f79a2c','#c45a08',.9,.42,(3,3,.3),4.4); skin('strawb','#c8101c','#ea3134','#ffd98a',1.,.3,(1,1,1),4.6); skin('chili','#b80f12','#e02a18',None,.8,.16); skin('leaf','#2f7a24','#5fae3a',None,2.4,.5,(1,1,1)); skin('leafd','#1f5a2a','#3d8a3a',None,2.4,.55,(1,1,1)); flat('stem','#6a4a26',.8); skin('stalk','#9ac45a','#c5dc8a',None,2.,.55); skin('broc','#2c6b22','#4f9a34','#1c4a16',4.,.8,(1,1,1),7.)
    two('melon','#2d7a2c','#2d7a2c',0,1,.35); pm('melonr', lambda t: t.ramp(t.noise(2.,3,.5,1.4,(2.6,2.6,.25)), [(.44,'#9ccb63'),(.52,'#2c7a30'),(.6,'#1c5a24')]), .3); pm('melonf', lambda t: t.mix(t.ramp(t.vor(2.4,(1,1,1)), [(.10,1.),(.13,0.)]), t.ramp(t.noise(1.8,5), [(.3,'#e02a3a'),(.7,'#f65a55')]), '#1c1412'), .35); flat('melonw','#dff0c0',.4); pm('avoin', lambda t: t.ramp(t.noise(1.4,4), [(.3,'#d8dc72'),(.7,'#eef0a0')]), .45); skin('avosk','#1e3318','#3a5a26','#54702f',3.,.55,(1,1,1),6.); wood('pit','#4a2410','#7a431f','#9a6030',2,1.5,.35); skin('pine','#c8841c','#eab23c','#7a4a10',2.4,.6,(1,1,1),3.); skin('mush','#e9ddc8','#f8f0e2','#c8b494',1.5,.6,(1,1,1),5.); flat('gill','#a88a6c',.9)
    crust('crust','#a8581a','#e0a250',.75,1.1,'#fbeed8'); crust('crust2','#b8641c','#eab766',.6,1.4); pm('crumb', lambda t: t.mix(t.ramp(t.vor(5.), [(.16,.55),(.34,0.)]), t.ramp(t.noise(2.,5), [(.3,'#f0d8a4'),(.7,'#fbeccb')]), '#c99a56'), .9); pm('toast', lambda t: t.mix(t.ramp(t.vor(5.), [(.16,.5),(.34,0.)]), t.ramp(t.noise(1.1,5), [(.32,'#b06a24'),(.66,'#eac27c')]), '#7a4312'), .9); flat('icepink','#ff8fb4',.22); flat('icechoc','#4a2314',.22); flat('icewhite','#fff6ea',.3); speck('cookie','#c98a44','#4a2412',.8,1.5,.2); flat('choc','#4a2614',.45); flat('cakey','#f3c96a',.85); flat('wrapper','#e84a5f',.6); flat('wrapper2','#4aa3d8',.6); 
    for i, c in enumerate(('#ffe14a','#4ad0ff','#7be05a','#ffffff','#c46bff')): flat('spr%d'%i, c, .35)
    pm('cheese', lambda t: t.ramp(t.noise(1.2,4), [(.3,'#f5b52a'),(.7,'#ffd25a')]), .42); flat('cheesein','#e09a16',.5); skin('rindred','#b81c16','#d6362a',None,1.,.3); skin('egg','#d8a878','#eccaa4','#b98350',1.4,.5,(1,1,1),5.5); flat('eggw','#fbf4ea',.45); flat('butter','#ffe07a',.4); pm('pulp', lambda t: t.ramp(t.noise(5.,5,.7), [(.3,'#8d8a86'),(.7,'#b9b5ae')]), .95)
    # ware
    for n, c in dict(cream='#f6efe0', red='#c92a22', blue='#2f6fb4', teal='#2a9a92', yellow='#f2b92c', green='#4f8f4a', pink='#f08aa0', black='#1d1c21', white='#f7f6f2', navy='#22335e', mint='#a9dcc4', orangep='#f07a24').items(): flat(n, c, .28, 0., .05)
    speck('stonew','#d8cfbe','#6e5a44',.45,4.,.13); speck('enamelw','#f4f2ea','#2f4a86',.25,3.2,.10); speck('enamelb','#2f5f9e','#f0f4fa',.25,3.4,.09); metal('steel','#d6dade',.24); metal('steelr','#b9bec4',.42); metal('brass','#d9a441',.24); metal('copper','#d2784a',.24); metal('iron','#3c3d42',.5); metal('tin','#ccd2d6',.3); flat('coat','#26262b',.42); flat('rub','#222226',.85); flat('clay','#c8683c',.85); flat('soil','#3a2a1e',.98); 
    wood('oak','#a8703a','#cf9a58','#e2b678',0); wood('oakz','#a8703a','#cf9a58','#e2b678',2); wood('walnut','#4a2a18','#734527','#935f38',0); wood('walnutz','#4a2a18','#734527','#935f38',2); wood('beech','#d3a66c','#e8c692','#f3dab0',0); wood('beechz','#d3a66c','#e8c692','#f3dab0',2); wood('crate','#8f6436','#b98a52','#d0a56c',0,.8,.8)
    flat('glassg','#1c4a2a',.07); flat('glassa','#a8701a',.08); flat('glassw','#3a0d1a',.07); flat('jamr','#8e0f1c',.08); flat('jamb','#2c1a5c',.08); flat('nut','#a8662a',.12); flat('honey','#e08a0c',.07); flat('pickle','#6b8a2a',.1); flat('sprr','#b0341c',.5); flat('sprg','#5a7a3a',.6); flat('dark2','#120a0c',.08); pm('gingham', lambda t: t.mix(.5, t.ramp(t.math('PINGPONG', t.axis(0), .16), [(.48,'#d83a34'),(.52,'#fff7ee')]), t.ramp(t.math('PINGPONG', t.axis(1), .16), [(.48,'#d83a34'),(.52,'#fff7ee')])), .9)
    pm('spongey', lambda t: t.mix(t.ramp(t.vor(5.), [(.18,.7),(.34,0.)]), '#ffd23a', '#c88a10'), .95); pm('scour', lambda t: t.ramp(t.noise(9.,5,.7), [(.3,'#1c5a34'),(.7,'#3f9a5c')]), .98); pm('paper', lambda t: t.mix(t.ramp(t.vor(4.5,(1,1,1),0.), [(.1,.10),(.3,0.)]), '#ffffff', '#aab4c0'), .95); flat('card','#b98d58',.9); flat('pages','#f2ead6',.95); pm('wicker', lambda t: t.ramp(t.math('MULTIPLY', t.math('ADD', t.math('SINE', t.math('MULTIPLY', t.axis(2), 21.)), 1.), .5), [(.1,'#7a4a20'),(.7,'#d8a45c')]), .8); flat('cactus','#3f8a4a',.6); flat('wax','#fff1d0',.4); flat('flame','#ffb84a',.4); flat('rose','#ff5f86',.6)
    for n in ('cereal1','cereal2','side','milk','juice','soup1','soup2','beans','soda','jam1','jam2','peanut','honey_l','pickle_l','spice1','spice2','ketchup','mustard','oil','wine','soy','flour','rice','sugar','pasta','tea','match','sardine','book1','book2','book3','soap','spray','clock','dial','timer'): label('L_'+n, n.replace('_l',''), .38 if n not in ('flour','rice','sugar','book1','book2','book3') else .8)
