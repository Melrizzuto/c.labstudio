"""Reel 9:16 v4 (Instagram e TikTok) — il trailer della puntata YouTube.
gancio: film di Arlecchino + «Guarda cosa ho fatto…» + «Ciao, sono Mel…» | sigla corta | Prima | Dopo | montaggio |
brand book e spot (assaggio) | «E voi, cosa ne pensate?…» | «Quali strumenti…? Te lo dico su YouTube» | Calì sulla testa con le fusa.
Per tutto il reel: etichetta fissa «puntata intera su YouTube».
uso: python3 reel4.py [start end]"""
import sys, subprocess as sp, numpy as np, cv2
_a = sys.argv[:]; sys.argv = [sys.argv[0]]
import ep3 as Q
P = Q.P
sys.argv = _a
from PIL import Image, ImageDraw
W, H, FPS, SR = 1080, 1920, 24, 48000
lerp, ease, cl = Q.lerp, Q.ease, Q.cl

HOOK = 8.1                                     # fine del gancio: qui entra la sigla corta
VO = [(0.4, Q.v7(1), Q.L7[1]), (4.6, Q.seg(0)[0], Q.seg(0)[1]),
      (8.4, Q.v7(2), Q.L7[2]), (15.75, Q.v7(3), Q.L7[3]), (27.0, Q.v7(4), Q.L7[4]),
      (35.6, Q.VOI, Q.LVOI), (44.8, Q.v7(5), Q.L7[5])]
T_VOI, T_YT = 35.5, 44.6
CALI_T0 = 44.8 + len(Q.v7(5)) / SR + 0.3
TOTAL = CALI_T0 + 3.3
N = int(TOTAL * FPS)
vt = np.zeros(int((TOTAL + 1) * SR), np.float32)
for t0, a, _ in VO: o = int(t0 * SR); vt[o:o + len(a)] += a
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
# etichetta fissa: la puntata intera è su YouTube
YTP = P.pill('     puntata intera su YouTube', (40, 40, 205), P.CREAM, P.ARCH(30))
YTP = np.ascontiguousarray(YTP.copy()); ty = YTP.shape[0] // 2; cv2.fillPoly(YTP, [np.int32([[24, ty - 11], [24, ty + 11], [44, ty]])], (240, 235, 228, 255), cv2.LINE_AA)
YTX, YTY = W - YTP.shape[1] - 50, 330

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
for t0, a, text in VO:
    rows = P.wrap(text, SUBF, 640); ch = [rows[k:k + 2] for k in range(0, len(rows), 2)]
    L = sum(len(' '.join(c)) for c in ch); tt = t0; ln = len(a) / SR
    for c in ch:
        dt = ln * len(' '.join(c)) / max(1, L); SUBS.append((tt, tt + dt + 0.12, c)); tt += dt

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

SPOT_FR = None
def spot_load():
    p = sp.run(['ffmpeg', '-v', 'error', '-ss', str(Q.SKIP / FPS), '-i', Q.SPOT, '-t', '5.0', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, 1080, 1920, 3)
def lab(win, kind, text, ok, t, ta, y=40):
    Q.show_label(win, Q.label(kind, text, ok), 40, y, t - ta)

def window(t):
    if t < HOOK: return Q.hero(t * FPS / (len(Q.hero_frames()) - 1)), None
    if t < 9.2: return Q.card('Prima.', 'il sito di oggi', P.CREAM, P.INK, (t - HOOK) / 1.1), 'OGGI'
    if t < 12.5:
        q = ease(cl((t - 9.2) / 3.3)); w = Q.page_focus('home', 720, lerp(330, 380, q), lerp(1.0, 1.25, q)).copy()
        lab(w, 'UI', 'solo una foto con una scritta', False, t, 9.5); return w, 'OGGI'
    if t < 15.6:
        tt = t - 12.5
        if tt < 1.4: w = Q.page('home', lerp(80, 2960, ease(cl(tt / 1.4))), 1.0).copy()
        else: q = ease(cl((tt - 1.4) / 1.7)); w = Q.page_focus('home', lerp(720, 1000, q), lerp(3320, 3300, q), lerp(1.0, 1.5, q)).copy()
        lab(w, 'UX', 'le latte: in fondo, vicino al museo', False, t, 12.7); return w, 'OGGI'
    if t < 16.6: return Q.card('Dopo.', 'il sito nuovo', Q.LIQ, P.CREAM, (t - 15.6) / 1.0), 'NUOVO'
    if t < 17.8:
        w = Q.hero_wait((t - 16.6) / 1.2).copy(); lab(w, 'NUOVO', 'il teatro delle latte', True, t, 16.75); return w, 'NUOVO'
    if t < 20.1: return Q.hero((t - 17.8) * FPS / (len(Q.hero_frames()) - 1)), 'NUOVO'
    if t < 22.1:
        w = Q.seq_frac('n_reveal', 0, 0.45, (t - 20.1) / 2.0).copy(); lab(w, 'UI', 'arrivano le dodici latte', True, t, 20.2); return w, 'NUOVO'
    if t < 24.9:
        w = Q.seq_frac('n_hover', 0, 1, (t - 22.1) / 2.8).copy(); lab(w, 'UX', 'passi sopra: si apre', True, t, 22.3); return w, 'NUOVO'
    if t < 26.0: return Q.seq_frac('n_comp', 0, 0.5, (t - 24.9) / 1.1), 'NUOVO'
    if t < 27.1: return Q.seq_frac('n_storia', 0.05, 0.6, (t - 26.0) / 1.1), 'NUOVO'
    if t < 28.9:
        w = (Q.still('p0', 640, 360, lerp(1.0, 1.05, (t - 27.1) / 0.9)) if t < 28.0 else Q.still('p3', 420, 560, 1.15)).copy()
        lab(w, 'UI', 'il brand book', True, t, 27.2); return w, 'BRAND'
    if t < 31.0:
        fi = int(Q.CLICK - 24 + (t - 28.9) / 2.1 * 64)
        w = Q.im3(Q.SEQ['n_teatro'][min(fi, Q.NCAP - 1)]).copy()
        if Q.CLICK - 9 <= fi <= Q.CLICK + 3:
            q = ease(cl((fi - (Q.CLICK - 9)) / 8)); Q.cursor(w, lerp(Q.WW * 0.8, Q.PLAYXY[0], q), lerp(Q.WH * 0.85, Q.PLAYXY[1], q), press=cl((fi - Q.CLICK + 1) / 3) if fi >= Q.CLICK - 1 else 0)
        return w, 'NUOVO'
    if t < T_VOI:
        k = min(len(SPOT_FR) - 1, int((t - 31.0) * FPS)); w = Q.paste_in(Q.im3(Q.SEQ['n_teatro'][Q.NCAP - 1]), SPOT_FR[k])
        lab(w, 'YOUTUBE', 'lo spot intero è su YouTube', True, t, 31.3); return w, 'NUOVO'
    if t < T_YT: return Q.voi_card(t - T_VOI), None
    return None, None

PILLS = {'OGGI': P.pill('OGGI · amarelli.it', P.INK, P.CREAM, P.ARCH(34)), 'NUOVO': P.pill('NUOVO · concept', P.RED, P.CREAM, P.ARCH(34)),
         'BRAND': P.pill('BRAND BOOK · concept', (37, 107, 94), P.CREAM, P.ARCH(34))}
def end_card(fr, t):
    k = ease(min(1, t * 2.5))
    cv2.rectangle(fr, (CX, CY), (CX + CW, CY + CH), Q.LIQ[::-1], -1)
    tx = P.text_rgba([('Video intero', P.BOD(84), P.CREAM, W // 2, CY + 190, 'mm'), ('su YouTube', P.BODI(66), Q.VERDE, W // 2, CY + 290, 'mm'),
                      ('strumenti, tempo e processo creativo', P.MONO(28), P.CREAM, W // 2, CY + 390, 'mm'),
                      ('E voi? Like o commento: lo mostriamo ad Amarelli?', P.ARCH(30), Q.VERDE, W // 2, CY + 480, 'mm')], W, H)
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
        if win is None: end_card(fr, t - T_YT)
        else:
            fr[CY:CY + CH, CX:CX + CW] = cv2.resize(win, (CW, CH), interpolation=cv2.INTER_AREA)
            if pill: P.paste_rgba(fr, PILLS[pill], CX + 18, CY + CH - 66)
        if t >= 2.0: P.paste_rgba(fr, YTP, YTX, YTY, ease(cl((t - 2.0) * 3)))
        for sa, sb, rows in SUBS:
            if sa <= t < sb: P.paste_rgba(fr, sub_img(rows), 0, 1110); break
        P.paste_rgba(fr, CONC, W // 2 - CONC.shape[1] // 2, CY + CH + 22)
        mel(fr, f)
        Q.cali_on(fr, t, CALI_T0, MX + mw / 2 + 4, FEET - mh + int(120 * MS), int(P.MW * 0.56 * MS), W + 200)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()

CLICK_T = 28.9 + 24 / 64 * 2.1
def events():
    ev = [(0.0, 'wh2'), (1.45, 'tap'), (1.55, 'tin'), (2.95, 'riser'), (3.15, 'pop'), (3.3, 'tick'), (5.0, 'wh1'), (5.6, 'pop'), (6.4, 'tick'),
          (HOOK - 1.05, 'riser')]
    ev += [(HOOK + 0.05, 'pop'), (9.2, 'wh1'), (9.5, 'pop'), (12.5, 'wh2'), (12.7, 'pop'), (15.6, 'wh1'), (16.6, 'wh1'), (16.75, 'tick'),
           (17.8 + 1.45, 'tap'), (17.8 + 1.55, 'tin'), (20.1, 'wh2'), (20.2, 'tick'), (22.1, 'wh1'), (22.3, 'tick'), (24.9, 'wh1'), (26.0, 'wh1'),
           (27.1, 'wh2'), (27.2, 'tick'), (28.0, 'wh1'), (28.9, 'wh1'), (CLICK_T, 'tap'), (CLICK_T + 0.1, 'paper'), (31.3, 'tick'),
           (T_VOI - 0.3, 'wh2'), (T_VOI, 'pop'), (T_YT - 0.3, 'wh2'), (T_YT, 'pop'),
           (CALI_T0, 'wh1'), (CALI_T0 + Q.CALI_JUMP, 'tap'), (CALI_T0 + Q.CALI_JUMP + 0.05, 'purr')]
    return ev

if __name__ == '__main__':
    print('reel', round(TOTAL, 1), 's, sigla a', HOOK)
    a = int(float(sys.argv[1]) * FPS) if len(sys.argv) > 2 else 0; b = int(float(sys.argv[2]) * FPS) if len(sys.argv) > 2 else None
    render(Q.E + 'out/reel4_v.mp4' if b is None else '/tmp/reel4_test.mp4', a, b)
