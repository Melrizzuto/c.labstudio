"""Rifatto ep.04 Amarelli — montaggio nel formato della serie (16:9, 1920x1080, 24 fps)."""
import cv2, numpy as np, json, os, subprocess, glob, sys
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 24
E = '/home/claude/amarelli/ep/'; A = '/home/claude/amarelli/'
FS = ['/home/claude/amarelli/node_modules/@fontsource/', '/home/claude/node_modules/@fontsource/']
def F(pkg, f, s):
    for b in FS:
        p = b+pkg+'/files/'+f
        if os.path.exists(p): return ImageFont.truetype(p, s)
    raise SystemExit(pkg)
BOD = lambda s: F('bodoni-moda', 'bodoni-moda-latin-900-normal.woff', s)
BODB = lambda s: F('bodoni-moda', 'bodoni-moda-latin-700-normal.woff', s)
BODI = lambda s: F('bodoni-moda', 'bodoni-moda-latin-400-italic.woff', s)
FELL = lambda s: F('im-fell-english', 'im-fell-english-latin-400-normal.woff', s)
MONO = lambda s: F('space-mono', 'space-mono-latin-700-normal.woff', s)
ARCH = lambda s: F('archivo-black', 'archivo-black-latin-400-normal.woff', s)
INK = (35, 28, 25); CREAM = (243, 235, 221); RED = (200, 32, 26); LIME = (214, 245, 74); BLUE = (43, 75, 216)
seg = json.load(open(E+'segments.json'))     # [[start,end], ...] 21 battute, secondi
LINES = json.load(open(E+'lines.json'))
total = seg[-1][1]+2.2
N = int(total*FPS)
# ---------- risorse ----------
carta = cv2.resize(cv2.imread(A+'v8/img/carta.jpg'), (W, W))[:H]
WX, WY, WW, WH = 66, 118, 1376, 774          # finestra del contenuto
MEL = {n: sorted(glob.glob(A+f'mel/key/{n}_*.png')) for n in ['m1_calma', 'm2_ironica', 'm3_entusiasta', 'm4_curiosa']}
MELC = {}
def mel_frame(name, i):
    fs = MEL[name]; p = fs[i % len(fs)]
    if p not in MELC:
        if len(MELC) > 300: MELC.clear()
        MELC[p] = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    return MELC[p]
def fit(im, w, h, mode='cover'):
    s = (max if mode == 'cover' else min)(w/im.shape[1], h/im.shape[0])
    r = cv2.resize(im, (max(1, round(im.shape[1]*s)), max(1, round(im.shape[0]*s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    if mode == 'cover':
        y = (r.shape[0]-h)//2; x = (r.shape[1]-w)//2; return r[y:y+h, x:x+w]
    out = np.full((h, w, 3), CREAM[::-1], np.uint8); y = (h-r.shape[0])//2; x = (w-r.shape[1])//2
    out[y:y+r.shape[0], x:x+r.shape[1]] = r; return out
def pil_layer(w, h): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
def paste_rgba(dst, rgba, x, y, a=1.0):
    h, w = rgba.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(dst.shape[1], x+w), min(dst.shape[0], y+h)
    if x1 <= x0 or y1 <= y0: return
    s = rgba[y0-y:y1-y, x0-x:x1-x]; al = s[..., 3:4]/255.*a
    dst[y0:y1, x0:x1] = (dst[y0:y1, x0:x1]*(1-al)+s[..., :3]*al).astype(np.uint8)
def text_rgba(lines, w, h):
    im = pil_layer(w, h); d = ImageDraw.Draw(im)
    for item in lines:
        t, f, c, x, y = item[:5]; anchor = item[5] if len(item) > 5 else 'la'
        d.text((x, y), t, font=f, fill=c+(255,), anchor=anchor)
    a = np.array(im); return np.dstack([a[..., [2, 1, 0]], a[..., 3]])
def pill(text, bg, fg, font, pad=(22, 10)):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1))); bb = d.textbbox((0, 0), text, font=font)
    w = bb[2]-bb[0]+pad[0]*2; h = bb[3]-bb[1]+pad[1]*2
    im = pil_layer(w, h); dd = ImageDraw.Draw(im); dd.rounded_rectangle((0, 0, w-1, h-1), radius=h//2, fill=bg+(255,))
    dd.text((pad[0]-bb[0], pad[1]-bb[1]), text, font=font, fill=fg+(255,))
    a = np.array(im); return np.dstack([a[..., [2, 1, 0]], a[..., 3]])
ease = lambda t: t*t*(3-2*t)
# ---------- cornice fissa ----------
frame_base = carta.copy()
cv2.rectangle(frame_base, (WX-6, WY-6), (WX+WW+5, WY+WH+5), INK[::-1], -1)
# striscia a scacchi in basso
for i in range(0, W, 30):
    for j in range(H-36, H, 18):
        if ((i//30)+(j//18)) % 2 == 0: cv2.rectangle(frame_base, (i, j), (i+29, j+17), (190, 110, 40), -1)
        else: cv2.rectangle(frame_base, (i, j), (i+29, j+17), (250, 245, 240), -1)
TOP = text_rgba([('Rifatto.', BOD(52), INK, 66, 24), ('EP.04 · AMARELLI · CONCEPT', MONO(20), INK, 300, 46)], W, 110)
paste_rgba(frame_base, TOP, 0, 0)
CHAP = [('INTRO', 0, 4), ('PRIMA', 4, 9), ('IDEA', 9, 13), ('DOPO', 13, 20), ('FINE', 20, 21)]
CONC = pill('concept non ufficiale · non affiliato ad Amarelli', (205, 200, 192), INK, MONO(15))
PRIMA = pill('PRIMA', INK, CREAM, ARCH(26)); DOPO = pill('DOPO', RED, CREAM, ARCH(26))
def chapters(img, t):
    x = 980
    for name, a, b in CHAP:
        t0 = seg[a][0]; t1 = seg[b-1][1]; k = np.clip((t-t0)/(t1-t0), 0, 1)
        cv2.rectangle(img, (x, 50), (x+150, 62), (200, 190, 175), -1)
        if k > 0: cv2.rectangle(img, (x, 50), (x+int(150*k), 62), RED[::-1] if 0 < k < 1 else INK[::-1], -1)
        paste_rgba(img, LBL[name], x, 22); x += 170
LBL = {n: text_rgba([(n, MONO(15), INK, 0, 0)], 150, 24) for n, _, _ in CHAP}
# ---------- sottotitoli (spezzati in righe brevi) ----------
def wrap(t, font, maxw):
    words = t.split(); rows = []; cur = ''
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    for w_ in words:
        tt = (cur+' '+w_).strip()
        if d.textlength(tt, font=font) > maxw and cur: rows.append(cur); cur = w_
        else: cur = tt
    if cur: rows.append(cur)
    return rows
SUBF = BODB(36)
SUBS = []
for k, line in enumerate(LINES):
    rows = wrap(line, SUBF, 1180); chunks = [rows[i:i+2] for i in range(0, len(rows), 2)]
    t0, t1 = seg[k]; L = sum(len(' '.join(c)) for c in chunks); tt = t0
    for c in chunks:
        dt = (t1-t0)*len(' '.join(c))/max(1, L); SUBS.append((tt, tt+dt, c)); tt += dt
SUBC = {}
def sub_img(rows):
    key = '|'.join(rows)
    if key in SUBC: return SUBC[key]
    d = ImageDraw.Draw(Image.new('RGB', (1, 1))); lh = 50; ws = [d.textlength(r, font=SUBF) for r in rows]
    im = pil_layer(W, len(rows)*lh+10); dd = ImageDraw.Draw(im)
    for i, (r, w_) in enumerate(zip(rows, ws)):
        x = WX+WW//2-w_/2; y = 5+i*lh
        dd.rectangle((x-14, y-4, x+w_+14, y+lh-6), fill=(18, 14, 12, 235)); dd.text((x, y), r, font=SUBF, fill=CREAM+(255,))
    a = np.array(im); SUBC[key] = np.dstack([a[..., [2, 1, 0]], a[..., 3]]); return SUBC[key]
# ---------- contenuti della finestra ----------
def load_seq(prefix):
    return sorted(glob.glob(E+'dopo/'+prefix+'_*.jpg'))
SEQ = {p: load_seq(p) for p in ['a_apertura', 'b_capitoli', 'c_sorelle', 'd_lavorazione', 'e_bottega', 'f_borsa', 'g_cassetti', 'i_regalo', 'j_ricette', 'k_campagna', 'l_museo', 'm_indice']}
IMGC = {}
def img(p, w=WW, h=WH, mode='cover'):
    k = (p, w, h, mode)
    if k not in IMGC:
        if len(IMGC) > 200: IMGC.clear()
        IMGC[k] = fit(cv2.imread(p), w, h, mode)
    return IMGC[k]
def seq_at(names, k):
    fs = sum((SEQ[n] for n in names), []); return img(fs[min(len(fs)-1, int(k*(len(fs)-1)))])
def tins_row(k):
    out = np.full((WH, WW, 3), CREAM[::-1], np.uint8)
    for i, p in enumerate([A+'v8/seq/o000.jpg', A+'v8/seq/s_oro.jpg', A+'v8/seq/s_nera.jpg']):
        a = np.clip(k*3-i*.6, 0, 1); im = img(p, 430, 352); y = int(211+40*(1-ease(a)))
        x = 28+i*445
        if a > 0: out[y:y+352, x:x+430] = (out[y:y+352, x:x+430]*(1-a)+im*a).astype(np.uint8)
    return out
def push(im, k, z=1.08):
    zz = 1+(z-1)*ease(k); M = np.float32([[zz, 0, (1-zz)*WW/2], [0, zz, (1-zz)*WH/2]])
    return cv2.warpAffine(im, M, (WW, WH), borderMode=cv2.BORDER_REFLECT)
def phone(p, k, pill_txt=None):
    out = np.full((WH, WW, 3), (225, 230, 236), np.uint8)
    sc = img(p, 330, 714); x = WW//2-175; y = 30
    cv2.rectangle(out, (x-12, y-12), (x+342, y+726), (20, 20, 20), -1, cv2.LINE_AA); out[y:y+714, x:x+330] = sc
    if pill_txt:
        pl = pill(pill_txt, RED, CREAM, ARCH(30)); a = ease(min(1, max(0, (k-.12)*5)))
        paste_rgba(out, pl, WW//2-pl.shape[1]//2+int(260*0), 640-int(20*a), a)
    return out
def plate(p, title, k):
    out = np.full((WH, WW, 3), CREAM[::-1], np.uint8); im = img(p, 880, 586)
    out[70:656, 80:960] = push(cv2.resize(im, (880, 586)), k, 1.06)[:586, :880] if False else im
    t = text_rgba([(title, FELL(150), RED, 1010, 230)], WW, WH); paste_rgba(out, t, 0, 0, ease(min(1, k*4)))
    return out
def card(t1, t2, bg, k):
    out = np.full((WH, WW, 3), bg[::-1], np.uint8)
    tl = text_rgba([(t1, BOD(120), CREAM if bg != CREAM else INK, WW//2, 300, 'mm'), (t2, BODI(56), LIME if bg == BLUE else RED, WW//2, 430, 'mm')], WW, WH)
    paste_rgba(out, tl, 0, 0, ease(min(1, k*3))); return out
def title_card(k):
    out = np.full((WH, WW, 3), BLUE[::-1], np.uint8)
    t = text_rgba([('Rifatto.', BOD(210), CREAM, WW//2, 330, 'mm')], WW, WH); paste_rgba(out, t, 0, int(-30*(1-ease(min(1, k*3)))))
    pl = pill('ep.04 · Amarelli', LIME, INK, ARCH(40), (34, 14)); paste_rgba(out, pl, WW//2-pl.shape[1]//2, 470, ease(min(1, max(0, k*3-.4))))
    return out
def content(i, k):
    """i = battuta, k = 0..1 dentro la battuta"""
    if i == 0: return title_card(k)
    if i == 1: return push(img(A+'v8/seq/o000.jpg'), k)
    if i in (2, 3): return tins_row(k if i == 2 else 1)
    if i == 4: return phone(A+'prima/p2_hero.jpg', k)
    if i == 5: return phone(A+'prima/p1_popup.jpg', k, 'popup -10% appena entri')
    if i == 6: return phone(A+'prima/p3_storia.jpg', k, '300 anni in un «scopri di più»')
    if i == 7: return phone(A+'prima/p4_prodotti.jpg', k, 'I Prodotti: nessun prodotto')
    if i == 8: return phone(A+'prima/p5_museo.jpg', k, 'le latte? dentro una foto')
    if i == 9: return card('Tre capitoli.', 'il racconto che mancava', CREAM, k)
    if i == 10: return plate(A+'v8/img/tav_1731.jpg', '1731', k)
    if i == 11: return plate(A+'v8/img/tav_1978.jpg', '1978', k)
    if i == 12: return plate(A+'v8/img/tav_ny.jpg', 'Oggi', k)
    if i == 13: return seq_at(['a_apertura'], k*.35)
    if i == 14: return seq_at(['a_apertura'], .35+k*.65)
    if i == 15: return seq_at(['b_capitoli'], k)
    if i == 16:
        return seq_at(['e_bottega', 'f_borsa', 'g_cassetti', 'i_regalo'], k)
    if i == 17: return seq_at(['k_campagna'], k)
    if i == 18: return seq_at(['l_museo', 'm_indice'], k)
    if i == 19: return seq_at(['c_sorelle'], k)
    if i == 20: return card('E voi?', 'scrivetemelo nei commenti', BLUE, k)
    return np.full((WH, WW, 3), CREAM[::-1], np.uint8)
MELMAP = {0: 'm3_entusiasta', 1: 'm1_calma', 2: 'm1_calma', 3: 'm3_entusiasta', 4: 'm2_ironica', 5: 'm2_ironica', 6: 'm2_ironica', 7: 'm2_ironica', 8: 'm4_curiosa',
          9: 'm1_calma', 10: 'm1_calma', 11: 'm1_calma', 12: 'm3_entusiasta', 13: 'm3_entusiasta', 14: 'm3_entusiasta', 15: 'm1_calma', 16: 'm3_entusiasta',
          17: 'm4_curiosa', 18: 'm1_calma', 19: 'm3_entusiasta', 20: 'm4_curiosa'}
def line_at(t):
    for k, (a, b) in enumerate(seg):
        nb = seg[k+1][0] if k+1 < len(seg) else b+2.2
        if t < nb: return k, np.clip((t-a)/max(.01, nb-a), 0, 1)
    return len(seg)-1, 1.0
# ---------- Mel intera, bocca guidata dalla voce ----------
MH = 830
VIS = []
for k in range(4):
    v = cv2.imread(A+f'mel/sheet/v{k}.png', cv2.IMREAD_UNCHANGED); sc = MH/v.shape[0]
    VIS.append(cv2.resize(v, (round(v.shape[1]*sc), MH), interpolation=cv2.INTER_AREA))
MW = VIS[0].shape[1]
def _env():
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', E+'gen1.wav', '-ac', '1', '-ar', '24000', '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32)/32768
    hop = 1000; off = int(0.8*FPS)
    r = np.array([np.sqrt((a[i*hop:(i+1)*hop]**2).mean()+1e-9) for i in range(len(a)//hop)])
    db = 20*np.log10(r); db = db - np.percentile(db, 97)
    v = np.zeros(N, int)
    for f in range(N):
        j = f-off
        if 0 <= j < len(db):
            d = db[j]; v[f] = 2 if d > -9 else (1 if d > -18 else 0)
    # varieta': alterna 2/3 e 1 per non sembrare un metronomo
    for f in range(1, N):
        if v[f] == 2 and f % 5 == 0: v[f] = 3
    # niente scatti di un solo fotogramma
    for f in range(1, N-1):
        if v[f-1] == v[f+1] != v[f]: v[f] = v[f-1]
    return v
VIZ = _env()
SH = np.zeros((40, MW+60, 4), np.uint8); cv2.ellipse(SH, ((MW+60)//2, 20), ((MW+20)//2, 11), 0, 0, 360, (40, 30, 25, 90), -1, cv2.LINE_AA); SH = cv2.GaussianBlur(SH, (0, 0), 5)
FEET = 1032; MX = WX+WW+(W-WX-WW-MW)//2+4
def mel_full(fr, f):
    t = f/FPS; im = VIS[VIZ[f] if f < len(VIZ) else 0]
    talk = VIZ[max(0, f-6):f+1].mean() if f < len(VIZ) else 0
    ang = 0.9*np.sin(t*1.3) + 0.6*talk*np.sin(t*4.1); sy = 1+0.006*np.sin(t*2.2)
    M = cv2.getRotationMatrix2D((MW/2, MH), ang, 1.0); M[1] *= sy; M[1, 2] += MH*(1-sy)*0
    pad = 30; Mp = M.copy(); Mp[:, 2] += pad
    w = cv2.warpAffine(im, Mp, (MW+2*pad, MH+pad), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    paste_rgba(fr, SH, MX-30, FEET-14)
    paste_rgba(fr, w, MX-pad, FEET-MH-pad+int(MH*(1-sy)))
# ---------- render ----------
def render(out_path, start=0, end=None):
    end = end or N
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out_path], stdin=subprocess.PIPE)
    prev_i = -1; mel_i = 0
    for f in range(start, end):
        t = f/FPS; i, k = line_at(t); fr = frame_base.copy()
        c = content(i, k)
        if i != prev_i and prev_i >= 0 and f-start > 0: pass
        fr[WY:WY+WH, WX:WX+WW] = c
        # pillole
        if 4 <= i <= 8: paste_rgba(fr, PRIMA, WX+24, WY+22)
        if 13 <= i <= 19: paste_rgba(fr, DOPO, WX+24, WY+22)
        paste_rgba(fr, CONC, WX+WW-CONC.shape[1]-20, WY+22)
        chapters(fr, t)
        # Mel
        mel_full(fr, f)
        # sottotitoli
        for a, b, rows in SUBS:
            if a <= t < b:
                s = sub_img(rows); paste_rgba(fr, s, 0, WY+WH+14); break
        p.stdin.write(fr.tobytes()); prev_i = i
    p.stdin.close(); p.wait()
if __name__ == '__main__':
    a = int(float(sys.argv[2])*FPS) if len(sys.argv) > 2 else 0; b = int(float(sys.argv[3])*FPS) if len(sys.argv) > 3 else None
    render(sys.argv[1] if len(sys.argv) > 1 else E+'out/ep_v.mp4', a, b)
