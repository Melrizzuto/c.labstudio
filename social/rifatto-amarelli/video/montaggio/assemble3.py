"""Audio della puntata v3 + jingle con frenata DJ e warp. uso: python3 assemble2.py"""
import sys, subprocess as sp, numpy as np
E = '/home/claude/amarelli/ep/'
sys.argv = [sys.argv[0], E + 'music1.mp3']
import alib as L
sys.argv = [sys.argv[0]]
import ep3 as Q
SR = L.SR
L.SFX['thump'] = L.thump(); L.GAIN['thump'] = 0.8
dur = Q.TOTAL
voice = np.stack([Q.vtrack, Q.vtrack], 1)[:int(dur * SR)]
sfx = L.place(np.zeros_like(voice), Q.events())

# spot con il suo audio, al volume della puntata
spot = L.load(Q.SPOT)[int(Q.SKIP / Q.FPS * SR):]
def lufs(x):
    L.write_wav(x, '/tmp/_l.wav')
    o = sp.run(['ffmpeg', '-i', '/tmp/_l.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(o.rsplit('I:', 1)[1].split('LUFS')[0])
spot *= 10 ** ((lufs(voice[voice.any(1)][:int(60 * SR)]) - lufs(spot)) / 20)
n = int(0.04 * SR); spot[:n] *= np.linspace(0, 1, n)[:, None]
s0 = int((Q.F0 + Q.S_PLAY) * SR); spot_tr = np.zeros_like(voice); spot_tr[s0:s0 + len(spot)] = spot[:len(voice) - s0]

full = voice + sfx + spot_tr + L.roomtone(dur)[:len(voice)]
cut = Q.JCUT; c = int(cut * SR)
A, B = full[:c], full[c:]
vA, vB = voice[:c], voice[c:]

mA = L.duck(L.fade(L.bed(cut), 0.8, 0), vA)
hk = np.ones(len(mA), np.float32); e0 = int((Q.COLD - 0.3) * SR); hk[:e0] = 2.4; hk[e0:e0 + int(0.6 * SR)] = np.linspace(2.4, 1, int(0.6 * SR))
mA = mA * hk[:, None]                                   # il gancio: la musica si sente piena sotto il film
mB = L.spinup(L.bed(len(B) / SR))
# la musica si spegne mentre passa lo spot e riparte dopo
g = np.ones(len(B), np.float32)
a0 = int((Q.F0 + Q.S_PLAY - 0.8) * SR) - c; a1 = int((Q.F0 + Q.S_PLAY) * SR) - c
b0 = int((Q.F0 + Q.S_DUR - 0.2) * SR) - c; b1 = b0 + int(1.2 * SR)
g[a0:a1] = np.linspace(1, 0, a1 - a0); g[a1:b0] = 0; g[b0:b1] = np.linspace(0, 1, b1 - b0)
mB = L.fade(mB * g[:, None], 0, 3.0); mB = L.duck(mB, vB + spot_tr[c:] * 0.6)

jy = L.load(E + 'jingle_yt.mp4'); jy_a = jy * 0.9; w = L.warp_sfx(); jy_a[-len(w):] += w
tail = L.bed(cut + 3)[c:, 0]
dj = L.dj_stop(tail)[:int(L.DJ_LEN * SR)]; dj = np.pad(dj, ((0, int(L.DJ_LEN * SR) - len(dj)), (0, 0)))
th = L.thump(); B = B.copy(); B[:len(th)] += th
audio = np.concatenate([A + mA, dj, jy_a, B + mB])
L.write_wav(audio, E + 'yt3_mix.wav')
L.build(E + 'out/ep3_v.mp4', '/tmp/pj_w.mp4', cut, E + 'yt3_mix.wav', '/home/claude/Rifatto_Amarelli_16x9_v3.mp4', -15)
print('ok, jingle a', cut)
