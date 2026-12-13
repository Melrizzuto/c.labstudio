"""Reel 9:16 v5 (Instagram e TikTok) — trailer della puntata, nello stile «Ho rifatto l'app di…»:
il lavoro a tutto schermo dentro un portatile con movimenti di camera, Prima / Dopo nello stesso punto,
segni rossi a mano sui problemi, Mel a tutto schermo solo quando parla in camera, sottotitoli grandi,
sigla del reel intera, rimando fisso a YouTube (strumenti e tempo), «E voi?» con like e commento, abbraccio con Calì.
uso: python3 reel5.py [start end]"""
import sys, math, subprocess as sp, numpy as np, cv2
_a = sys.argv[:]; sys.argv = [sys.argv[0]]
import ep3 as Q
P = Q.P
sys.argv = _a
from PIL import Image, ImageDraw
W, H, FPS, SR = 1080, 1920, 24, 48000
lerp, ease, cl = Q.lerp, Q.ease, Q.cl
VERDE = (0x52, 0xB8, 0xA2); LIQ = Q.LIQ; CREAM = P.CREAM; ROSSO = (224, 48, 30)

# ---------------- il racconto ----------------
PLAN = [('own', 'hook', 8.1, None), ('own', 'ciao', 3.6, None),
        ('own', 'prima', 7.6, 'PRIMA'), ('own', 'dopo', 9.9, 'DOPO'),
        ('ep', 6, 1.0, 'PRIMA'), ('ep', 18, 0.8, 'DOPO'),
        ('ep', 5, 0.6, 'PRIMA'), ('ep', 16, 0.8, 'DOPO'),
        ('ep', 7, 0.8, 'PRIMA'), ('ep', 19, 0.8, 'DOPO'),
        ('own', 'bb', 13.8, None), ('own', 'voi', 9.4, None), ('own', 'yt', 6.3, None)]
import wave as _wv0
_w10 = _wv0.open('/home/claude/amarelli/ep/voice10.wav'); _V10 = np.frombuffer(_w10.readframes(_w10.getnframes()), np.int16).astype(np.float32) / 32768
_V10 = _V10[int(0.05 * 48000):]
OWN_VO = {'hook': [(0.4, Q.v7(1), Q.L7[1])], 'ciao': [(0.15, Q.seg(0)[0], Q.seg(0)[1])], 'bb': [(0.0, Q.v7(4), Q.L7[4]), (9.0, _V10, 'Lo spot intero lo vedi su YouTube, nella puntata integrale.')], 'voi': [(0.1, Q.VOI, Q.LVOI)], 'yt': [(0.2, Q.v7(5), Q.L7[5])]}
# voci nuove del reel (voice9): Prima / Dopo, ognuna introdotta
import wave as _wv
_w9 = _wv.open('/home/claude/amarelli/ep/voice9.wav'); _sr9 = _w9.getframerate(); _v9 = np.frombuffer(_w9.readframes(_w9.getnframes()), np.int16).astype(np.float32) / 32768
_C9 = [(0.0, 8.47), (8.93, 19.19), (19.70, 26.71), (27.12, 34.05), (34.62, 39.43), (39.84, 48.69), (49.19, 53.08), (53.43, 58.0)]
_T9 = ["Partiamo dalla home. Oggi apri il sito e trovi una foto con una scritta, e le latte stanno in fondo, vicino al museo.",
       "Nel sito nuovo, invece, si apre il sipario: Arlecchino apre la sua latta, arrivano le dodici latte, e se ci passi sopra, ognuna si apre.",
       "Poi i prodotti. Oggi, nella home, la sezione dei prodotti mostra bottiglie di liquore, non le latte.",
       "Nel sito nuovo, invece, c'è una bottega: le dodici latte in vetrina, e la latta regalo che componi tu.",
       "La storia. Oggi quasi trecento anni stanno in un solo paragrafo.",
       "Nel sito nuovo, invece, diventa sei quadri, dal 1731 a oggi, ognuno scritto con il carattere del suo tempo.",
       "E il museo. Oggi clicchi e finisci su un altro sito.",
       "Nel sito nuovo, invece, lo prenoti direttamente qui, senza uscire."]
def _cut9(a, b):
    x = _v9[int(a * _sr9):int(b * _sr9)].copy(); n = int(0.02 * _sr9); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
NV = {k: (_cut9(*_C9[i]), _T9[i]) for i, k in enumerate(['prima', 'dopo', 6, 18, 5, 16, 7, 19])}
TOPIC = {'prima': 'La home.', 'dopo': 'La home.', 6: 'I prodotti.', 18: 'I prodotti.', 5: 'La storia.', 16: 'La storia.', 7: 'Il museo.', 19: 'Il museo.'}
SEG = []; VO = []; t = 0.0; OLD_D = {}
for kind, ref, extra, pill in PLAN:
    if ref in NV:
        a, x = NV[ref]; d = len(a) / SR + 0.15 + 0.6; VO.append((t + 0.15, a, x))
        if kind == 'ep': OLD_D[ref] = Q.LEN[ref] + extra
    elif kind == 'own': d = extra; VO += [(t + o, a, x) for o, a, x in OWN_VO[ref]]
    else: d = Q.LEN[ref] + extra; VO.append((t + 0.15, Q.seg(ref)[0], Q.seg(ref)[1]))
    SEG.append((t, d, kind, ref, pill)); t += d
START = {g[3]: g[0] for g in SEG}
HOOK = START['prima']                          # qui entra la sigla del reel, intera
T_BB, T_VOI, T_YT = START['bb'], START['voi'], START['yt']
SPOT_T0 = T_BB + 4.0; SPOT_LEN = T_VOI - SPOT_T0
CALI_T0 = T_YT + 0.2 + len(Q.v7(5)) / SR + 0.3
TOTAL = CALI_T0 + 4.4
N = int(TOTAL * FPS)
vt = np.zeros(int((TOTAL + 1) * SR), np.float32)
for t0, a, _ in VO: o = int(t0 * SR); vt[o:o + len(a)] += a
hop = SR // FPS
rms = np.array([np.sqrt((vt[f * hop:(f + 1) * hop] ** 2).mean() + 1e-12) for f in range(N)])
db = 20 * np.log10(rms + 1e-9); db -= np.percentile(db[rms > 1e-4], 97)
VIZ = np.where(db > -9, 2, np.where(db > -18, 1, 0)); VIZ[(VIZ == 2) & (np.arange(N) % 5 == 0)] = 3

# ---------------- il palco: fondo verde, portatile, camera ----------------
BG = np.zeros((H, W, 3), np.uint8); BG[:] = VERDE[::-1]
grain = cv2.resize(P.carta, (W, H)).astype(np.int16); BG = np.clip(BG.astype(np.int16) + (grain - grain.mean()) * 0.35, 0, 255).astype(np.uint8)
SW, SH_ = Q.WW, Q.WH
# mockup vero: MacBook Pro 14" argento (html5-device-mockups, licenza MIT), schermo trasparente
_mb = cv2.imread('/home/claude/amarelli/ep/mockup_macbook14.png', cv2.IMREAD_UNCHANGED)
_k = SW / (1790 - 209 + 1)
_mb = _mb[:1112]                                                     # solo lo schermo: via la tastiera
MOCK = cv2.resize(_mb, (int(_mb.shape[1] * _k), int(_mb.shape[0] * _k)), interpolation=cv2.INTER_AREA)
LH, LW = MOCK.shape[:2]
SCR = (int(209 * _k), int(34 * _k), int(1790 * _k), int(1058 * _k))          # x0, y0, x1, y1 dello schermo
SX0 = SCR[0]; SY0 = SCR[1] + ((SCR[3] - SCR[1]) - SH_) // 2
SHADOW = np.zeros((LH + 200, LW + 200, 4), np.uint8); cv2.rectangle(SHADOW, (170, 230), (LW + 30, LH + 130), (20, 40, 30, 70), -1)
SHADOW = cv2.GaussianBlur(SHADOW, (0, 0), 40)
def cam_h(s, fx, fy, yaw, pitch, cy):
    """omografia dal portatile al fotogramma: rotazione 3D (gradi), scala, punto a fuoco (fx, fy nello schermo, 0..1) portato in (W/2, cy)"""
    f = 2600.0; cxl, cyl = LW / 2, LH / 2
    ya, pa = math.radians(yaw), math.radians(pitch)
    def proj(x, y):
        X, Y, Z = x - cxl, y - cyl, 0.0
        X, Z = X * math.cos(ya) + Z * math.sin(ya), -X * math.sin(ya) + Z * math.cos(ya)
        Y, Z = Y * math.cos(pa) - Z * math.sin(pa), Y * math.sin(pa) + Z * math.cos(pa)
        return X * f / (f + Z), Y * f / (f + Z)
    k = s * (W * 0.92) / LW
    fpx = proj(SX0 + fx * SW, SY0 + fy * SH_)
    src = np.float32([[0, 0], [LW, 0], [LW, LH], [0, LH]])
    dst = np.float32([[W / 2 + (px - fpx[0]) * k, cy + (py - fpx[1]) * k] for px, py in (proj(*p) for p in src)])
    return cv2.getPerspectiveTransform(src, dst)

def over(dst, rgba, Hm, size):
    w = cv2.warpPerspective(rgba, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = w[..., 3:4].astype(np.float32) / 255; dst[:] = (dst * (1 - a) + w[..., :3] * a).astype(np.uint8)

def stage(win, cam):
    fr = BG.copy(); s, fx, fy, yaw, pitch, cy = cam
    # inquadrature calme e pulite: push-in leggero, inclinazione appena accennata, mai fuori quadro
    s = min(1.16, 1 + (s - 1) * 0.35); yaw *= 0.25; pitch *= 0.2; fx = 0.5 + (fx - 0.5) * 0.45; fy = 0.5 + (fy - 0.5) * 0.45; cy = 800
    Hm = cam_h(s, fx, fy, yaw, pitch, cy)
    T = np.float64([[1, 0, -100], [0, 1, -100], [0, 0, 1]])
    over(fr, SHADOW, Hm @ T, None)
    lap = np.zeros((LH, LW, 4), np.uint8); lap[SCR[1]:SCR[3], SCR[0]:SCR[2], 3] = 255
    wsc = cv2.resize(win, (SCR[2] - SCR[0], SH_)) if win.shape[1] != SCR[2] - SCR[0] else win
    lap[SY0:SY0 + SH_, SCR[0]:SCR[0] + wsc.shape[1], :3] = wsc
    a_ = MOCK[..., 3:4].astype(np.float32) / 255; lap[..., :3] = (lap[..., :3] * (1 - a_) + MOCK[..., :3] * a_).astype(np.uint8)
    lap[..., 3] = np.maximum(lap[..., 3], MOCK[..., 3])
    over(fr, lap, Hm, None); return fr
def camlerp(a, b, q): return tuple(lerp(x, y, q) for x, y in zip(a, b))
WIDE = (1.0, 0.5, 0.5, -9, 4, 860)

# ---------------- segni rossi a mano ----------------
def scribble_circle(win, cx, cy, rx, ry, prog, seed=1):
    if prog <= 0: return
    rng = np.random.default_rng(seed); n = 80; m = int(n * 1.15 * min(1, prog))
    th = np.linspace(-0.6, 2 * np.pi * 1.15 - 0.6, n)
    jit = 1 + 0.05 * np.sin(th * 3 + rng.random() * 6)
    pts = np.stack([cx + rx * jit * np.cos(th), cy + ry * jit * np.sin(th)], 1)[:max(2, m)].astype(np.int32)
    cv2.polylines(win, [pts], False, ROSSO[::-1], 7, cv2.LINE_AA)
def scribble_arrow(win, p0, p1, prog):
    if prog <= 0: return
    q = min(1, prog); pe = (int(lerp(p0[0], p1[0], q)), int(lerp(p0[1], p1[1], q)))
    mid = ((p0[0] + pe[0]) / 2 + 30, (p0[1] + pe[1]) / 2 - 30)
    curve = np.array([[(1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * mid[0] + u * u * pe[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * mid[1] + u * u * pe[1]] for u in np.linspace(0, 1, 30)], np.int32)
    cv2.polylines(win, [curve], False, ROSSO[::-1], 7, cv2.LINE_AA)
    if q >= 1:
        d = np.array(pe) - curve[-4]; d = d / (np.linalg.norm(d) + 1e-6)
        for a in (2.6, -2.6):
            r = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) @ d
            cv2.line(win, pe, (int(pe[0] + r[0] * 34), int(pe[1] + r[1] * 34)), ROSSO[::-1], 7, cv2.LINE_AA)
_TL = {}
def text_lines(win, key):
    """righe di testo vere della pagina (profilo orizzontale dei pixel scuri)"""
    if key not in _TL:
        g = cv2.cvtColor(win, cv2.COLOR_BGR2GRAY); h, W_ = g.shape; x0, x1, y0, y1 = int(W_ * .05), int(W_ * .95), int(h * .08), int(h * .6)
        m = g[y0:y1, x0:x1] < 130; rows = m.sum(1) > W_ * 0.02; runs = []; st = None
        for i, v in enumerate(list(rows) + [False]):
            if v and st is None: st = i
            if not v and st is not None:
                if runs and st - runs[-1][1] <= 3: runs[-1] = (runs[-1][0], i)
                elif i - st >= 6: runs.append((st, i))
                st = None
        _TL[key] = [(b + y0, *(lambda xs: (xs.min() + x0, xs.max() + x0))(np.nonzero(m[a:b].any(0))[0])) for a, b in runs]
    return _TL[key]
def underline_lines(win, key, prog):
    L = text_lines(win, key); n = len(L)
    for i, (yb, xa, xb) in enumerate(L):
        q = cl(prog * n - i)
        if q <= 0: break
        xs = np.linspace(xa, lerp(xa, xb, q), 40); rng = np.random.RandomState(i)
        ys = yb + 4 + 1.2 * np.sin(xs / 37 + i) + rng.uniform(-0.4, 0.4)
        cv2.polylines(win, [np.stack([xs, ys], 1).astype(np.int32)], False, ROSSO[::-1], 4, cv2.LINE_AA)
def scribble_lines(win, x0, y0, x1, y1, prog):
    for i in range(5):
        q = cl(prog * 5 - i)
        if q <= 0: break
        yy = int(lerp(y0, y1, i / 4)); xs = np.linspace(x0, lerp(x0, x1, q), 20)
        pts = np.stack([xs, yy + 10 * np.sin(xs / 18)], 1).astype(np.int32); cv2.polylines(win, [pts], False, ROSSO[::-1], 6, cv2.LINE_AA)

# ---------------- grafica ----------------
def pil_rgba(im):
    a = np.array(im); return np.dstack([a[..., [2, 1, 0]], a[..., 3]])
def big_pill(text, bg, fg, size=46):
    f = P.ARCH(size); d = ImageDraw.Draw(Image.new('RGB', (1, 1))); bb = d.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 70, bb[3] - bb[1] + 36
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); dd.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg + (255,))
    dd.text((35, 18 - bb[1]), text, font=f, fill=fg + (255,)); return pil_rgba(im)
PILL = {'PRIMA': big_pill('PRIMA · il sito di oggi', LIQ, CREAM), 'DOPO': big_pill('DOPO · il concept', ROSSO, CREAM), 'BRAND': big_pill('BRAND BOOK', (37, 107, 94), CREAM)}
YTP = big_pill('     puntata intera su YouTube', (40, 40, 205), CREAM, 30); YTP = np.ascontiguousarray(YTP.copy())
ty = YTP.shape[0] // 2; cv2.fillPoly(YTP, [np.int32([[26, ty - 11], [26, ty + 11], [46, ty]])], (240, 235, 228, 255), cv2.LINE_AA)
YTS = P.text_rgba([('strumenti e tempo nel video intero', P.MONO(22), LIQ, W - 44, 22, 'rm')], W, 44)
HEAD = P.text_rgba([('Rifatto.', P.BOD(64), LIQ, 50, 40), ('EP.04 · AMARELLI', P.MONO(24), LIQ, 50, 112)], W, 150)
CONC = P.pill('concept non ufficiale · non affiliato ad Amarelli', (205, 200, 192), P.INK, P.MONO(22))
TITLE = P.text_rgba([('Ho rifatto il sito', P.BOD(96), CREAM, W // 2, 150, 'mm'), ('di Amarelli.', P.BODI(92), CREAM, W // 2, 255, 'mm')], W, 330)

SUBF = P.BODB(56); SUBC = {}
def sub_img(rows):
    key = '|'.join(rows)
    if key not in SUBC:
        d = ImageDraw.Draw(Image.new('RGB', (1, 1))); lh = 76
        im = Image.new('RGBA', (W, len(rows) * lh + 10), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        for k, rr in enumerate(rows):
            w_ = d.textlength(rr, font=SUBF); x = (W - w_) / 2; y = 5 + k * lh
            dd.rounded_rectangle((x - 18, y - 4, x + w_ + 18, y + lh - 6), 10, fill=(18, 14, 12, 235)); dd.text((x, y), rr, font=SUBF, fill=CREAM + (255,))
        SUBC[key] = pil_rgba(im)
    return SUBC[key]
SUBS = []
for t0, a, text in VO:
    rows = P.wrap(text, SUBF, 900); ch = [rows[k:k + 2] for k in range(0, len(rows), 2)]
    L = sum(len(' '.join(c)) for c in ch); tt = t0; ln = len(a) / SR
    for c in ch:
        dt = ln * len(' '.join(c)) / max(1, L); SUBS.append((tt, tt + dt + 0.12, c)); tt += dt

# Mel a tutto schermo, quando parla in camera
MB = 1.45
VISb = [cv2.resize(v, (int(P.MW * MB), int(P.MH * MB)), interpolation=cv2.INTER_AREA) for v in P.VIS]
bw, bh = VISb[0].shape[1], VISb[0].shape[0]
def mel_big(fr, f, feet=1820, sc=1.0):
    t = f / FPS; im = VISb[VIZ[min(f, N - 1)]]
    if sc != 1.0: im = cv2.resize(im, (int(bw * sc), int(bh * sc)), interpolation=cv2.INTER_AREA)
    bw_, bh_ = im.shape[1], im.shape[0]; talk = VIZ[max(0, f - 6):f + 1].mean()
    ang = 0.9 * np.sin(t * 1.3) + 0.6 * talk * np.sin(t * 4.1); pad = 40
    M = cv2.getRotationMatrix2D((bw_ / 2, bh_), ang, 1.0); M[:, 2] += pad
    w = cv2.warpAffine(im, M, (bw_ + 2 * pad, bh_ + pad), borderValue=(0, 0, 0, 0))
    P.paste_rgba(fr, w, W // 2 - bw_ // 2 - pad, feet - bh_ - pad)

SPOT_FR = None
def spot_load():
    p = sp.run(['ffmpeg', '-v', 'error', '-ss', str(Q.SKIP / FPS), '-i', Q.SPOT, '-t', str(SPOT_LEN + 0.3), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{Q.WW}x{Q.WH}', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, Q.WH, Q.WW, 3)
def ep_win(i, rel, nxt):
    te = min(Q.P0[i] - 0.15 + rel, nxt)
    sc = Q.scene_at(te)
    if sc is None: return np.full((Q.WH, Q.WW, 3), CREAM[::-1], np.uint8)
    t0, t1, fn, pill, labs = sc; return fn(cl((te - t0) / (t1 - t0)), te).copy()
NEXT = {5: Q.L0(6), 6: Q.L0(7), 7: Q.END(7) + 0.2, 18: Q.L0(19), 19: Q.F0 - 0.02}
WWr, WHr = Q.WW, Q.WH

def screen(t):
    """(immagine dello schermo, camera) per i segmenti nel portatile; None per le scene a tutto schermo"""
    s0, d, kind, ref, pill = [g for g in SEG if g[0] <= t][-1]; r = t - s0; q = ease(cl(r / d))
    if kind == 'ep':
        if ref in OLD_D: d0 = OLD_D[ref]; r = r * d0 / d; d = d0
        if ref == 16: w = Q.seq_frac('n_storia', 0, 1, r / d); return w, camlerp((1.05, 0.5, 0.5, 8, 3, 860), (1.35, 0.55, 0.5, -4, 2, 860), q)
        w = Q.page('storia', 470, 1.12, 760).copy() if ref == 5 else ep_win(ref, r, NEXT[ref])     # storia di oggi: inquadratura ferma, i segni restano sul testo
        if ref == 6 and r < Q.LEN[6] + 0.4: scribble_circle(w, WWr * 0.645, WHr * 0.53, WWr * 0.16, WHr * 0.33, (r - 2.4) / 0.8, 3)
        if ref == 5: underline_lines(w, 'storia', (r - 1.0) / 1.6)
        if ref == 7:
            if 0.4 < r < 1.6: scribble_arrow(w, (int(WWr * 0.3), int(WHr * 0.62)), (int(WWr * 0.49), int(WHr * 0.21)), (r - 0.4) / 0.5)
            if r > 2.9: scribble_circle(w, WWr * 0.55, WHr * 0.46, WWr * 0.33, WHr * 0.13, (r - 2.9) / 0.6, 5)
        cams = {6: ((1.0, 0.5, 0.5, -9, 4, 860), (1.3, 0.6, 0.55, -3, 2, 860)), 18: ((1.0, 0.5, 0.5, 9, 4, 860), (1.3, 0.5, 0.45, 2, 2, 860)),
                5: ((1.0, 0.5, 0.5, -8, 4, 860), (1.25, 0.5, 0.45, -2, 2, 860)), 7: ((1.0, 0.5, 0.5, 8, 4, 860), (1.45, 0.5, 0.2, 2, 2, 900)),
                19: ((1.0, 0.5, 0.5, -8, 4, 860), (1.5, 0.3, 0.55, -2, 2, 860))}
        a, b = cams[ref]; return w, camlerp(a, b, q)
    if ref == 'prima':
        if r < 5.4:
            w = Q.page('home', 0, 1.0).copy(); scribble_circle(w, WWr * 0.5, WHr * 0.6, WWr * 0.31, WHr * 0.13, (r - 1.9) / 0.9, 1)
            return w, camlerp((1.0, 0.5, 0.5, -10, 5, 860), (1.25, 0.5, 0.5, -3, 2, 860), ease(cl(r / 5.4)))
        tt = r - 5.4
        if tt < 1.3: w = Q.page('home', lerp(80, 2960, ease(cl(tt / 1.3))), 1.0).copy()
        else:
            w = Q.page('home', 2960, 1.0).copy(); scribble_circle(w, WWr * 0.78, WHr * 0.38, WWr * 0.21, WHr * 0.3, (tt - 1.4) / 0.8, 2)
        return w, camlerp((1.25, 0.5, 0.5, -3, 2, 860), (1.45, 0.66, 0.68, 4, 2, 860), ease(cl(tt / 3.2)))
    if ref == 'dopo':
        if r < 3.2: w = Q.hero_wait(r / 3.2)
        elif r < 7.4: w = Q.hero((r - 3.2) * FPS / (len(Q.hero_frames()) - 1))
        elif r < 8.9: w = Q.seq_frac('n_reveal', 0, 0.45, (r - 7.4) / 1.5)
        else: w = Q.seq_frac('n_hover', 0, 1, (r - 8.9) / (d - 8.9))
        cam = camlerp((1.0, 0.5, 0.5, 10, 4, 860), (1.0, 0.5, 0.5, 3, 2, 860), ease(cl(r / 7.4))) if r < 8.9 else camlerp((1.0, 0.5, 0.5, 3, 2, 860), (1.6, 0.62, 0.42, -3, 1, 880), ease(cl((r - 8.9) / 2.0)))
        return w, cam
    if ref == 'bb':
        if r < 1.9:
            w = Q.still('p0', 640, 360, 1.0) if r < 0.95 else Q.still('p3', 420, 560, 1.15)
            return w, camlerp((1.0, 0.5, 0.5, -9, 4, 860), (1.1, 0.5, 0.5, -4, 2, 860), ease(cl(r / 1.9)))
        if r < 4.0:
            fi = int(Q.CLICK - 24 + (r - 1.9) / 2.1 * 64)
            w = Q.im3(Q.SEQ['n_teatro'][min(fi, Q.NCAP - 1)]).copy()
            if Q.CLICK - 9 <= fi <= Q.CLICK + 3:
                qq = ease(cl((fi - (Q.CLICK - 9)) / 8)); Q.cursor(w, lerp(Q.WW * 0.8, Q.PLAYXY[0], qq), lerp(Q.WH * 0.85, Q.PLAYXY[1], qq), press=cl((fi - Q.CLICK + 1) / 3) if fi >= Q.CLICK - 1 else 0)
            return w, (1.1, 0.5, 0.5, -4, 2, 860)
        k = min(len(SPOT_FR) - 1, int((r - 4.0) * FPS)); w = SPOT_FR[k]
        return w, camlerp((1.1, 0.5, 0.5, -4, 2, 860), (1.06, 0.5, 0.5, 0, 0, 860), ease(cl((r - 4.0) / 1.2)))
    return None, None

def lab_on(fr, kind, text, ok, age, y=1230):
    lb = Q.label(kind, text, ok); s = 1.25; lb = cv2.resize(lb, (int(lb.shape[1] * s), int(lb.shape[0] * s)), interpolation=cv2.INTER_AREA)
    Q.show_label(fr, lb, W // 2 - lb.shape[1] // 2, y, age)
LABS = {'prima': [(1.9, 'UI', 'solo una foto con una scritta', False), (5.8, 'UX', 'le latte: in fondo, vicino al museo', False)],
        'dopo': [(1.3, 'NUOVO', 'si apre il sipario', True), (6.6, 'UI', 'arrivano le dodici latte', True), (8.9, 'UX', 'passi sopra: si apre', True)],
        6: [(3.4, 'UX', 'bottiglie, non latte', False)], 18: [(2.4, 'UX', 'le dodici in vetrina', True)], 5: [(1.6, 'UX', '300 anni in un paragrafo', False)],
        16: [(1.6, 'UX', 'sei quadri, dal 1731 a oggi', True)], 7: [(1.8, 'FEATURE', 'il museo è su un altro sito', False)], 19: [(1.2, 'FEATURE', 'il museo si prenota qui', True)],
        'bb': [(0.1, 'UI', 'il brand book', True), (1.95, 'NUOVO', 'lo spot è dietro il sipario', True), (4.3, 'YOUTUBE', 'lo spot intero è su YouTube', True)]}

def frame(f):
    t = f / FPS; s0, d, kind, ref, pill = [g for g in SEG if g[0] <= t][-1]; r = t - s0
    if ref == 'hook':                                  # il film di Arlecchino, tagliato in verticale, con il titolo
        h = Q.hero(r * FPS / (len(Q.hero_frames()) - 1)); cxr = 0.62 if r < 5.0 else lerp(0.62, 0.52, ease(cl((r - 5.0) / 1.0)))
        cw = int(Q.WH * 0.75); x0 = int(np.clip(cxr * Q.WW - cw / 2, 0, Q.WW - cw)); crop = h[:, x0:x0 + cw]
        z = lerp(1.0, 1.06, r / d); fr = np.zeros((H, W, 3), np.uint8); fr[:] = LIQ[::-1]
        ch = int(W / cw * Q.WH * z); im = cv2.resize(crop, (int(W * z), ch), interpolation=cv2.INTER_CUBIC)
        y0 = 330; fr[y0:y0 + min(ch, H - y0), :] = im[:min(ch, H - y0), (im.shape[1] - W) // 2:(im.shape[1] - W) // 2 + W]
        P.paste_rgba(fr, TITLE, 0, 0, ease(cl(r * 3)))
    elif ref == 'ciao':
        fr = BG.copy(); mel_big(fr, f)
    elif ref == 'voi':
        fr = BG.copy(); card = Q.voi_card(r); cw_ = 1000; card = cv2.resize(card, (cw_, int(cw_ * Q.WH / Q.WW)), interpolation=cv2.INTER_AREA)
        fr[190:190 + card.shape[0], 40:40 + cw_] = card; mel_big(fr, f, 1880, 0.8)
    elif ref == 'yt':
        fr = BG.copy(); k = ease(cl(r * 2.5))
        cv2.rectangle(fr, (40, 190), (1040, 753), LIQ[::-1], -1)
        tx = P.text_rgba([('Video intero', P.BOD(96), CREAM, W // 2, 330, 'mm'), ('su YouTube', P.BODI(76), Q.VERDE, W // 2, 440, 'mm'),
                          ('strumenti, tempo e processo creativo', P.MONO(30), CREAM, W // 2, 550, 'mm'),
                          ('E voi? Like o commento: lo mostriamo ad Amarelli?', P.ARCH(32), Q.VERDE, W // 2, 650, 'mm')], W, H)
        P.paste_rgba(fr, tx, 0, 0, k)
        if t < CALI_T0: mel_big(fr, f, 1880, 0.8)
        Q.hug_end(fr, t, CALI_T0, W // 2 + 40, 1890, 900, (W // 2 - 220, 1580), 440)
    else:
        w, cam = screen(t); fr = stage(w, cam)
        if pill: pl = PILL[pill]; P.paste_rgba(fr, pl, W // 2 - pl.shape[1] // 2, 300, ease(cl(r * 4)))
        for (ta, kd, tx_, ok) in LABS.get(ref, []):
            if r >= ta and not any(r >= tb > ta for (tb, *_x) in LABS.get(ref, [])): lab_on(fr, kd, tx_, ok, r - ta)
    if ref != 'hook':
        P.paste_rgba(fr, HEAD, 0, 0)
    if t >= 2.0 and t < CALI_T0:
        a = ease(cl((t - 2.0) * 3)); P.paste_rgba(fr, YTP, W - YTP.shape[1] - 40, 46, a); P.paste_rgba(fr, YTS, 0, 46 + YTP.shape[0] + 6, a)
    for sa, sb, rows in SUBS:
        if sa <= t < sb and ref not in ('voi', 'yt') or (sa <= t < sb and ref in ('voi', 'yt')):
            if sa <= t < sb:
                yy = 1440 if ref not in ('ciao', 'voi', 'yt') else (420 if ref == 'ciao' else 770)
                if ref == 'hook': yy = 1700
                P.paste_rgba(fr, sub_img(rows), 0, yy); break
    if ref not in ('hook',): P.paste_rgba(fr, CONC, W // 2 - CONC.shape[1] // 2, H - 70)
    return fr

def render(path, a=0, b=None):
    global SPOT_FR
    SPOT_FR = spot_load(); b = b or N
    enc = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', path], stdin=sp.PIPE)
    for f in range(a, b): enc.stdin.write(frame(f).tobytes())
    enc.stdin.close(); enc.wait()

def events():
    ev = [(0.0, 'wh2'), (1.45, 'tap'), (1.55, 'tin'), (2.95, 'riser'), (3.15, 'pop'), (3.3, 'tick'), (5.0, 'wh1'), (5.6, 'pop'), (6.4, 'tick'), (START['ciao'], 'wh2')]
    for s0, d, kind, ref, pill in SEG[2:]:
        ev.append((s0, 'wh1'))
        if pill: ev.append((s0 + 0.05, 'pop'))
        for (ta, *_x) in LABS.get(ref, []): ev.append((s0 + ta, 'tick'))
    P_, D_ = START['prima'], START['dopo']
    ev += [(P_ + 1.2, 'paper'), (P_ + 4.4, 'wh2'), (P_ + 5.8, 'paper'), (D_ + 2.2 + 1.45, 'tap'), (D_ + 2.2 + 1.55, 'tin'), (D_ + 4.5, 'wh2'), (D_ + 6.5, 'wh1'),
           (START[6] + 2.4, 'paper'), (START[5] + 1.2, 'paper'), (START[7] + 1.6, 'paper'),
           (T_BB + 0.95, 'wh1'), (T_BB + 1.9, 'wh1'), (T_BB + 1.9 + 24 / 64 * 2.1, 'tap'), (T_BB + 1.9 + 24 / 64 * 2.1 + 0.1, 'paper'),
           (T_VOI, 'pop'), (T_YT, 'pop'), (CALI_T0, 'wh1'), (CALI_T0 + 0.7, 'thump'), (CALI_T0 + 0.75, 'purr')]
    return ev

if __name__ == '__main__':
    print('reel', round(TOTAL, 1), 's, sigla a', round(HOOK, 2))
    a = int(float(sys.argv[1]) * FPS) if len(sys.argv) > 2 else 0; b = int(float(sys.argv[2]) * FPS) if len(sys.argv) > 2 else None
    render(Q.E + 'out/reel5_v.mp4' if b is None else '/tmp/reel5_test.mp4', a, b)
