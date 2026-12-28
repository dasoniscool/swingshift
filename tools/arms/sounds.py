# Cuts the recorded shots and gun handling of Free For All out of the CC0 recordings and packs them: python -I tools/arms/sounds.py <folder with the downloads> [picture.png]
# Every source is named in the README. The recordings themselves are not kept in the project.
import sys, os, json
sys.path.append('C:/Users/dason/AppData/Local/Packages/PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0/LocalCache/local-packages/Python313/site-packages')
import numpy as np, soundfile as sf
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../../public/ffa'); RATE = 32000; L = 'lib/Prepared SFX Library/'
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
for n, (f, T, ln, sp, low, push, high) in SHOTS.items():
    a, r = load(f)
    for t in T:
        i = max(0, int((t - .05) * r)); w = a[i:i + int(.18 * r)]; p = np.abs(w); on = int(np.argmax(p > p.max() * .12)) if t else 0; s = max(0, i + on - int(.0015 * r)); x = a[s:s + int(ln * sp * r)]; put(n, finish(cut(x, r, sp, low, high), push, .55, .30 if n.startswith('far') or n == 'boom' else .16))
for n, (f, s, e, sp) in PARTS.items(): a, r = load(f); put(n, finish(cut(a[int(s * r):int(e * r)], r, sp, 0, 90), 1.15, .3) * .9)
os.makedirs(OUT, exist_ok=True); np.concatenate(bank).tofile(os.path.join(OUT, 'snd.bin')); json.dump({'rate': RATE, 's': info}, open(os.path.join(OUT, 'snd.json'), 'w'), separators=(',', ':'))
print('sounds', len(info), 'cuts', len(bank), 'seconds', round(at / RATE, 1), 'KB', at * 2 // 1024)
for n, X in pics.items(): print(n, ' '.join(f'{len(x)/RATE:.2f}s early {np.sqrt((x[:3200]**2).mean()):.2f} late {np.sqrt((x[-len(x)//2:]**2).mean()):.3f} onset {np.argmax(np.abs(x)>.3)/RATE*1000:.0f}ms' for x in X))
