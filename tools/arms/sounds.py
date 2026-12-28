# Cuts the recorded shots and gun handling of Free For All out of the CC0 recordings and packs them: python -I tools/arms/sounds.py <folder with the gun recordings> <folder with the steps and breaking things> <folder with clicks and metal>
# Every source is named in the README. The recordings themselves are not kept in the project.
import sys, os, json, glob
sys.path.append('C:/Users/dason/AppData/Local/Packages/PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0/LocalCache/local-packages/Python313/site-packages')
import numpy as np, soundfile as sf
D = sys.argv[1]; D2 = sys.argv[2]; D3 = sys.argv[3]; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../../public/ffa'); RATE = 32000; L = 'lib/Prepared SFX Library/'
# name: (file, times of the hits, length, speed, lowpass Hz, push, first ms before the hit, highpass Hz)
SHOTS = {
 'tarn': (L+'AK-47/C_28P.wav', [.6,3.24,6.02,9.14], .95, 1.0, 0, 1.9, 40), 'kesh': (L+'Tikka/W_29P.wav', [.56,5.66], 1.15, .94, 0, 2.2, 35), 'kesh+': (L+'Marlin 336/I_22P.wav', [.74,7.0], 1.15, .94, 0, 2.2, 35),
 'varg': (L+'Carl Gustav M45/G_31P.wav', [.3,3.5,6.72], .75, 1.0, 0, 1.7, 55), 'moth': (L+'Walther PPQ/X_39P.wav', [1.4,6.44,10.66], .80, 1.0, 0, 1.7, 55), 'trill': (L+'Bersa/F_47P.wav', [.32,4.4], .70, 1.03, 0, 1.6, 60), 'hornet': (L+'PPSh/P_30P.wav', [.96,4.38,8.24], .70, 1.05, 0, 1.6, 60),
 'judge': (L+'Smith & Wesson 642/V_27P.wav', [.8,6.2], 1.25, .88, 0, 2.3, 35), 'cinder': (L+'Nova/O_21P.wav', [.42,3.46], 1.3, .62, 5200, 2.4, 30), 'post': (L+'SKS/U_14P.wav', [3.56,6.74,10.2], .8, 1.04, 0, 1.7, 45), 'hush': (L+'Ruger Mark III/R_35P.wav', [.48,4.48], .30, .86, 2600, 1.5, 90),
 'skarn': (L+'Mosin Nagant/M_26P.wav', [1.12,6.1,10.74], 1.5, .78, 0, 2.5, 28), 'cairn': (L+'Arisaka/E_18P.wav', [.38,4.48], 1.1, .90, 0, 2.2, 34), 'heron': (L+'1917/B_24P.wav', [1.3,6.72], 1.1, 1.0, 0, 2.0, 38), 'stoat': (L+'AR-15/D_24P.wav', [.54,3.9], .9, 1.04, 0, 1.8, 48),
 'magpie': (L+'1911/A_42P.wav', [.94,5.0], .65, 1.14, 0, 1.6, 60), 'anvil': (L+'Model 1894/L_23P.wav', [.56,4.12], 1.2, .84, 0, 2.4, 32), 'farS': (L+'Mosin Nagant/M_26P.wav', [1.12,6.1], 2.2, .72, 1900, 1.6, 34),
 'farR': (L+'AK-47/C_31P.wav', [.32,4.4], 1.6, .96, 2400, 1.5, 45), 'farB': (L+'1917/B_16P.wav', [.6,5.96], 1.8, .92, 2200, 1.5, 40), 'farP': (L+'1911/A_34P.wav', [1.54,6.64], 1.3, 1.0, 2600, 1.5, 60),
 'boom': (L+'Model 12/K_22P.wav', [.84,7.44], 2.2, .42, 3400, 3.2, 24), 'bang': ('boom/boom.wav', [0], .33, .8, 0, 1.6, 30),
}
PARTS = { # handling: (file, start, end, speed)
 'magOut': ('rel3/clip1.wav', .05, .26, .95), 'magOut+': ('rel2/reload.wav', .07, .30, 1.0), 'magIn': ('rel3/clip2.wav', .03, .21, .92), 'magIn+': ('rel2/reload.wav', .57, .80, .95), 'touch': ('rel3/one.wav', .08, .30, 1.1),
 'boltBack': ('rel1/rifle.wav', 1.01, 1.17, .95), 'boltShut': ('rel1/rifle.wav', 1.17, 1.50, .95), 'slideBack': ('rel1/cock.wav', .01, .20, 1.0), 'slideShut': ('rel1/gun.wav', 1.24, 1.56, 1.0), 'catch': ('rel2/reload.wav', 1.01, 1.36, 1.0),
 'dry': ('clk/clicks2.wav', .11, .26, 1.0), 'pin': ('clk/clicks2.wav', 1.09, 1.30, 1.15), 'grab': ('clk/clicks3.wav', .17, .34, .8), 'grab+': ('clk/clicks3.wav', 2.77, 2.98, .8), 'swap': ('clk/clicks3.wav', 3.69, 3.95, .85), 'cloth': ('clk/clicks3.wav', 6.37, 6.60, .6),
}
def load(f): a, r = sf.read(os.path.join(D, f), dtype='float64', always_2d=True); return a.mean(1), r
def cut(a, r, speed, low, high): # to 32 kHz through the frequencies: clean, no folding
    n = len(a); m = int(round(n * RATE / (r * speed))); F = np.fft.rfft(a); f = np.arange(len(F)) * r * speed / n
    if low: F = F / np.sqrt(1 + (f / low) ** 4)
    if high: F = F * (f / high) ** 2 / np.sqrt(1 + (f / high) ** 4)
    k = m // 2 + 1; G = np.zeros(k, complex); q = min(k, len(F)); G[:q] = F[:q]; e = np.clip((15400 - f[:q]) / 900, 0, 1); G[:q] *= e; return np.fft.irfft(G, m) * m / n
def squeeze(x, k): # the echo of a shot in the open is there, but far too quiet to hear in a game: lift what is quiet
    n = 256; b = np.array([np.abs(x[i:i + n]).max() for i in range(0, len(x), n)]) + 1e-5
    for i in range(1, len(b)): b[i] = max(b[i], b[i - 1] * .86)
    e = np.interp(np.arange(len(x)), np.arange(len(b)) * n + n / 2, b / b.max()); return x * np.maximum(e, .004) ** -k
def finish(x, push, tail, k=0): # louder without clipping, and no click at the end
    x = x / (np.abs(x).max() + 1e-9)
    if k: x = squeeze(x, k)
    x = x / (np.abs(x).max() + 1e-9); x = np.tanh(x * push) / np.tanh(push); n = len(x); t = int(n * tail); x[-t:] *= np.cos(np.linspace(0, np.pi / 2, t)) ** 2; x[:32] *= np.linspace(0, 1, 32); return x * .96
bank, info = [], {}; at = 0; pics = {}
def put(name, x): global at; y = np.round(np.clip(x, -1, 1) * 32767).astype('<i2'); bank.append(y); info.setdefault(name.rstrip('+'), []).append([at, len(y)]); at += len(y); pics.setdefault(name.rstrip('+'), []).append(x)
rng = np.random.default_rng(7)
def band(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / RATE); F *= (1 / np.sqrt(1 + (f / hi) ** 6)) if hi else 1; F *= (f / lo) ** 3 / np.sqrt(1 + (f / lo) ** 6) if lo else 1; return np.fft.irfft(F, len(x))
def env(n, tau, at=0): t = np.arange(n) / RATE - at; return np.where(t < 0, 0, np.exp(-np.maximum(t, 0) / tau))
def boomy(n, f0, f1, tau, fall=.030): t = np.arange(n) / RATE; f = f1 + (f0 - f1) * np.exp(-t / fall); return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t / tau) * np.minimum(1, t / .0012)
def ring(n, P): t = np.arange(n) / RATE; return sum(g * np.sin(2 * np.pi * f * t + i) * np.exp(-t / tau) for i, (f, g, tau) in enumerate(P))
def norm(x, v=.96): return x / (np.abs(x).max() + 1e-9) * v
def ends(x, t=.02): k = min(len(x), int(t * RATE)); x = x.copy(); x[-k:] *= np.linspace(1, 0, k) ** 2; x[:12] *= np.linspace(0, 1, 12); return x
# what a gun does to your chest: (how deep it starts, where it ends, how long, how much of it), then how much of the crack
BODY = {'tarn': (170,52,.060,.95,.75), 'kesh': (155,44,.085,1.15,.8), 'varg': (190,60,.045,.85,.7), 'moth': (210,70,.040,.75,.8), 'trill': (215,75,.036,.7,.8), 'hornet': (220,78,.034,.65,.8), 'judge': (165,45,.090,1.25,.8), 'cinder': (120,34,.170,1.5,.3), 'post': (180,58,.05,.8,.6), 'skarn': (150,36,.150,1.55,1.0), 'cairn': (150,40,.115,1.35,.9), 'heron': (158,43,.095,1.25,.85), 'stoat': (180,54,.055,.95,.8), 'magpie': (225,80,.032,.62,.85), 'anvil': (150,40,.110,1.5,.9)}
def shot(n, x): # the recording, with the crack in front and the blow underneath that no microphone at the range could hold
    f0, f1, tau, deep, crack = BODY[n]; N = max(len(x), int((.16 + tau * 3.2) * RATE)); y = np.zeros(N); y[:len(x)] = x; c = norm(band(y, 2100, 0), 1) * env(N, .010); m = norm(band(y, 190, 1100), 1) * env(N, .055 + tau * .3); y = y * .85 + c * crack + m * .55 + boomy(N, f0, f1, tau) * deep; y = np.tanh(y * 1.35); return ends(norm(y), .05)
ECHO = [(.085,.62,3600),(.150,.42,2700),(.255,.36,2100),(.400,.26,1500),(.640,.17,1100),(.960,.10,800)] # the station, the rock, the mountains
def tail(x, big): N = int((1.5 + .7 * big) * RATE); s = np.zeros(N); k = min(N, len(x)); s[:k] = x[:k] * np.linspace(1, .5, k); out = s * .55 * (1 - env(N, .02) * .6); h = x[:int(.30 * RATE)] * env(min(len(x), int(.30 * RATE)), .07); [out.__setitem__(slice(int(t * RATE), min(N, int(t * RATE) + len(h))), out[int(t * RATE):min(N, int(t * RATE) + len(h))] + band(h, 60, f)[:max(0, min(N, int(t * RATE) + len(h)) - int(t * RATE))] * g) for t, g, f in ECHO]; wash = band(rng.standard_normal(N), 90, 1300) * env(N, .30 + .16 * big, .05); return ends(norm(np.tanh((out + norm(wash, .16 + .06 * big)) * 1.5)), .5)
for n, (f, T, ln, sp, low, push, high) in SHOTS.items():
    a, r = load(f)
    for t in T:
        i = max(0, int((t - .05) * r)); w = a[i:i + int(.18 * r)]; p = np.abs(w); on = int(np.argmax(p > p.max() * .12)) if t else 0; s = max(0, i + on - int(.0015 * r)); x = a[s:s + int(ln * sp * r)]; k = n.rstrip('+'); x = finish(cut(x, r, sp, low, high), push, .55, .30 if n.startswith('far') or n == 'boom' else .16)
        if k in BODY: x = shot(k, x)
        if n.startswith('far'): x = tail(x, {'farS': 1, 'farB': .6}.get(n, .2))
        if n == 'boom': N = len(x); x = ends(norm(np.tanh((x + boomy(N, 95, 26, .42, .06) * 1.3 + norm(band(rng.standard_normal(N), 700, 5200), 1) * env(N, .035) * .9 + norm(band(rng.standard_normal(N), 60, 900), .5) * env(N, .5)) * 1.3)), .4)
        put(n, x)
for n, (f, s, e, sp) in PARTS.items(): a, r = load(f); put(n, finish(cut(a[int(s * r):int(e * r)], r, sp, 0, 90), 1.15, .3) * .9)
# ── steps, things that are hit, things that break. Trimmed to where they begin
def piece(f, ln, sp=1., low=0, high=60, lead=.004, vol=.96, tail_=.35, push=1.): a, r = sf.read(f, dtype='float64', always_2d=True); a = a.mean(1); p = np.abs(a); on = int(np.argmax(p > p.max() * .10)); s = max(0, on - int(lead * r)); x = cut(a[s:s + int(ln * sp * r)], r, sp, low, high); x = x / (np.abs(x).max() + 1e-9); x = np.tanh(x * push) / np.tanh(push) if push > 1 else x; return ends(norm(x, vol), len(x) / RATE * tail_)
G = lambda p: sorted(glob.glob(os.path.join(D2, 'x', p))); B = lambda n: os.path.join(D2, 'x/sfx_breaking_and_falling/bfh1_%s.ogg' % n)
def heel(x, deep=.5, f=(150, 62), tau=.028): N = len(x); return ends(norm(x + boomy(N, *f, tau) * deep), .05) # boots have weight
snow = G('snow/*/*gravel_[01]*.flac'); [put('st_snow', heel(piece(f, .40, 1.0, 0, 90, .02, .96, .4, 1.9), .42)) for f in [snow[i] for i in (0, 3, 4, 6, 8, 10, 13)]]
for sp in (1.0, .90, 1.10): put('st_wood', heel(piece(G('steps/wood01*')[0], .24, sp, 0, 60, .006, .96, .4, 1.6), .55, (170, 88), .036)); put('st_wood', heel(piece(G('steps/wood03*')[0], .30, sp, 0, 60, .006, .96, .4, 1.5), .5, (160, 82), .036))
ms = G('msteps/*.wav'); [put('st_stone', heel(np.pad(piece(ms[i], .14, .62, 5200, 90, .004, .8, .5, 1.5), (0, 1600)) * .55 + np.pad(piece(G('steps/stone01*')[0], .20, .92 + .05 * j, 0, 80, .006, .9, .5, 1.5), (0, 9000))[:len(np.pad(piece(ms[i], .14, .62, 5200, 90), (0, 1600)))], .5)) for j, i in enumerate((1, 2, 5, 9, 13, 17))]
[put('st_metal', heel(piece(B('metal_hit_0%d' % i), .30, sp, 4200, 110, .004, .75, .6), .55, (190, 96), .05)) for i, sp in ((2, .62), (4, .70), (5, .66), (6, .60))]
[put('hit_wood', piece(B(n), .26, sp, 0, 90, push=1.7)) for n, sp in (('wood_breaking_01', 1), ('wood_breaking_02', .9), ('wood_breaking_04', 1.1), ('wood_hit_03', 1.15))]; [put('hit_stone', piece(B(n), .28, sp, 0, 110, push=1.6)) for n, sp in (('rock_hit_01', .8), ('rock_falling_04', 1.0), ('rock_falling_07', 1.05), ('rock_breaking_03', 1.2))]
[put('hit_metal', piece(B(n), .34, sp, 0, 160, push=1.5)) for n, sp in (('metal_hit_01', .8), ('metal_hit_03', .95), ('metal_hit_04', 1.1), ('metal_hit_06', 1.2))]; [put('hit_snow', piece(snow[i], .20, 1.35, 3200, 120, .004, .8, .6, 2.2)) for i in (4, 13, 3)]; [put('hit_glass', piece(B(n), .30, 1, 0, 300)) for n in ('glass_hit_01', 'glass_hit_02')]
[put('debris', piece(B(n), .42, 1.0, 0, 200, vol=.8)) for n in ('rock_falling_05', 'rock_falling_06', 'rock_falling_09')]
for a_, b_, c_ in (('glass_breaking_04', 'glass_falling_02', 'hit_10'), ('glass_breaking_03', 'glass_falling_04', 'hit_08'), ('glass_breaking_01', 'glass_breaking_06', 'hit_06')): N = int(1.35 * RATE); y = np.zeros(N); [y.__setitem__(slice(int(t * RATE), int(t * RATE) + len(p)), y[int(t * RATE):int(t * RATE) + len(p)] + p * v) for t, p, v in ((0, piece(B(a_), .76, .92), 1.), (0, piece(B(c_), .3, .8, 3000), .5), (0, piece(D2 + '/dl/glass_breaking.wav', 1.2, .95), .7), (.32, piece(B(b_), .8, 1.0), .55))]; put('glassy', ends(norm(np.tanh(y * 1.4)), .3))
[put('flesh', ends(norm(np.tanh(piece(B('hit_02'), .16, sp, 2600, 70, push=1.6) * 1.3 + norm(band(rng.standard_normal(int(np.ceil(.16 * RATE))), 500, 2400), .5)[:len(piece(B('hit_02'), .16, sp, 2600, 70, push=1.6))] * env(len(piece(B('hit_02'), .16, sp, 2600, 70, push=1.6)), .018))), .06)) for sp in (1.3, 1.5, 1.15)]
[put('shell', ends(norm(ring(int(.24 * RATE), [(f, 1, .035), (f * 1.52, .6, .026), (f * 2.31, .35, .016)]) + np.roll(ring(int(.24 * RATE), [(f * 1.03, .5, .02), (f * 1.6, .3, .016)]), int(.085 * RATE)) * (np.arange(int(.24 * RATE)) > .085 * RATE) + norm(band(rng.standard_normal(int(.24 * RATE)), 5000, 0), .35) * env(int(.24 * RATE), .003), .8), .05)) for f in (3300, 3750, 4200)]
# a round going past the ear: the crack of the air, then what is left of the shot behind it
def whip(f, w): N = int(.26 * RATE); t = np.arange(N) / RATE; c = np.zeros(N); c[4:12] = [1, .7, .3, -.1, -.6, -1, -.6, -.2]; z = band(rng.standard_normal(N), f, f * 3.2) * np.exp(-((t - .012) / w) ** 2 * .5); return ends(norm(np.tanh(c * 1.2 + norm(z, .85) + norm(band(rng.standard_normal(N), 300, 1400), .35) * env(N, .045, .008))), .08)
[put('whip', whip(f, w)) for f, w in ((2300, .018), (1900, .024), (2800, .015))]
def whine(f0, f1, d): N = int(d * RATE); t = np.arange(N) / RATE; f = f1 + (f0 - f1) * np.exp(-t / (d * .45)); p = 2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 38 * t))) / RATE; y = (np.sin(p) + .45 * np.sin(2.01 * p) + .2 * np.sin(3.02 * p)) * np.minimum(1, t / .01) * np.exp(-t / (d * .32)); y = y * (.75 + .25 * band(rng.standard_normal(N), 30, 200) / .1).clip(0, 1.4); q = piece(B('metal_hit_01'), .2, 1.2); y[:len(q)] += q * 1.1; return ends(norm(y, .85), .1)
[put('spin', whine(a_, b_, d)) for a_, b_, d in ((3900, 1500, .50), (3100, 1250, .60), (4600, 2300, .42))]
# ── what tells you that you hit: real clicks and small blows on metal, cut very short. Four kinds to choose from; for a head a bright ping lies on top, for an end a heavy second blow
C = lambda n: os.path.join(D3, 'x', n); K1, M1 = 'kenney_interfaceSounds/Audio/', '100-CC0-wood-metal-SFX/'
def lay(d, *L): # (file, where, how loud, speed, how fast it dies, from Hz, up to Hz)
    N = int(d * RATE); y = np.zeros(N)
    for f, at_, g, sp, tau, lo, hi in L: x = piece(C(f), .2, sp, hi, lo, .0008); x = x * env(len(x), tau, .001).clip(0, 1); x = norm(np.where(np.arange(len(x)) < 40, x, x)); o = int(at_ * RATE); n = min(len(x), N - o); y[o:o + n] += x[:n] * g
    return ends(norm(np.tanh(norm(y, 1.5))), min(.03, d * .3))
SNAP, HAM, TINK, MET = 'click.wav', M1 + 'hammer_04.ogg', M1 + 'metal_hit_05.ogg', M1 + 'metal_hit_01.ogg'
for v in (1, .985, 1.015):
    put('hm1', lay(.095, (SNAP, 0, 1, 1.0 * v, .010, 900, 9000), (HAM, 0, .75, 1.25 * v, .014, 700, 7500), (SNAP, .030, .62, 1.16 * v, .012, 1200, 9500), (HAM, .030, .40, 1.5 * v, .012, 900, 8000))) # tick-tick, the classic
    put('hm2', lay(.110, (HAM, 0, 1, .95 * v, .020, 350, 6000), (MET, 0, .6, 1.2 * v, .016, 400, 6000), (SNAP, 0, .5, .9 * v, .008, 900, 8000), (MET, .034, .35, 1.6 * v, .014, 700, 7000))) # heavier
    put('hm3', lay(.120, (TINK, 0, 1, .82 * v, .024, 1200, 10000), (SNAP, 0, .8, 1.1 * v, .008, 1200, 10000), (K1 + 'glass_005.ogg', .002, .35, 1.3 * v, .020, 1000, 9000))) # small and bright
    put('hm4', lay(.070, (K1 + 'tick_004.ogg', 0, 1, 1.0 * v, .012, 700, 9000), (K1 + 'click_003.ogg', 0, .8, 1.0 * v, .010, 700, 9000), (SNAP, .001, .5, .8 * v, .006, 900, 9000))) # one dry click
    put('hmPing', lay(.20, (TINK, 0, 1, 1.05 * v, .045, 2200, 12000), (M1 + 'metal_hit_02.ogg', .002, .5, .80 * v, .040, 2000, 12000), (K1 + 'glass_002.ogg', .002, .35, 1.7 * v, .035, 1500, 10000)))
    x = lay(.26, (MET, 0, 1, .72 * v, .045, 160, 5000), (HAM, 0, .8, .66 * v, .035, 250, 6000), (SNAP, 0, .5, .8 * v, .010, 900, 9000), (HAM, .055, .45, 1.1 * v, .025, 600, 7000)); put('hmEnd', ends(norm(np.tanh(x + boomy(len(x), 190, 78, .040, .018) * .6)), .08))
put('hmDull', lay(.09, (M1 + 'wood_hit_03.ogg', 0, 1, .9, .018, 200, 1400)))
# ── the voice of the screen: soft wood and glass, no toys
def ui(P, d): N = int(d * RATE); y = np.zeros(N); [y.__setitem__(slice(int(t * RATE), N), y[int(t * RATE):] + ring(N - int(t * RATE), [(f, g, tau), (f * 2.0, g * .22, tau * .6), (f * 3.01, g * .08, tau * .4)]) * np.minimum(1, np.arange(N - int(t * RATE)) / 60)) for t, f, g, tau in P]; return ends(norm(y, .8), .1)
put('uiReady', ui([(0, 392, .8, .16), (.09, 587, .8, .18), (.18, 880, .9, .30)], .85)); put('uiPulse', ui([(0, 1174, .8, .10), (.012, 880, .4, .20)], .5)); put('uiTick', ui([(0, 990, 1, .03)], .14)); put('uiGo', ui([(0, 587, .9, .22), (0, 880, .7, .26), (0, 1174, .4, .22)], .7)); put('uiWon', ui([(0, 392, .8, .5), (.14, 494, .8, .5), (.28, 587, .8, .6), (.42, 784, 1, .9), (.42, 392, .6, .9)], 2.0)); put('uiLost', ui([(0, 392, .8, .5), (.2, 330, .8, .5), (.4, 262, 1, .9), (.4, 131, .7, .9)], 1.8)); put('uiMedal', ui([(0, 1318, .7, .09), (.06, 1760, .8, .20)], .6)); put('uiLow', ui([(0, 220, 1, .05), (.07, 196, .8, .06)], .22))
os.makedirs(OUT, exist_ok=True); np.concatenate(bank).tofile(os.path.join(OUT, 'snd.bin')); json.dump({'rate': RATE, 's': info}, open(os.path.join(OUT, 'snd.json'), 'w'), separators=(',', ':'))
print('sounds', len(info), 'cuts', len(bank), 'seconds', round(at / RATE, 1), 'KB', at * 2 // 1024)
for n, X in pics.items(): print(n, ' '.join(f'{len(x)/RATE:.2f}s early {np.sqrt((x[:3200]**2).mean()):.2f} late {np.sqrt((x[-len(x)//2:]**2).mean()):.3f} onset {np.argmax(np.abs(x)>.3)/RATE*1000:.0f}ms' for x in X))
