"""Reel 9:16 v3 (Instagram e TikTok) — il teatro delle latte. Solo frasi intere, nel loro ordine.
gancio (lo spettacolo + «Oggi prendo…») | jingle | Ciao | le latte = tesoro, ma il sito non le mostra |
le dodici latte | Arlecchino | si apre il sipario | ogni latta è un personaggio | lo spot dentro il sito |
«Secondo voi…?» | rimando al video intero su YouTube
uso: python3 reel3.py [start end]"""
import sys, subprocess as sp, numpy as np, cv2
_a = sys.argv[:]; sys.argv = [sys.argv[0]]
import ep3 as Q
P = Q.P
sys.argv = _a
from PIL import Image, ImageDraw
W, H, FPS, SR = 1080, 1920, 24, 48000
YT = 'yt'
ORDER = [0, 1, 3, 4, 9, 10, 14, 20, 23, YT]
GAPX = {4: 0.4, 14: 0.8, 23: 0.3}
HERO_END = 8.0                                 # il gancio: il film di Arlecchino, solo suono e musica
SPOT_R = 6.0                                   # secondi di spot dentro il sito
YTA = Q.v4(2); YTL = Q.L4[2]                       # «Il video intero, con tutti gli strumenti che ho usato, è su YouTube.»
def LEN(i): return len(YTA) / SR if i == YT else Q.LEN[i]
def TEXT(i): return YTL if i == YT else Q.LINES[i]
T = {}; t = HERO_END + 0.15
for i in ORDER:
    T[i] = t
    if i == Q.SI: t += Q.S_PLAY + SPOT_R + 0.4; continue
    t += LEN(i) + 0.45 + GAPX.get(i, 0)
TOTAL = t + 1.4
N = int(TOTAL * FPS)
HOOK = round(T[1] + LEN(1) + 0.3, 3)

vt = np.zeros(int((TOTAL + 1) * SR), np.float32)
for i in ORDER:
    a = YTA if i == YT else Q.seg(i)[0]; o = int((T[i] + (Q.S_LINE if i == Q.SI else 0)) * SR); vt[o:o + len(a)] += a
hop = SR // FPS
rms = np.array([np.sqrt((vt[f * hop:(f + 1) * hop] ** 2).mean() + 1e-12) for f in range(N)])
db = 20 * np.log10(rms + 1e-9); db -= np.percentile(db[rms > 1e-4], 97)
VIZ = np.where(db > -9, 2, np.where(db > -18, 1, 0)); VIZ[(VIZ == 2) & (np.arange(N) % 5 == 0)] = 3

carta = P.carta
base = cv2.resize(carta, (W, W)); base = np.vstack([base, cv2.resize(carta, (W, H - W))])
for i in range(0, W, 30):
    for j in range(H - 40, H, 20):
        cv2.rectangle(base, (i, j), (i + 29, j + 19), (190, 110, 40) if ((i // 30) + (j // 20)) % 2 == 0 else (250, 245, 240), -1)
P.paste_rgba(base, P.text_rgba([('Rifatto.', P.BOD(86), P.INK, 60, 290), ('EP.04 · AMARELLI', P.MONO(28), P.INK, 60, 390)], W, 460), 0, 0)
CONC = P.pill('concept non ufficiale · non affiliato ad Amarelli', (205, 200, 192), P.INK, P.MONO(22))
CX, CY, CW, CH = 40, 470, 1000, 563
cv2.rectangle(base, (CX - 6, CY - 6), (CX + CW + 5, CY + CH + 5), P.INK[::-1], -1)
SUBF = P.BODB(50); SUBC = {}
def sub_img(rows):
    key = '|'.join(rows)
    if key not in SUBC:
        d = ImageDraw.Draw(Image.new('RGB', (1, 1))); lh = 68
        im = Image.new('RGBA', (W, len(rows) * lh + 10), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        for k, rr in enumerate(rows):
            w_ = d.textlength(rr, font=SUBF); x = 60; y = 5 + k * lh
            dd.rectangle((x - 16, y - 4, x + w_ + 16, y + lh - 8), fill=(18, 14, 12, 235)); dd.text((x, y), rr, font=SUBF, fill=P.CREAM + (255,))
        a = np.array(im); SUBC[key] = np.dstack([a[..., [2, 1, 0]], a[..., 3]])
    return SUBC[key]
SUBS = []
for i in ORDER:
    rows = P.wrap(TEXT(i), SUBF, 640); ch = [rows[k:k + 2] for k in range(0, len(rows), 2)]
    L = sum(len(' '.join(c)) for c in ch); tt = T[i] + (Q.S_LINE if i == Q.SI else 0)
    for c in ch:
        dt = LEN(i) * len(' '.join(c)) / max(1, L); SUBS.append((tt, tt + dt + 0.12, c)); tt += dt
MS = 0.78
VISr = [cv2.resize(v, (int(P.MW * MS), int(P.MH * MS)), interpolation=cv2.INTER_AREA) for v in P.VIS]
mw, mh = VISr[0].shape[1], VISr[0].shape[0]
SHr = cv2.resize(P.SH, (int(P.SH.shape[1] * MS), P.SH.shape[0]))
FEET = H - 46; MX = W - mw - 40
def mel(fr, f):
    t = f / FPS; im = VISr[VIZ[min(f, N - 1)]]; talk = VIZ[max(0, f - 6):f + 1].mean()
    ang = 0.9 * np.sin(t * 1.3) + 0.6 * talk * np.sin(t * 4.1); pad = 26
    M = cv2.getRotationMatrix2D((mw / 2, mh), ang, 1.0); M[:, 2] += pad
    w = cv2.warpAffine(im, M, (mw + 2 * pad, mh + pad), borderValue=(0, 0, 0, 0))
    P.paste_rgba(fr, SHr, MX - 24, FEET - 12); P.paste_rgba(fr, w, MX - pad, FEET - mh - pad)

def ep_time(t):
    cur = None
    for i in ORDER:
        if t >= T[i] - 0.15: cur = i
    if cur is None or cur == YT: return cur, None
    rel = t - T[cur]
    if rel <= LEN(cur): return cur, Q.P0[cur] + rel
    g = LEN(cur) + 0.45 + GAPX.get(cur, 0)
    nxt = cur + 1 if cur + 1 < Q.NL else cur
    epg = Q.L0(nxt) - 0.02 - Q.END(cur)
    te = Q.END(cur) + (rel - LEN(cur)) / max(0.01, g - LEN(cur)) * epg
    return cur, min(te, Q.L0(nxt) - 0.02)

SPOT_FR = None
def spot_load():
    p = sp.run(['ffmpeg', '-v', 'error', '-ss', str(Q.SKIP / FPS), '-i', Q.SPOT, '-t', str(SPOT_R + 0.5), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}'.replace(f'{W}x{H}', '1920x1080'), '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, 1080, 1920, 3)

def window(t):
    if t < HERO_END:                                # gancio: lo spettacolo di Arlecchino a velocità vera
        return Q.hero(t * FPS / (len(Q.hero_frames()) - 1)), None
    i, te = ep_time(t)
    if i == YT: return None, None
    if i == Q.SI:                                   # il teatro: sipario e spot dentro il sito
        ft = t - T[i] + 0.0; fi = int(ft * FPS)
        win = Q.im3(Q.SEQ['n_teatro'][min(fi, Q.NCAP - 1)]).copy()
        if Q.CLICK - 9 <= fi <= Q.CLICK + 3:
            q = Q.ease(Q.cl((fi - (Q.CLICK - 9)) / 8)); cx = Q.lerp(Q.WW * 0.8, Q.PLAYXY[0], q); cy = Q.lerp(Q.WH * 0.85, Q.PLAYXY[1], q)
            Q.cursor(win, cx, cy, press=Q.cl((fi - Q.CLICK + 1) / 3) if fi >= Q.CLICK - 1 else 0)
        if ft >= Q.S_PLAY:
            k = min(len(SPOT_FR) - 1, int((ft - Q.S_PLAY) * FPS)); win = Q.paste_in(win, SPOT_FR[k])
        return win, 'NUOVO'
    s = Q.scene_at(te)
    if s is None: return np.full((Q.WH, Q.WW, 3), P.CREAM[::-1], np.uint8), None
    t0, t1, fn, pill, labs = s; win = fn(Q.cl((te - t0) / (t1 - t0)), te).copy()
    for (tr, kind, text, ok, x, y) in labs:
        if any(l2[5] == y and l2[0] > tr and te >= t0 + l2[0] for l2 in labs): continue
        Q.show_label(win, Q.label(kind, text, ok), x, y, te - (t0 + tr))
    return win, pill

PILLS = {'OGGI': P.pill('OGGI · amarelli.it', P.INK, P.CREAM, P.ARCH(34)), 'NUOVO': P.pill('NUOVO · concept', P.RED, P.CREAM, P.ARCH(34)),
         'BRAND': P.pill('BRAND BOOK · concept', (37, 107, 94), P.CREAM, P.ARCH(34))}
def end_card(fr, t):
    k = P.ease(min(1, t * 2.5))
    cv2.rectangle(fr, (CX, CY), (CX + CW, CY + CH), Q.LIQ[::-1], -1)
    tx = P.text_rgba([('Video intero', P.BOD(84), P.CREAM, W // 2, CY + 200, 'mm'), ('su YouTube', P.BODI(66), Q.VERDE, W // 2, CY + 300, 'mm'),
                      ('strumenti e processo creativo', P.MONO(28), P.CREAM, W // 2, CY + 420, 'mm')], W, H)
    P.paste_rgba(fr, tx, 0, 0, k)

def render(path, a=0, b=None):
    global SPOT_FR
    SPOT_FR = spot_load()
    b = b or N
    enc = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', path], stdin=sp.PIPE)
    for f in range(a, b):
        t = f / FPS; fr = base.copy()
        win, pill = window(t)
        if win is None: end_card(fr, t - (T[YT] - 0.15))
        else:
            fr[CY:CY + CH, CX:CX + CW] = cv2.resize(win, (CW, CH), interpolation=cv2.INTER_AREA)
            if pill: P.paste_rgba(fr, PILLS[pill], CX + 18, CY + CH - 66)
        for sa, sb, rows in SUBS:
            if sa <= t < sb: P.paste_rgba(fr, sub_img(rows), 0, 1110); break
        P.paste_rgba(fr, CONC, W // 2 - CONC.shape[1] // 2, CY + CH + 22)
        mel(fr, f); enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()

def events():
    ev = [(0.0, 'wh2'), (1.45, 'tap'), (1.55, 'tin'), (2.95, 'riser'), (3.15, 'pop'), (3.3, 'tick'), (5.0, 'wh1'), (5.6, 'pop'), (6.4, 'tick'),
          (HERO_END - 1.05, 'riser'), (HERO_END - 0.2, 'thump'), (T[0] - 0.1, 'pop')]
    for i in ORDER:
        if i in (Q.SI, YT): continue
        ev.append((T[i] - 0.15, 'wh1'))
        for s in Q.S:
            if Q.L0(i) - 0.01 <= s[0] < (Q.P0[i] + LEN(i) + 0.2):
                for (tr, kind, text, ok, x, y) in s[4]:
                    if tr <= LEN(i) + 0.4: ev.append((T[i] + (s[0] + tr - Q.P0[i]), 'pop' if not ok else 'tick'))
    ev += [(T[Q.SI] + Q.CLICK / FPS, 'tap'), (T[Q.SI] + Q.CLICK / FPS + 0.1, 'paper'), (T[YT] - 0.3, 'wh2'), (T[YT], 'pop')]
    return ev

if __name__ == '__main__':
    print('reel', round(TOTAL, 1), 's, jingle a', HOOK)
    a = int(float(sys.argv[1]) * FPS) if len(sys.argv) > 2 else 0; b = int(float(sys.argv[2]) * FPS) if len(sys.argv) > 2 else None
    render(Q.E + 'out/reel3_v.mp4' if b is None else '/tmp/reel3_test.mp4', a, b)
