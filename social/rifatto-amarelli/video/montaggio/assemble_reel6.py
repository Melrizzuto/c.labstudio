"""Audio del reel v4 (trailer) + sigla del reel intera con frenata DJ e warp."""
import sys, subprocess as sp, numpy as np
E = '/home/claude/amarelli/ep/'
sys.argv = [sys.argv[0], E + 'music1.mp3']
import alib as L
sys.argv = [sys.argv[0]]
import reel6 as R
SR = L.SR
L.SFX['thump'] = L.thump(); L.GAIN['thump'] = 0.8
dur = R.TOTAL
voice = np.stack([R.vt, R.vt], 1)[:int(dur * SR)]
sfx = L.place(np.zeros_like(voice), R.events())
def lufs(x):
    L.write_wav(x, '/tmp/_l.wav')
    o = sp.run(['ffmpeg', '-i', '/tmp/_l.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(o.rsplit('I:', 1)[1].split('LUFS')[0])
spot = L.load(R.Q.SPOT)[int(R.Q.SKIP / 24 * SR):int((R.Q.SKIP / 24 + R.SPOT_LEN) * SR)]
spot *= 10 ** ((lufs(voice[voice.any(1)]) - lufs(spot)) / 20) * 0.55       # lo spot si sente, sotto la voce
spot = L.fade(spot, 0.05, 0.5)
_k = np.ones(len(spot), np.float32); _a = int((R.T_BB + 9.0 - 0.3 - R.SPOT_T0) * SR); _b = int((R.T_BB + 9.0 + 4.3 - R.SPOT_T0) * SR)
_k[_a:_b] = 0.35; _k[_a - int(0.3 * SR):_a] = np.linspace(1, 0.35, int(0.3 * SR)); spot = spot * _k[:, None]   # lo spot scende sotto «lo spot intero…»
s0 = int(R.SPOT_T0 * SR); st = np.zeros_like(voice); st[s0:s0 + len(spot)] = spot[:len(voice) - s0]
full = voice + sfx + st + L.roomtone(dur)[:len(voice)]
c = int(R.HOOK * SR); A, B = full[:c], full[c:]
mA = L.duck(L.fade(L.bed(R.HOOK), 0.2, 0), voice[:c])
hk = np.ones(len(mA), np.float32); hk[:int(0.35 * SR)] = 2.4; hk[int(0.35 * SR):int(0.9 * SR)] = np.linspace(2.4, 1, int(0.55 * SR))
mA = mA * hk[:, None]                                   # il gancio: musica piena sotto il film finché parte la voce
mB = L.spinup(L.bed(len(B) / SR + 0.1))[:len(B)]
g = np.ones(len(B), np.float32); a0 = s0 - c - int(0.4 * SR); a1 = s0 - c; b0 = s0 - c + len(spot) - int(0.3 * SR); b1 = b0 + int(0.6 * SR)
g[a0:a1] = np.linspace(1, 0.35, a1 - a0); g[a1:b0] = 0.35; g[b0:b1] = np.linspace(0.35, 1, b1 - b0)
mB = L.duck(L.fade(mB * g[:, None], 0, 2.5), voice[c:])
jr = L.load(E + 'jingle_reel.mp4'); ja = jr * 1.6;                 # sigla del reel intera: non si taglia mai
w = L.warp_sfx(); ja[-len(w):] += w
dj = L.dj_stop(L.bed(R.HOOK + 3)[c:, 0])[:int(L.DJ_LEN * SR)]; dj = np.pad(dj, ((0, int(L.DJ_LEN * SR) - len(dj)), (0, 0)))
th = L.thump(); B = B.copy(); B[:len(th)] += th
audio = np.concatenate([A + mA, dj, ja, B + mB])
L.write_wav(audio, E + 'reel6_mix.wav')
L.build(E + 'out/reel6_v.mp4', '/tmp/rj_w.mp4', R.HOOK, E + 'reel6_mix.wav', '/home/claude/Rifatto_Amarelli_9x16_v6.mp4', -14)
print('reel ok')
