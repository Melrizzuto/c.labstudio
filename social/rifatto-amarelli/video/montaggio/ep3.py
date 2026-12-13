"""Rifatto ep.04 Amarelli, versione 3 (YouTube 16:9) — il teatro delle latte.
Racconto: 1) il sito di oggi e i suoi problemi  2) il processo creativo (brand book, latte, Arlecchino, pre-produzione)
3) il sito nuovo  4) lo spot dentro il sito, dietro il sipario  5) strumenti e budget.
uso: python3 ep3.py [start end]   (secondi, per provini)
"""
import sys, json, subprocess as sp, numpy as np, cv2, glob
_argv = sys.argv[:]; sys.argv = [sys.argv[0]]
import ep as P
sys.argv = _argv
from PIL import Image, ImageDraw
E, A = P.E, P.A
W, H, FPS, SR = 1920, 1080, 24, 48000
WX, WY, WW, WH = P.WX, P.WY, P.WW, P.WH
INK, CREAM, RED, LIME, BLUE = P.INK, P.CREAM, P.RED, P.LIME, P.BLUE
GREEN = (46, 125, 72); VERDE = (82, 184, 162); LIQ = (26, 21, 19)
ease = P.ease
cl = lambda x: float(np.clip(x, 0, 1))
def lerp(a, b, t): return a + (b - a) * t

# ---------------- voce: due registrazioni, un solo racconto ----------------
def loadw(p):
    b = sp.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.float32)
V2, V3, V4 = loadw(E + 'voice2.wav'), loadw(E + 'voice3.wav'), loadw(E + 'voice4.wav')
# voice4: [promessa all'inizio, 'come promesso' prima degli strumenti, rimando a YouTube del reel]
VS4 = [[0.0, 4.73], [5.09, 8.91], [9.25, 13.66]]
L4 = ['Gli strumenti che ho usato ve li dico alla fine. Quindi restate fino in fondo.', 'E adesso, come promesso, vi dico gli strumenti che ho usato.', 'Il video intero, con tutti gli strumenti che ho usato, è su YouTube.']
def v4(j): a, b = VS4[j]; return V4[int(a * SR):int(b * SR)]
# voice5: il nuovo racconto (9 frasi), voice6: «Bello, vero?»
V5, V6 = loadw(E + 'voice5.wav'), loadw(E + 'voice6.wav')
VS5 = [[0.0, 6.88], [7.24, 20.6], [21.01, 35.57], [35.9, 42.91], [43.23, 45.98], [46.28, 61.73], [61.98, 66.88], [67.19, 70.55], [70.8, 72.5]]
L5 = ["Se sei curioso di sapere quali strumenti ho usato e quanto tempo ci ho messo, guarda il video fino in fondo.",
      "Ma sul sito di oggi, in apertura, c'è solo una foto con una scritta sopra. E le latte compaiono in fondo, vicino al museo, come pezzi da esposizione. Così il sito non dà valore al prodotto.",
      "Prima di toccare il sito, ho studiato il brand: la sua storia, le sue latte, i suoi colori. E ho fatto un brand book: il verde Amarelli come colore firma, il nero liquirizia, e l'oro solo nei dettagli.",
      "Ho scelto i caratteri e i colori di ogni epoca, e ho riscritto la storia. Poi ho portato tutto nel sito.",
      "Ed ecco il sito, come si presenta adesso.",
      "Si apre il sipario: va in scena Arlecchino, apre la sua latta, e arrivano le dodici latte, negli stessi colori dei rombi del suo vestito. Ognuna, se ci passi sopra, si apre, e vedi la liquirizia che c'è dentro.",
      "E il museo non ti manda più su un altro sito: lo prenoti direttamente qui.",
      "E per far conoscere il prodotto, ho fatto anche uno spot.",
      "E ci ho messo tre giorni."]
def v5(j): a, b = VS5[j]; return V5[int(a * SR):int(b * SR)]
BV = V6[:int(1.0 * SR)]
V7, V8 = loadw(E + 'voice7.wav'), loadw(E + 'voice8.wav')       # storia + frasi del reel | «E voi, cosa ne pensate?…»
VS7 = [[0.05, 13.98], [14.4, 18.11], [18.46, 25.31], [25.67, 34.67], [35.04, 42.52], [42.88, 48.6]]
L7 = ["E la storia, che oggi sta in un solo paragrafo, qui diventa sei quadri, dal 1731 a oggi: ognuno con le sue immagini, il suo anno, e scritto con il carattere del suo tempo.",
      "Guarda cosa ho fatto per Amarelli, la liquirizia di Rossano.",
      "Prima: sul sito di oggi c'è una foto con una scritta, e le latte stanno in fondo, vicino al museo.",
      "Dopo: un teatro. Arlecchino apre il sipario, arrivano le dodici latte, e ognuna, se ci passi sopra, si apre.",
      "Ho fatto anche il brand book, e uno spot che si guarda dietro il sipario. Come li ho fatti, lo vedi nel video intero.",
      "Quali strumenti ho usato, e quanto ci ho messo? Te lo dico nel video intero, su YouTube."]
def v7(j): a, b = VS7[j]; return V7[int(a * SR):int(b * SR)]
VOI = V8[:int(8.75 * SR)]; LVOI = "E voi, cosa ne pensate? Vale la pena mostrarlo ad Amarelli? Lasciate un like se siete d'accordo, o scrivetemelo nei commenti."

VS2 = json.load(open(E + 'vseg2.json')); L2 = json.load(open(E + 'lines2.json'))
VS3 = [[0.0, 11.3445], [13.0337, 16.8926], [18.5192, 28.456], [30.1012, 35.5357], [37.1542, 45.4245], [47.0348, 51.2808],
       [52.9063, 57.4248], [59.0152, 62.4068], [64.0349, 69.9051], [71.5072, 83.75]]
L3 = ["Prima di toccare il sito, ho deciso chi è Amarelli. Ho fatto il brand book: il verde Amarelli come colore firma, il nero liquirizia, e l'oro solo nei dettagli.",
      "Poi ho disegnato le dodici latte, una per ogni gusto.",
      "E ho trovato il protagonista in una vecchia latta d'archivio: Arlecchino. Senza volto, solo la maschera, e un vestito a rombi come i rombetti di liquirizia.",
      "Prima dei video ho fatto come nei film: model sheet, prop sheet e storyboard.",
      "Nel nuovo si apre il sipario: Arlecchino presenta le dodici latte. E ognuna, se ci passi sopra, si apre.",
      "Ogni latta è un personaggio, con il suo colore e il suo carattere.",
      "Io l'ho divisa in sei quadri, dal 1731 a oggi.",
      "E ogni quadro è scritto con un carattere del suo tempo.",
      "Qui diventa una bottega: le dodici latte in vetrina, e la latta regalo che componi tu.",
      "Il sito l'ho fatto con Claude. Immagini e video con Higgsfield, Kling ed ElevenLabs, le voci con ElevenLabs, il 3D con Blender, il montaggio con Hyperframe."]
ORD = [('2', 0), ('2', 1), ('5', 0), ('2', 3), ('5', 1), ('2', 7), ('2', 10), ('2', 12),
       ('5', 2), ('3', 1), ('3', 2), ('3', 3), ('5', 3),
       ('5', 4), ('5', 5), ('3', 5), ('7', 0), ('3', 7), ('3', 8), ('5', 6),
       ('5', 7), ('3', 9), ('5', 8), ('8', 0)]
NL = len(ORD)
SKIP_L = {17}                                   # niente budget: tolte la promessa e la cifra
def seg(i):
    s, j = ORD[i]
    if i in SKIP_L: return np.zeros(0, np.float32), ''
    if i == 21:                                    # «come promesso» + gli strumenti, una frase sola
        a, t = seg_raw(21); z = lambda d: np.zeros(int(d * SR), np.float32)
        return np.concatenate([BV, z(0.35), v4(1), z(0.4), a]), 'Bello, vero? ' + L4[1] + ' ' + t
    return seg_raw(i)
def seg_raw(i):
    s, j = ORD[i]
    if s == '2': a, b = VS2[j]; return V2[int(a * SR):int(b * SR)], L2[j]
    if s == '5': return v5(j), L5[j]
    if s == '7': return v7(j), L7[j]
    if s == '8': return VOI, LVOI
    a, b = VS3[j]; return V3[int(a * SR):int(b * SR)], L3[j]
LEN = [len(seg(i)[0]) / SR for i in range(NL)]
LINES = [seg(i)[1] for i in range(NL)]
GAP = {0: 0.25, 1: 0.6, 2: 0.55, 3: 0.5, 4: 1.0, 5: 1.7, 6: 3.0, 7: 1.3, 8: 0.9, 9: 0.7, 10: 0.8, 11: 1.0, 12: 0.6,
       13: 0.25, 14: 2.0, 15: 0.8, 16: 0.9, 17: 0.0, 18: 2.6, 19: 0.9}
COLD = 8.0
SI = 20                                            # «E ho fatto anche lo spot.»

# ---------------- lo spot dentro il sito ----------------
TM = json.load(open(E + 'dopo3/teatro.json')); CLICK, NCAP = TM['click'], TM['n']
SPOT = '/home/claude/amarelli/v13/video/spot-amarelli.mp4'; SKIP = 12
SPOT_D = float(sp.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SPOT])) - SKIP / FPS
S_LINE = 0.5                                       # la frase parte mentre scorro al teatro
S_PLAY = (CLICK + 40) / FPS                        # il sipario è aperto: parte lo spot
S_DUR = S_PLAY + SPOT_D + 0.8

P0 = [0.0] * NL
P0[0] = COLD + 0.25
for i in range(SI - 1):
    P0[i + 1] = P0[i] + LEN[i] + GAP.get(i, 0.5)
F0 = P0[SI - 1] + LEN[SI - 1] + GAP[SI - 1]        # inizio del segmento teatro
P0[SI] = F0 + S_LINE
P0[SI + 1] = F0 + S_DUR + 0.5
for i in range(SI + 1, NL - 1):
    P0[i + 1] = P0[i] + LEN[i] + (0.35 if i == SI + 1 else 0.7)
TOTAL = P0[NL - 1] + LEN[NL - 1] + 4.4                # Calì salta sulla testa di Mel e fa le fusa
N = int(TOTAL * FPS)
END = lambda i: P0[i] + LEN[i]
L0 = lambda i: P0[i] - 0.15
JCUT = round(END(1) + 0.3, 3)

vtrack = np.zeros(int((TOTAL + 1) * SR), np.float32)
for i in range(NL):
    a = seg(i)[0]; o = int(P0[i] * SR); vtrack[o:o + len(a)] += a

hop = SR // FPS
rms = np.array([np.sqrt((vtrack[f * hop:(f + 1) * hop] ** 2).mean() + 1e-12) for f in range(N)])
db = 20 * np.log10(rms + 1e-9); db -= np.percentile(db[rms > 1e-4], 97)
VIZ = np.where(db > -9, 2, np.where(db > -18, 1, 0))
VIZ[(VIZ == 2) & (np.arange(N) % 5 == 0)] = 3
for f in range(1, N - 1):
    if VIZ[f - 1] == VIZ[f + 1] != VIZ[f]: VIZ[f] = VIZ[f - 1]

# ---------------- materiali ----------------
OLD = {k: cv2.imread(A + f'old/{k}_full.jpg') for k in ['home', 'storia', 'shop']}
def page(name, y, zoom=1.0, cx=720):
    im = OLD[name]; pw = 1440 / zoom; ph = pw * WH / WW
    x0 = np.clip(cx - pw / 2, 0, 1440 - pw); y0 = np.clip(y, 0, im.shape[0] - ph)
    M = np.float32([[WW / pw, 0, -x0 * WW / pw], [0, WH / ph, -y0 * WH / ph]])
    return cv2.warpAffine(im, M, (WW, WH), flags=cv2.INTER_AREA if zoom <= 1 else cv2.INTER_CUBIC)
def page_focus(name, fx, fy, zoom):
    pw = 1440 / zoom; ph = pw * WH / WW; return page(name, fy - ph / 2, zoom, fx)

D3 = E + 'dopo3/'
SEQ = {p: sorted(glob.glob(D3 + p + '_*.jpg')) for p in ['n_reveal', 'n_hover', 'n_comp', 'n_storia', 'n_bottega', 'n_regalo', 'n_congedo', 'n_teatro', 'bb_a', 'bb_b', 'bb_c', 'bb_d']}
_IC = {}
def im3(p):
    if p not in _IC:
        if len(_IC) > 400: _IC.clear()
        _IC[p] = cv2.resize(cv2.imread(p), (WW, WH), interpolation=cv2.INTER_CUBIC)
    return _IC[p]
def seq(names, k):
    fs = sum((SEQ[n] for n in names), []); return im3(fs[min(len(fs) - 1, int(cl(k) * (len(fs) - 1)))])
def seq_frac(name, a, b, k):
    fs = SEQ[name]; n = len(fs); return im3(fs[min(n - 1, int((a + (b - a) * cl(k)) * (n - 1)))])

# il film dello spettacolo (hero)
HERO = []
def hero_frames():
    if not HERO:
        p = sp.run(['ffmpeg', '-v', 'error', '-i', A + 'hero/hero.mp4', '-vf', f'scale={WW}:{WH}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        a = np.frombuffer(p, np.uint8).reshape(-1, WH, WW, 3); HERO.extend(a)
    return HERO
def hero(k): h = hero_frames(); return h[min(len(h) - 1, int(cl(k) * (len(h) - 1)))]

# etichette
LBC = {}
def label(kind, text, ok=False):
    key = (kind, text, ok)
    if key not in LBC:
        f1, f2 = P.ARCH(26), P.BODB(34)
        d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
        w1 = d.textlength(kind, font=f1) + 28; w2 = d.textlength(text, font=f2)
        w = int(w1 + w2 + 64); h = 66
        im = Image.new('RGBA', (w + 10, h + 10), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((6, 8, w + 6, h + 8), 14, fill=(0, 0, 0, 70))
        col = GREEN if ok else RED
        dd.rounded_rectangle((0, 0, w, h), 14, fill=CREAM + (255,), outline=col + (255,), width=4)
        dd.rounded_rectangle((10, 12, 10 + w1, h - 12), 10, fill=col + (255,))
        dd.text((24, 18), kind, font=f1, fill=CREAM + (255,))
        dd.text((w1 + 30, 12), text, font=f2, fill=INK + (255,))
        a = np.array(im); LBC[key] = np.dstack([a[..., [2, 1, 0]], a[..., 3]])
    return LBC[key]
def show_label(win, lab, x, y, age):
    if age < 0: return
    s = 1 + 0.18 * np.exp(-age * 9) * np.cos(age * 22) if age < 0.6 else 1.0
    l = cv2.resize(lab, None, fx=s, fy=s) if s != 1.0 else lab
    P.paste_rgba(win, l, int(x - (l.shape[1] - lab.shape[1]) / 2), int(y - (l.shape[0] - lab.shape[0]) / 2), cl(age / 0.12))

CUR = None
def cursor(win, x, y, press=0.0):
    global CUR
    if CUR is None:
        im = Image.new('RGBA', (40, 52), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        pts = [(4, 2), (4, 40), (14, 31), (21, 47), (28, 44), (21, 28), (34, 28)]
        d.polygon(pts, fill=(255, 255, 255, 255), outline=(20, 20, 20, 255)); d.line(pts + [pts[0]], fill=(20, 20, 20, 255), width=3)
        a = np.array(im); CUR = np.dstack([a[..., [2, 1, 0]], a[..., 3]])
    if press > 0:
        r = int(14 + 40 * press); ov = win.copy(); cv2.circle(ov, (int(x) + 4, int(y) + 2), r, (60, 60, 230), 4, cv2.LINE_AA)
        cv2.addWeighted(ov, 1 - press, win, press, 0, win)
    P.paste_rgba(win, CUR, int(x), int(y))

def split(old, new, p):
    x = int(WW * p); out = new.copy(); out[:, :x] = old[:, :x]
    cv2.line(out, (x, 0), (x, WH), (255, 255, 255), 6, cv2.LINE_AA)
    cv2.circle(out, (x, WH // 2), 26, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.putText(out, '<>', (x - 17, WH // 2 + 8), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (40, 40, 40), 2, cv2.LINE_AA)
    if x > 230: P.paste_rgba(out, TAG_OLD, 24, WH - 80)
    if x < WW - 230: P.paste_rgba(out, TAG_NEW, WW - TAG_NEW.shape[1] - 24, WH - 80)
    return out
TAG_OLD = P.pill('OGGI', INK, CREAM, P.ARCH(26)); TAG_NEW = P.pill('NUOVO', RED, CREAM, P.ARCH(26))

def blocks(old, new, p, nx=8, ny=5):
    out = np.full_like(old, CREAM[::-1]); tw, th = WW // nx, WH // ny
    for j in range(ny):
        for i in range(nx):
            d = (i + j) / (nx + ny - 2) * 0.55; q = cl((p - d) / 0.45)
            src = old if q < 0.5 else new; s = abs(np.cos(np.pi * q))
            w = max(1, int(tw * s)); x0, y0 = i * tw, j * th
            tile = cv2.resize(src[y0:y0 + th, x0:x0 + tw], (w, th)); xo = x0 + (tw - w) // 2
            out[y0:y0 + th, xo:xo + w] = tile
            cv2.rectangle(out, (x0, y0), (x0 + tw - 1, y0 + th - 1), CREAM[::-1], 3)
    return out

def voi_card(tt):
    out = np.full((WH, WW, 3), LIQ[::-1], np.uint8)
    for i, (txt, fnt, col, y) in enumerate([('E voi cosa ne pensate?', P.BOD(86), CREAM, 220), ('Vale la pena farlo vedere ad Amarelli?', P.BODI(50), VERDE, 330),
                                            ('lasciate un like  ·  scrivetelo nei commenti', P.ARCH(40), CREAM, 470)]):
        a = ease(cl((tt - 0.25 * i) * 3)); t_ = P.text_rgba([(txt, fnt, col, WW // 2, y, 'mm')], WW, WH); P.paste_rgba(out, t_, 0, int(20 * (1 - a)), a)
    a = ease(cl((tt - 0.5) * 3))
    if a > 0:                                                                    # cuore e fumetto disegnati, niente emoji
        from PIL import ImageDraw, Image as _I
        tw = ImageDraw.Draw(_I.new('RGB', (1, 1))).textlength('lasciate un like  ·  scrivetelo nei commenti', font=P.ARCH(40))
        cx, cy = int(WW // 2 - tw / 2 - 42), 472
        cv2.circle(out, (cx - 9, cy - 6), 11, (60, 60, 200), -1, cv2.LINE_AA); cv2.circle(out, (cx + 9, cy - 6), 11, (60, 60, 200), -1, cv2.LINE_AA)
        cv2.fillPoly(out, [np.int32([[cx - 20, cy - 2], [cx + 20, cy - 2], [cx, cy + 20]])], (60, 60, 200), cv2.LINE_AA)
        bx = int(WW // 2 + tw / 2 + 44); cv2.ellipse(out, (bx, cy - 2), (24, 17), 0, 0, 360, CREAM[::-1], 3, cv2.LINE_AA)
        cv2.fillPoly(out, [np.int32([[bx - 14, cy + 10], [bx - 22, cy + 24], [bx - 4, cy + 14]])], CREAM[::-1], cv2.LINE_AA)
    return out
def card(t1, t2, bg, fg, k):
    out = np.full((WH, WW, 3), bg[::-1], np.uint8); a = ease(cl(k * 4))
    t = P.text_rgba([(t1, P.BOD(120), fg, WW // 2, WH // 2 - 40, 'mm'), (t2, P.BODI(48), fg, WW // 2, WH // 2 + 70, 'mm')], WW, WH)
    P.paste_rgba(out, t, 0, int(-24 * (1 - a)), a); return out

# ---------------- budget ----------------
TOOLS = [('Claude', 'sito, brand book, montaggio', ''), ('Higgsfield', 'immagini e video', ''), ('Kling AI', 'video', ''),
         ('ElevenLabs', 'voci, latte, Arlecchino, video', ''), ('Blender', '3D', ''), ('Hyperframe', 'montaggio spot', '')]
def budget(k1, k2):
    out = np.full((WH, WW, 3), LIQ[::-1], np.uint8)
    t = P.text_rgba([('Gli strumenti', P.BOD(64), CREAM, 70, 52)], WW, WH); P.paste_rgba(out, t, 0, 0)
    for r, (n, what, cost) in enumerate(TOOLS):
        a = cl((k1 * len(TOOLS) * 1.15) - r)
        if a <= 0: continue
        y = 190 + r * 78
        row = P.text_rgba([(n, P.ARCH(38), CREAM, 70, y), (what, P.BODI(34), (180, 214, 205), 470, y + 3), (cost, P.ARCH(38), (201, 165, 90), WW - 70, y, 'ra')], WW, WH)
        P.paste_rgba(out, row, int(-40 * (1 - ease(a))), 0, a)
        cv2.line(out, (70, y + 56), (WW - 70, y + 56), (90, 165, 201), 1)
    if k2 > 0:
        a = ease(cl(k2 * 4)); b = ease(cl((k2 - 0.05) * 4))
        if b > 0:
            big = P.text_rgba([('3 giorni', P.BOD(96), VERDE, WW - 70, 40, 'ra')], WW, WH)
            P.paste_rgba(out, big, 0, int(30 * (1 - b)), b)
    return out
def teaser(k):
    out = np.full((WH, WW, 3), LIQ[::-1], np.uint8)
    t = P.text_rgba([('strumenti? tempo?', P.BOD(100), CREAM, WW // 2, 300, 'mm'), ('guarda fino in fondo', P.BODI(56), VERDE, WW // 2, 430, 'mm')], WW, WH)
    P.paste_rgba(out, t, 0, int(-24 * (1 - ease(cl(k * 4)))), ease(cl(k * 4))); return out

def museo_exit(k):
    base = page('home', 0, 1.0); fx, fy = 748 * WW / 1440, 131 * WW / 1440
    if k < 0.55:
        q = ease(cl(k / 0.42)); x = lerp(WW * 0.45, fx, q); y = lerp(WH * 0.62, fy + 4, q)
        cursor(base, x, y, press=cl((k - 0.44) / 0.1) if k > 0.44 else 0); return base
    q = ease(cl((k - 0.55) / 0.2))
    other = np.full((WH, WW, 3), (60, 58, 56), np.uint8)
    t = P.text_rgba([('museodellaliquirizia.it  ↗', P.BOD(70), CREAM, WW // 2, WH // 2 - 30, 'mm'), ('un altro sito', P.BODI(44), (190, 190, 190), WW // 2, WH // 2 + 50, 'mm')], WW, WH)
    P.paste_rgba(other, t, 0, 0); xo = int(WW * q); out = other.copy(); out[:, :WW - xo] = base[:, xo:]; return out
def scopri_montage(k):
    pts = [(360, 1240), (1080, 1765)]; i = min(1, int(k * 2)); fx, fy = pts[i]; return page_focus('home', fx, fy, 2.0)


# ---------------- quadri del processo, composti (niente pagine a metà) ----------------
BB = A + 'bb/'
KEYS = [('spezzatina','Spezzatina'),('blacklabel','Black Label'),('pura','Garantita Pura'),('confettini','Confettini'),('senatori','Senatori'),('sassolini','Sassolini'),
        ('rombetti','Rombetti'),('favette','Favette'),('purissima','Purissima'),('bianconeri','Bianconeri'),('spezzata_oro','Spezzata'),('menta','Menta')]
_TIN = {}
def tin_rgba(k, op, w):
    key = (k, op, w)
    if key not in _TIN:
        im = cv2.imread(BB + ('img/aperte/' if op else 'img/latte/') + k + '.webp', cv2.IMREAD_UNCHANGED)
        h = int(im.shape[0] * w / im.shape[1]); _TIN[key] = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    return _TIN[key]
def gold_frame(out):
    cv2.rectangle(out, (14, 14), (WW - 15, WH - 15), (90, 165, 201), 1, cv2.LINE_AA); cv2.rectangle(out, (21, 21), (WW - 22, WH - 22), (90, 165, 201), 1, cv2.LINE_AA)
_LB = {}
def latte_grid(k):
    out = np.full((WH, WW, 3), LIQ[::-1], np.uint8); gold_frame(out)
    if 'title' not in _LB:
        _LB['title'] = P.text_rgba([('Dodici latte,', P.BOD(64), CREAM, WW // 2, 92, 'mm'), ('dodici caratteri.', P.BODI(54), (90, 165, 201)[::-1], WW // 2, 158, 'mm')], WW, 220)
        for kk, nm in KEYS: _LB[kk] = P.text_rgba([(nm, P.BODB(26), CREAM, 105, 14, 'mm')], 210, 32)
    P.paste_rgba(out, _LB['title'], 0, 0)
    cw, ch = 210, 250; x0 = (WW - 6 * cw) // 2; y0 = 225
    for i, (kk, nm) in enumerate(KEYS):
        a = cl((k - 0.03 - i * 0.04) / 0.08)
        if a <= 0: continue
        op = k > 0.52 + i * 0.033
        tw = 186; t_ = tin_rgba(kk, op, tw)
        s = 1 + 0.25 * np.exp(-a * 6) * np.cos(a * 14) if a < 1 else 1.0
        if op:
            q = cl((k - (0.52 + i * 0.033)) / 0.05); s *= 1 + 0.12 * np.sin(q * np.pi)
        t2 = cv2.resize(t_, None, fx=s * (0.6 + 0.4 * ease(a)), fy=s * (0.6 + 0.4 * ease(a)))
        cx = x0 + (i % 6) * cw + cw // 2; cy = y0 + (i // 6) * ch + 100
        P.paste_rgba(out, t2, int(cx - t2.shape[1] / 2), int(cy - t2.shape[0] / 2), ease(a))
        P.paste_rgba(out, _LB[kk], cx - 105, y0 + (i // 6) * ch + 196, ease(a))
    return out
MOON = None
def arlecchino(k):
    if k < 0.32:
        out = np.zeros((WH, WW, 3), np.uint8); g = np.linspace(0, 1, WH)[:, None]
        out[:] = (np.array([161, 71, 13]) * (1 - 0.35 * g))[:, None, :].astype(np.uint8)
        cv2.circle(out, (WW - 260, 190), 120, (66, 197, 242), -1, cv2.LINE_AA)
        if 'arle' not in _LB:
            im = cv2.imread(BB + 'img/arlecchino.webp', cv2.IMREAD_UNCHANGED); h = 700; _LB['arle'] = cv2.resize(im, (int(im.shape[1] * h / im.shape[0]), h), interpolation=cv2.INTER_CUBIC)
            _LB['at'] = P.text_rgba([('Arlecchino,', P.BOD(92), CREAM, 660, 300), ('senza volto.', P.BODI(76), (66, 197, 242)[::-1], 660, 400)], WW, WH)
        a = ease(cl(k / 0.12)); ar = _LB['arle']
        P.paste_rgba(out, ar, 160, WH - ar.shape[0] + int(40 * (1 - a)), a); P.paste_rgba(out, _LB['at'], int(30 * (1 - a)), 0, a)
        return out
    if k < 0.6:
        if 'ms' not in _LB: _LB['ms'] = cv2.imread(BB + 'img/proc/modelsheet.jpg')
        q = (k - 0.32) / 0.28; z = 1 + 0.07 * q; im = _LB['ms']; h, w = im.shape[:2]
        pw, ph = w / z, h / z; x0, y0 = (w - pw) * 0.5, (h - ph) * 0.4
        M = np.float32([[WW / pw, 0, -x0 * WW / pw], [0, WH / ph, -y0 * WH / ph]]); return cv2.warpAffine(im, M, (WW, WH), flags=cv2.INTER_CUBIC)
    if 'giro' not in _LB:
        p = sp.run(['ffmpeg', '-v', 'error', '-i', BB + 'video/giro.mp4', '-vf', f'scale={WW}:{WH}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        _LB['giro'] = np.frombuffer(p, np.uint8).reshape(-1, WH, WW, 3)
    g = _LB['giro']; return g[min(len(g) - 1, int((k - 0.6) / 0.4 * (len(g) - 1)))]
def preprod(k):
    if k < 0.46:
        out = np.full((WH, WW, 3), LIQ[::-1], np.uint8); gold_frame(out)
        if 'sheets' not in _LB:
            _LB['sheets'] = [cv2.resize(cv2.imread(BB + f'img/proc/{n}.jpg'), (420, 236), interpolation=cv2.INTER_AREA) for n in ('palco', 'prop', 'fx')]
            _LB['shc'] = [P.text_rgba([(t, P.MONO(18), (90, 165, 201)[::-1], 210, 10, 'mm')], 420, 24) for t in ('BACKGROUND SHEET', 'PROP SHEET', 'FX SHEET')]
            _LB['sht'] = P.text_rgba([('Prima dei video,', P.BOD(64), CREAM, WW // 2, 150, 'mm'), ('come nei film.', P.BODI(54), (90, 165, 201)[::-1], WW // 2, 216, 'mm')], WW, 260)
        P.paste_rgba(out, _LB['sht'], 0, 0)
        for i in range(3):
            a = ease(cl((k - 0.03 - i * 0.09) / 0.1))
            if a <= 0: continue
            x = 46 + i * 436; y = 330 + int(30 * (1 - a)); sh = _LB['sheets'][i]
            cv2.rectangle(out, (x - 5, y - 5), (x + 424, y + 240), (90, 165, 201), 1, cv2.LINE_AA)
            roi = out[y:y + 236, x:x + 420]; cv2.addWeighted(sh, a, roi, 1 - a, 0, roi)
            P.paste_rgba(out, _LB['shc'][i], x, y + 256, a)
        return out
    q = (k - 0.46) / 0.54; i = min(2, int(q * 3)); f = q * 3 - i
    if 'kf' not in _LB: _LB['kf'] = [cv2.resize(cv2.imread(BB + f'img/proc/kf{j}.jpg'), (WW, WH), interpolation=cv2.INTER_AREA) for j in (1, 2, 3)]
    im = _LB['kf'][i]
    if f < 0.15 and i > 0: im = cv2.addWeighted(_LB['kf'][i - 1], 1 - f / 0.15, im, f / 0.15, 0)
    return im

# ---------------- regia ----------------
S = []
def scene(t0, t1, fn, pill=None, labels=()): S.append((t0, t1, fn, pill, labels))

# INTRO
scene(L0(0), L0(1), lambda k, t: P.title_card(k))
scene(L0(1), L0(2), lambda k, t: P.push(page('home', 0, 1.0), k), 'OGGI')
scene(L0(2), L0(3), lambda k, t: teaser(k))
# IL SITO DI OGGI
scene(L0(3), L0(4), lambda k, t: page('home', lerp(0, 70, ease(k)), lerp(1.0, 1.1, ease(k)), 700), 'OGGI',
      [(0.35 * LEN[3], 'TESORO', 'le latte di Amarelli', True, 40, 40)])
def s4(k, t):                                       # la foto con la scritta -> giù fino al museo e alle latte
    tt = t - P0[4]
    if tt < 5.2: q = ease(cl(tt / 5.0)); return page_focus('home', 720, lerp(330, 380, q), lerp(1.0, 1.25, q))
    if tt < 8.4: q = ease(cl((tt - 5.2) / 3.0)); return page('home', lerp(80, 2960, q), 1.0)
    q = ease(cl((tt - 8.4) / 4.0)); return page_focus('home', lerp(720, 1000, q), lerp(3320, 3300, q), lerp(1.0, 1.5, q))
scene(L0(4), L0(5), s4, 'OGGI', [(1.6, 'UI', 'una foto con una scritta sopra', False, 40, 40),
                                (6.4, 'UX', 'le latte: in fondo, vicino al museo', False, 40, 40),
                                (10.6, 'UX', 'il prodotto non è valorizzato', False, 40, 40)])
scene(L0(5), L0(6), lambda k, t: page('storia', lerp(0, 470, ease(cl(k / 0.6))), lerp(1.0, 1.12, ease(k)), 760), 'OGGI',
      [(0.5 * LEN[5], 'UX', '300 anni in 1 paragrafo', False, 40, 40)])
def s6(k, t):
    tt = k * (L0(7) - L0(6))
    if tt < LEN[6] + 0.3: return page_focus('home', 1080, 2240, lerp(1.0, 1.25, ease(cl(tt / LEN[6]))))
    if tt < LEN[6] + 1.6: return page_focus('shop', 900, 180, 1.7)
    return page_focus('home', 330, 3250, 1.5)
scene(L0(6), L0(7), s6, 'OGGI', [(0.55 * LEN[6], 'UX', 'bottiglie, non latte', False, 40, 40),
                                (LEN[6] + 0.45, 'FEATURE', 'spedizione gratis: 29 € qui, 49 € più sotto', False, 40, 40),
                                (LEN[6] + 1.75, 'FEATURE', 'regalo personalizzato solo via email', False, 40, 40)])
scene(L0(7), END(7) + 0.25, lambda k, t: museo_exit(k), 'OGGI', [(0.78 * LEN[7], 'FEATURE', 'il museo è su un altro sito', False, 40, 40)])
# IL PROCESSO
STILL = {}
def still(name, cx=640, cy=360, z=1.0):
    if name not in STILL: STILL[name] = cv2.imread(D3 + 'still_' + name + '.jpg')
    im = STILL[name]; s = im.shape[1] / 1280
    w, h = 1280 / z, 720 / z; x0 = min(max(0, cx - w / 2), 1280 - w); y0 = min(max(0, cy - h / 2), 720 - h)
    M = np.float32([[WW / (w * s), 0, -x0 * WW / w], [0, WH / (h * s), -y0 * WH / h]])
    return cv2.warpAffine(im, M, (WW, WH), flags=cv2.INTER_AREA)
# frase 9, a tempi di voce: idea -> copertina -> colore firma -> liquirizia -> oro
BBS = [(0.0, 'p2', (640, 300, 1.0), (640, 300, 1.1)), (7.9, 'p0', (640, 360, 1.0), (580, 340, 1.06)),
      (9.25, 'p3', (420, 560, 1.15), (420, 560, 1.28)), (10.7, 'p3b', (640, 365, 1.9), (640, 365, 2.0)), (12.2, 'p3b', (1060, 365, 1.9), (1060, 365, 2.05))]
LB9 = 8
def brandbook(tt):
    j = max(i for i, b in enumerate(BBS) if tt >= b[0] - 0.0001) if tt >= 0 else 0
    t0 = BBS[j][0]; t1 = BBS[j + 1][0] if j + 1 < len(BBS) else LEN[LB9] + 1.0
    q = ease(cl((tt - t0) / (t1 - t0))); a0, a1 = BBS[j][2], BBS[j][3]
    im = still(BBS[j][1], lerp(a0[0], a1[0], q), lerp(a0[1], a1[1], q), lerp(a0[2], a1[2], q))
    if j > 0 and tt - t0 < 0.25 and BBS[j][1] != BBS[j - 1][1]:
        b = BBS[j - 1]; prev = still(b[1], *b[3]); a = ease(cl((tt - t0) / 0.25)); im = cv2.addWeighted(prev, 1 - a, im, a, 0)
    elif j > 0 and tt - t0 < 0.45 and BBS[j][1] == BBS[j - 1][1]:          # stessa pagina: pan morbido dalla liquirizia all'oro
        b = BBS[j - 1]; a = ease(cl((tt - t0) / 0.45)); im = still(b[1], lerp(b[3][0], a0[0], a), lerp(b[3][1], a0[1], a), lerp(b[3][2], a0[2], a))
    return im
scene(END(7) + 0.25, L0(8), lambda k, t: blocks(museo_exit(1.0), brandbook(0), ease(k)))
scene(L0(8), L0(9), lambda k, t: brandbook(t - P0[8]), 'BRAND', [(0.6, 'IDEA', 'prima si studia il brand', True, 40, 40),
                                                         (8.2, 'UI', 'il brand book', True, 40, 40), (9.5, 'UI', 'il verde Amarelli come firma', True, 40, 40)])
scene(L0(9), L0(10), lambda k, t: latte_grid(k), 'BRAND', [(0.3 * LEN[9], 'UI', 'dodici latte, dodici colori', True, 40, 40)])
scene(L0(10), L0(11), lambda k, t: arlecchino(k), 'BRAND', [(0.32 * LEN[10], 'IDEA', 'da una latta d\'archivio', True, 40, 40),
                                                          (0.62 * LEN[10], 'UI', 'senza volto, vestito a rombi', True, 40, 40)])
scene(L0(11), L0(12), lambda k, t: preprod(k), 'BRAND', [(0.35 * LEN[11], 'PRE-PRODUZIONE', 'fogli e storyboard', True, 40, 40)])
M12 = P0[12] + 4.75                                  # «Poi ho portato tutto nel sito.»
scene(L0(12), M12, lambda k, t: still('p8', lerp(560, 640, ease(k)), lerp(300, 420, ease(k)), lerp(1.05, 1.3, ease(k))), 'BRAND',
      [(0.4, 'UI', 'un carattere per ogni epoca', True, 40, 40)])
scene(M12, L0(13), lambda k, t: blocks(still('p8', 640, 420, 1.3), hero(0), ease(k)), 'BRAND')
# IL SITO NUOVO: il film dell'hero a velocità vera, poi le latte arrivano, i rombi, il cursore che le apre
H14 = P0[14] + 4.75; R14 = P0[14] + 6.85; O14 = P0[14] + 9.85
A14 = P0[14] + 1.4                                    # «va in scena Arlecchino»: parte il film, il coperchio su «apre la sua latta»
hero_t = lambda t: hero(max(0.0, t - A14) * FPS / (len(hero_frames()) - 1))
def hero_wait(k):
    h = hero(0); z = lerp(1.0, 1.06, ease(k)); w, hh = int(WW / z), int(WH / z); x0, y0 = (WW - w) // 2, (WH - hh) // 2
    return cv2.resize(h[y0:y0 + hh, x0:x0 + w], (WW, WH), interpolation=cv2.INTER_CUBIC)
scene(L0(13), A14, lambda k, t: hero_wait(k), 'NUOVO', [(0.3, 'UI', 'l\'apertura del sito', True, 40, 40), (P0[14] - L0(13), 'NUOVO', 'si apre il sipario', True, 40, 40)])
scene(A14, H14, lambda k, t: hero_t(t), 'NUOVO')
scene(H14, R14, lambda k, t: seq_frac('n_reveal', 0, 0.45, k), 'NUOVO', [(0.15, 'UI', 'arrivano le dodici latte', True, 40, 40)])
scene(R14, O14, lambda k, t: still('p9', 420, 470, lerp(1.55, 1.75, ease(k))), 'BRAND',
      [(0.2, 'UI', 'i colori dei rombi di Arlecchino', True, 40, 40)])
scene(O14, L0(15), lambda k, t: seq_frac('n_hover', 0, 1, k), 'NUOVO', [(0.3, 'UX', 'passi sopra: la latta si apre', True, 40, 40)])
scene(L0(15), L0(16), lambda k, t: seq(['n_comp'], k), 'NUOVO', [(0.35 * LEN[15], 'UX', 'una latta per schermata', True, 40, 40)])
def s16(k, t):
    tt = t - P0[16]
    if tt < 3.0: return page('storia', 470, 1.12, 760)                       # «che oggi sta in un solo paragrafo»
    return seq_frac('n_storia', 0, 1, (t - P0[16] - 3.0) / (L0(18) - P0[16] - 3.0))
scene(L0(16), L0(18), s16, 'NUOVO', [(0.9, 'UX', 'oggi: un solo paragrafo', False, 40, 40), (3.2, 'UX', 'qui: sei quadri, dal 1731 a oggi', True, 40, 40),
                                    (8.1, 'UI', 'un anno e le immagini per ogni quadro', True, 40, 40), (11.3, 'UI', 'il carattere del suo tempo', True, 40, 40)])
scene(L0(18), L0(19), lambda k, t: seq(['n_bottega', 'n_regalo'], k), 'NUOVO',
      [(0.3 * LEN[18], 'UX', 'le dodici in vetrina', True, 40, 40), (0.75 * LEN[18] + 0.4, 'FEATURE', 'la latta regalo la componi tu', True, 40, 120)])
scene(L0(19), F0, lambda k, t: seq(['n_congedo'], k), 'NUOVO', [(0.45 * LEN[19], 'FEATURE', 'il museo si prenota qui', True, 40, 40)])
# F0 .. F0+S_DUR: il teatro (disegnato a parte)
LB = (len(BV) + len(v4(1))) / SR + 0.75                 # «Bello, vero? E adesso, come promesso…» poi la lista
BVE = P0[SI + 1] + len(BV) / SR + 0.25
SPOT_LAST = None
def spot_end(k, t):                                     # «Bello, vero?» sull'ultimo fotogramma dello spot, nel sito
    global SPOT_LAST
    if SPOT_LAST is None:
        fr = sp.run(['ffmpeg', '-v', 'error', '-sseof', '-0.5', '-i', SPOT, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-'], capture_output=True).stdout
        SPOT_LAST = paste_in(im3(SEQ['n_teatro'][NCAP - 1]).copy(), np.frombuffer(fr, np.uint8).reshape(1080, 1920, 3))
    return SPOT_LAST
scene(P0[SI + 1] - 0.15, BVE, spot_end, 'NUOVO')
scene(BVE, P0[SI + 2] - 0.15, lambda k, t: budget(cl((t - P0[SI + 1] - LB + 0.3) / (LEN[SI + 1] - LB)), 0))
scene(P0[SI + 2] - 0.15, P0[SI + 3] - 0.15, lambda k, t: budget(1, k))
scene(P0[SI + 3] - 0.15, TOTAL, lambda k, t: voi_card(t - P0[SI + 3] + 0.15))

CH = [('INTRO', 0, L0(3)), ('OGGI', L0(3), END(7) + 0.25), ('BRAND BOOK', END(7) + 0.25, L0(13)), ('NUOVO', L0(13), F0),
      ('SPOT', F0, P0[SI + 1] - 0.15), ('STRUMENTI', P0[SI + 1] - 0.15, TOTAL)]
LBLS = {n: P.text_rgba([(n, P.MONO(14), INK, 0, 0)], 120, 22) for n, _, _ in CH}
def chapters(fr, t):
    x = 1020
    for n, a, b in CH:
        k = cl((t - a) / (b - a)); cv2.rectangle(fr, (x, 50), (x + 112, 62), (200, 190, 175), -1)
        if k > 0: cv2.rectangle(fr, (x, 50), (x + int(112 * k), 62), RED[::-1] if k < 1 else INK[::-1], -1)
        P.paste_rgba(fr, LBLS[n], x, 22); x += 124

SUBS = []
for i in range(NL):
    if not LINES[i]: continue
    rows = P.wrap(LINES[i], P.SUBF, 1180); ch = [rows[j:j + 2] for j in range(0, len(rows), 2)]
    t0 = P0[i]; Lc = sum(len(' '.join(c)) for c in ch); tt = t0
    for c in ch:
        dt = LEN[i] * len(' '.join(c)) / max(1, Lc); SUBS.append((tt, tt + dt + 0.15, c)); tt += dt

PILLS = {'OGGI': P.pill('OGGI · amarelli.it', INK, CREAM, P.ARCH(24)), 'NUOVO': P.pill('NUOVO · concept', RED, CREAM, P.ARCH(24)),
         'BRAND': P.pill('BRAND BOOK · concept', (37, 107, 94), CREAM, P.ARCH(24))}

_RIG = {}
def _rig_init():
    import sys as _s; _s.path.insert(0, '/home/claude/amarelli/mel'); import rig
    env = np.clip((db + 42 - 0) / 30, 0, 1) if False else np.clip((20 * np.log10(rms + 1e-9) - np.percentile(20 * np.log10(rms[rms > 1e-4] + 1e-9), 97) + 30) / 30, 0, 1)
    pt = [sc[0] + l[0] for sc in S for l in sc[4] if not l[3]]
    perp = rig.perp_env(pt, N)
    _RIG.update(rig=rig, perp=perp, pose=rig.pose_track(rig.lipsync(vtrack[:int(TOTAL * SR)], SR, N, tag='yt'), env, perp))
    from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
    q = _I.new('RGBA', (220, 240), (0, 0, 0, 0)); d = _D.Draw(q)
    d.text((40, 10), '?', font=_F.truetype('/mnt/skills/examples/canvas-design/canvas-fonts/Outfit-Bold.ttf', 190), fill=(224, 48, 30, 255), stroke_width=7, stroke_fill=(22, 19, 15, 255))
    _RIG['q'] = cv2.cvtColor(np.array(q.rotate(-14, resample=_I.BICUBIC)), cv2.COLOR_RGBA2BGRA)
def mel(fr, f):
    if not _RIG: _rig_init()
    rig = _RIG['rig']; m, hd, br, sw, nd = _RIG['pose'][min(f, N - 1)]
    h = int(P.MH * (rig.FH + rig.PADT) / rig.FH); k = h / (rig.FH + rig.PADT)
    w = rig.mel_frame(m, hd, br, sw, nd, h=h)
    P.paste_rgba(fr, P.SH, P.MX - 30, P.FEET - 14); P.paste_rgba(fr, w, int(P.MX - rig.PADX * k), P.FEET - h)
    p = _RIG['perp'][min(f, N - 1)]
    if p > 0.02:
        q = _RIG['q']; s_ = 0.45 * (0.6 + 0.4 * p); q = cv2.resize(q, (int(q.shape[1] * s_), int(q.shape[0] * s_)), interpolation=cv2.INTER_AREA)
        q = q.copy(); q[..., 3] = (q[..., 3] * min(1, p * 2)).astype(np.uint8)
        P.paste_rgba(fr, q, int(P.MX + P.MW * 0.7), P.FEET - P.MH - 70)

CALI_IM = None
CALI_T0 = END(NL - 1) + 0.35; CALI_JUMP = 0.5
def cali_on(fr, t, t0, hx, hy, size, fx):
    """Calì entra da destra, salta e si accoccola sulla testa (hx, hy = centro della cima della testa)"""
    global CALI_IM
    if t < t0: return
    if CALI_IM is None:
        c = cv2.imread('/home/claude/repos/c.labstudio/social/cali-e-mel/speciale-natale-il-biglietto/assets/cali-fusa.png', cv2.IMREAD_UNCHANGED)
        ys, xs = np.nonzero(c[..., 3] > 40); CALI_IM = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = (t - t0) / CALI_JUMP
    w = size; h = int(CALI_IM.shape[0] * w / CALI_IM.shape[1]); sx, sy = 1.0, 1.0
    if k < 1:
        q = ease(k); x = lerp(fx, hx, q); y = lerp(hy - 80, hy, q) - 260 * 4 * q * (1 - q)
    else:
        x, y = hx, hy; e = t - t0 - CALI_JUMP
        if e < 0.22: d = np.sin(e / 0.22 * np.pi); sx, sy = 1 + 0.12 * d, 1 - 0.14 * d        # atterra: si schiaccia un po'
        else: sy = 1 + 0.012 * np.sin((e - 0.22) * 5.0)                                    # respira, fa le fusa
    ww, hh = max(2, int(w * sx)), max(2, int(h * sy))
    im = cv2.resize(CALI_IM, (ww, hh), interpolation=cv2.INTER_AREA)
    P.paste_rgba(fr, im, int(x - ww / 2), int(y - hh))
HUG_IM = None; STAMP_IM = None
def _stamp():
    """timbro «APPROVED by Calì» con la zampetta (l'identità c.lab)"""
    from PIL import Image, ImageDraw, ImageFont
    col = (30, 150, 80, 255); w, h = 640, 260
    im = Image.new('RGBA', (w + 80, h + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, 40 + w, 40 + h), 28, fill=(255, 248, 234, 235), outline=col, width=12)
    fb = ImageFont.truetype('/mnt/skills/examples/canvas-design/canvas-fonts/Outfit-Bold.ttf', 100)
    fr_ = ImageFont.truetype('/mnt/skills/examples/canvas-design/canvas-fonts/Outfit-Bold.ttf', 50)
    d.text((40 + w // 2, 40 + 92), 'APPROVED', font=fb, fill=col, anchor='mm')
    d.text((40 + w // 2 - 40, 40 + 190), 'by Calì', font=fr_, fill=col, anchor='mm')
    px, py = 40 + w // 2 + 120, 40 + 186                                       # la zampetta
    d.ellipse((px - 22, py - 10, px + 22, py + 26), fill=col)
    for dx, dy in ((-26, -22), (-9, -36), (9, -36), (26, -22)): d.ellipse((px + dx - 9, py + dy - 11, px + dx + 9, py + dy + 11), fill=col)
    im = im.rotate(10, resample=Image.BICUBIC, expand=True)
    a = np.array(im); return np.dstack([a[..., [2, 1, 0]], a[..., 3]])
def hug_end(fr, t, t0, cx, feet, width, stamp_xy, stamp_w):
    """finale c.lab: Mel abbraccia Calì con i cuoricini, poi il timbro «APPROVED by Calì» e le fusa"""
    global HUG_IM, STAMP_IM
    if t < t0: return
    if HUG_IM is None:
        c = cv2.imread('/home/claude/repos/c.labstudio/social/cali-e-mel/ep02-la-priorita/assets/abbraccio.png', cv2.IMREAD_UNCHANGED)
        ys, xs = np.nonzero(c[..., 3] > 40); HUG_IM = c[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; STAMP_IM = _stamp()
    k = t - t0; sc = 0.86 + 0.14 * ease(cl(k / 0.3)) + 0.012 * np.sin(k * 3.0)
    w = int(width * sc); h = int(HUG_IM.shape[0] * w / HUG_IM.shape[1])
    P.paste_rgba(fr, cv2.resize(HUG_IM, (w, h), interpolation=cv2.INTER_AREA), int(cx - w / 2), int(feet - h), ease(cl(k / 0.2)))
    ks = k - 0.7
    if ks > 0:
        z = 1 + 0.5 * (1 - ease(cl(ks / 0.18))); sw = int(stamp_w * z); sh = int(STAMP_IM.shape[0] * sw / STAMP_IM.shape[1])
        P.paste_rgba(fr, cv2.resize(STAMP_IM, (sw, sh), interpolation=cv2.INTER_AREA), int(stamp_xy[0] - sw / 2), int(stamp_xy[1] - sh / 2), cl(ks / 0.08))
def cali(fr, t):
    cx = (WX + WW + W) / 2; hw = int(min(P.MW * 1.25, 2 * (W - cx) - 30))
    hug_end(fr, t, CALI_T0, cx, P.FEET, hw, (cx - hw * 0.28, P.FEET - 110), 340)
def _cali_vecchio(fr, t):
    cali_on(fr, t, CALI_T0, P.MX + P.MW / 2 + 6, P.FEET - P.MH + 120, int(P.MW * 0.56), W + 200)
def frame_ep(t, f, win, pill=None, subs=True):
    fr = P.frame_base.copy(); fr[WY:WY + WH, WX:WX + WW] = win
    if pill: P.paste_rgba(fr, PILLS[pill], WX + 24, WY + WH - 64)
    P.paste_rgba(fr, P.CONC, WX + WW - P.CONC.shape[1] - 20, WY + 22)
    chapters(fr, t)
    if t < CALI_T0: mel(fr, f)
    cali(fr, t)
    if subs:
        for a, b, rows in SUBS:
            if a <= t < b: P.paste_rgba(fr, P.sub_img(rows), 0, WY + WH + 14); break
    return fr

def spot_frames():
    p = sp.Popen(['ffmpeg', '-v', 'error', '-i', SPOT, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-'], stdout=sp.PIPE)
    for _ in range(SKIP): p.stdout.read(W * H * 3)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
sx = WW / 1280
VR = [TM['video'][0] * sx, TM['video'][1] * sx, TM['video'][2] * sx, TM['video'][3] * sx]
def paste_in(win, fr):
    x, y, w, h = [int(round(v)) for v in VR]; out = win.copy()
    y0, y1 = max(y, 0), min(y + h, WH)
    sm = cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA); out[y0:y1, x:x + w] = sm[y0 - y:y1 - y]; return out
PLAYXY = (VR[0] + VR[2] / 2, VR[1] + VR[3] / 2)

def paste_rect(bg, fr, rect):
    x, y, w, h = [int(round(v)) for v in rect]; out = bg.copy()
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    sm = cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA); out[y0:y1, x0:x1] = sm[y0 - y:y1 - y, x0 - x:x1 - x]; return out
def lerp4(a, b, t): return [a[i] + (b[i] - a[i]) * t for i in range(4)]

def scene_at(t):
    for s in S:
        if s[0] <= t < s[1]: return s
    return None
WIN_RECT = [WX, WY, WW, WH]
def render(out, a=0, b=None):
    b = b or N
    enc = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=sp.PIPE)
    spot = None; good = None; tf = SEQ['n_teatro']
    for f in range(a, b):
        t = f / FPS
        if t < COLD:                                   # apertura: lo spettacolo di Arlecchino a tutto schermo
            im = cv2.resize(hero(t * FPS / (len(hero_frames()) - 1)), (W, H), interpolation=cv2.INTER_CUBIC)
            q = ease(cl((t - (COLD - 0.45)) / 0.45))
            if q > 0: im = paste_rect(frame_ep(t, f, P.title_card(0)), im, lerp4([0, 0, W, H], WIN_RECT, q))
            enc.stdin.write(im.tobytes()); continue
        if F0 <= t < F0 + S_DUR:                       # il teatro: sipario e spot dentro il sito
            ft = t - F0; fi = int(ft * FPS)
            win = im3(tf[min(fi, NCAP - 1)]).copy()
            if CLICK - 9 <= fi <= CLICK + 3:
                q = ease(cl((fi - (CLICK - 9)) / 8)); cx = lerp(WW * 0.8, PLAYXY[0], q); cy = lerp(WH * 0.85, PLAYXY[1], q)
                cursor(win, cx, cy, press=cl((fi - CLICK + 1) / 3) if fi >= CLICK - 1 else 0)
            if ft >= S_PLAY:
                if spot is None: spot = spot_frames(); good = next(spot)
                st = ft - S_PLAY
                if st < SPOT_D:
                    sf = next(spot, good); good = sf
                else: sf = good
                win = paste_in(win, sf)
            labs = [(0.55, 'UX', 'lo spot è nel sito, dietro il sipario', True, 40, 40)] if ft < S_PLAY + 3.0 else []
            for tr, kind, text, ok, x, y in labs: show_label(win, label(kind, text, ok), x, y, ft - tr)
            enc.stdin.write(frame_ep(t, f, win, 'NUOVO', subs=ft < S_PLAY).tobytes()); continue
        s = scene_at(t)
        if s is None: win = np.full((WH, WW, 3), CREAM[::-1], np.uint8); pill = None; labs = ()
        else: t0, t1, fn, pill, labs = s; win = fn(cl((t - t0) / (t1 - t0)), t).copy()
        for j, (tr, kind, text, ok, x, y) in enumerate(labs):
            if any(l2[5] == y and l2[0] > tr and t >= s[0] + l2[0] for l2 in labs): continue
            show_label(win, label(kind, text, ok), x, y, t - (s[0] + tr))
        enc.stdin.write(frame_ep(t, f, win, pill).tobytes())
    enc.stdin.close(); enc.wait()

def events():
    ev = [(0.0, 'wh2'), (1.45, 'tap'), (1.55, 'tin'), (2.95, 'riser'), (3.15, 'pop'), (3.3, 'tick'), (5.0, 'wh1'), (5.6, 'pop'), (6.4, 'tick'),
          (COLD - 1.05, 'riser'), (COLD - 0.45, 'thump'), (L0(0) + 0.05, 'pop')]          # il gancio: ogni azione ha il suo suono
    ev += [(L0(3), 'wh1'), (L0(4), 'wh1'), (P0[4] + 5.2, 'wh2')]
    for s in S:
        for (tr, kind, text, ok, x, y) in s[4]: ev.append((s[0] + tr, 'pop' if not ok else 'tick'))
    ev += [(L0(5), 'wh1'), (L0(6), 'wh1')]
    ev += [(L0(7) + 0.46 * (END(7) + 0.25 - L0(7)), 'tap'), (L0(7) + 0.55 * (END(7) + 0.25 - L0(7)), 'wh2')]
    ev += [(END(7) + 0.25, 'riser'), (END(7) + 0.5, 'paper')]
    ev += [(P0[8] + 7.85, 'wh1'), (L0(9), 'wh1'), (L0(10), 'wh1'), (L0(11), 'wh1'), (L0(12), 'wh1'), (M12, 'paper'), (L0(13), 'thump')]
    ev += [(A14 + 1.45, 'tap'), (A14 + 1.55, 'tin'), (A14 + 3.0, 'riser'), (A14 + 3.15, 'pop'), (H14, 'wh2'), (R14, 'wh1'), (O14, 'wh1')]
    ev += [(L0(15), 'wh1'), (L0(16), 'wh1'), (L0(18), 'wh1'), (L0(19), 'wh1')]
    ev += [(F0, 'wh1'), (F0 + CLICK / FPS, 'tap'), (F0 + CLICK / FPS + 0.1, 'paper'), (BVE, 'wh2')]
    d = LEN[SI + 1] - LB
    for r in range(len(TOOLS)): ev.append((P0[SI + 1] + LB - 0.3 + d * r / (len(TOOLS) * 1.15) + 0.05, 'pop'))
    ev += [(P0[SI + 2] - 0.1, 'thump'), (P0[SI + 3] - 0.35, 'wh2'), (P0[SI + 3], 'pop'), (CALI_T0, 'wh1'), (CALI_T0 + 0.7, 'thump'), (CALI_T0 + 0.75, 'purr')]
    return ev

if __name__ == '__main__':
    a = int(float(sys.argv[1]) * FPS) if len(sys.argv) > 2 else 0
    b = int(float(sys.argv[2]) * FPS) if len(sys.argv) > 2 else None
    out = E + 'out/ep3_v.mp4' if b is None else '/tmp/ep3_test.mp4'
    print('totale', round(TOTAL, 2), 'jingle a', JCUT, 'teatro', round(F0, 2), '->', round(F0 + S_DUR, 2), 'spot da', round(F0 + S_PLAY, 2))
    render(out, a, b)
