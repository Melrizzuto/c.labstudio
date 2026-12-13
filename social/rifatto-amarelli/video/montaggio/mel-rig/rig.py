"""Rig 2D di Mel (dal model sheet): bocche del mouth chart (Rhubarb A-H, X), testa che si inclina sul collo,
respiro sul petto, ondeggiamento sui piedi, faccia perplessa.  mel_frame(shape, pose, height) -> RGBA."""
import cv2, numpy as np, json, subprocess as sp, wave
D = '/home/claude/amarelli/mel/'
V = [cv2.imread(f'{D}sheet/v{i}.png', cv2.IMREAD_UNCHANGED) for i in range(4)]
FH, FW = V[0].shape[:2]
MC = (439, 444)                                  # centro della bocca
NECK = (431, 548)                                # perno della testa
PADX, PADT = 90, 70                              # margine per i movimenti

# --- viso senza bocca + pezzi di bocca veri (feltro) ---
def _red(v):
    r = v[..., :3].astype(int); return ((r[..., 2] > 150) & (r[..., 1] < 95) & (r[..., 0] < 95)).astype(np.uint8)
_m = np.zeros(V[0].shape[:2], np.uint8); _m[400:490, 395:485] = _red(V[0])[400:490, 395:485]
BASE = V[0].copy(); BASE[..., :3] = cv2.inpaint(V[0][..., :3], cv2.dilate(_m, np.ones((9, 9), np.uint8)), 7, cv2.INPAINT_TELEA)
def _patch(v):
    d = cv2.absdiff(v[..., :3], BASE[..., :3]).max(2)
    a = np.zeros(d.shape, np.uint8); a[395:500, 385:495] = (d[395:500, 385:495] > 28) * 255
    n, lab, st, _ = cv2.connectedComponentsWithStats(a); k = 1 + np.argmax(st[1:, 4]); a = np.where(lab == k, 255, 0).astype(np.uint8)
    a = cv2.GaussianBlur(cv2.dilate(a, np.ones((3, 3), np.uint8)), (0, 0), 1.2)
    ys, xs = np.nonzero(a > 3); y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
    p = np.dstack([v[y0:y1, x0:x1, :3], a[y0:y1, x0:x1]]); return p, ((x0 + x1) / 2, (y0 + y1) / 2)
P_LINE, C_LINE = _patch(V[0]); P_SMILE, C_SMILE = _patch(V[1]); P_O, C_O = _patch(V[2]); P_BIG, C_BIG = _patch(V[3])
def _put(img, p, c, sx=1.0, sy=1.0, ang=0.0, dx=0, dy=0):
    h, w = p.shape[:2]; nw, nh = max(2, int(w * sx)), max(2, int(h * sy))
    q = cv2.resize(p, (nw, nh), interpolation=cv2.INTER_CUBIC)
    if ang:
        M = cv2.getRotationMatrix2D((nw / 2, nh / 2), ang, 1); pad = 10
        M[:, 2] += pad; q = cv2.warpAffine(q, M, (nw + 2 * pad, nh + 2 * pad), flags=cv2.INTER_CUBIC); nw += 2 * pad; nh += 2 * pad
    x0 = int(round(c[0] + dx - nw / 2)); y0 = int(round(c[1] + dy - nh / 2))
    a = q[..., 3:].astype(np.float32) / 255; roi = img[y0:y0 + nh, x0:x0 + nw, :3]
    img[y0:y0 + nh, x0:x0 + nw, :3] = (q[..., :3] * a + roi * (1 - a)).astype(np.uint8)
# il mouth chart (Preston Blair / Rhubarb)
SPEC = {'X': (P_LINE, C_LINE, 1, 1, 0, 0), 'A': (P_LINE, C_LINE, 0.95, 0.8, 0, 0), 'B': (P_BIG, C_BIG, 1.12, 0.42, 0, 2),
        'C': (P_BIG, C_BIG, 1.12, 0.7, 0, 1), 'D': (P_BIG, C_BIG, 1.18, 1.0, 0, 2), 'E': (P_BIG, C_BIG, 0.92, 0.82, 0, 1),
        'F': (P_O, C_O, 0.78, 0.8, 0, 0), 'G': (P_BIG, C_BIG, 1.0, 0.36, 0, 2), 'H': (P_BIG, C_BIG, 1.0, 0.6, 0, 1),
        'S': (P_SMILE, C_SMILE, 1, 1, 0, 0), 'P': (P_LINE, C_LINE, 0.85, 1.0, -16, 0)}
MOUTH = {}
for k, (p, c, sx, sy, ang, dy) in SPEC.items():
    im = BASE.copy(); _put(im, p, MC, sx, sy, ang, 7 if k == 'P' else 0, dy); MOUTH[k] = im

# testa e capelli come pezzo rigido: maschera (sopra il collo + tutto il caschetto giallo), poi sfuma solo nel maglione
def _headw():
    v = V[0]; a = v[..., 3] > 40; r = v[..., :3].astype(int)
    hair = a & (r[..., 2] > 170) & (r[..., 1] > 120) & (r[..., 0] < 120) & (r[..., 2] - r[..., 0] > 90)
    hair[NECK[1] + 160:] = False
    n, lab, st, _ = cv2.connectedComponentsWithStats(hair.astype(np.uint8)); k = 1 + np.argmax(st[1:, 4]); hair = lab == k
    yy = np.arange(FH)[:, None]; m = ((yy < NECK[1] - 10) & a) | hair
    m = cv2.morphologyEx(m.astype(np.uint8) * 255, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    d = cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)
    w = np.exp(-(d / 34.0) ** 2); w[m > 0] = 1
    w = np.pad(w, ((PADT, 0), (PADX, PADX)), mode='edge')
    return w.astype(np.float32)
HEADW_FULL = _headw()
# --- deformazione (mesh warp): testa sul collo, respiro, ondeggiamento ---
_GRID = {}
def _grid(h):
    if h not in _GRID:
        k = h / (FH + PADT); w = int(round((FW + 2 * PADX) * k))
        xs, ys = np.meshgrid(np.arange(w, dtype=np.float32) / k - PADX, np.arange(h, dtype=np.float32) / k - PADT)
        ss = lambda a, b, y: np.clip((y - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((y - a) / (b - a), 0, 1))
        wh = cv2.remap(HEADW_FULL, (xs + PADX).astype(np.float32), (ys + PADT).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)   # peso testa (testa + capelli rigidi)
        wb = 1 - ss(640, 1260, ys)                                       # peso respiro (spalle e petto)
        wc = np.exp(-((ys - 850) / 260) ** 2)                            # allargamento del petto
        _GRID[h] = (xs, ys, wh.astype(np.float32), wb.astype(np.float32), wc.astype(np.float32), k)
    return _GRID[h]
def mel_frame(shape='X', head=0.0, breath=0.0, sway=0.0, nod=0.0, h=600):
    """head: gradi di inclinazione della testa (+ = verso destra dello schermo); breath: -1..1; sway: gradi sui piedi; nod: px (full) testa giù"""
    xs, ys, wh, wb, wc, k = _grid(h)
    fx, fy = FW / 2, FH
    a = np.deg2rad(-sway); x1 = fx + (xs - fx) * np.cos(a) - (ys - fy) * np.sin(a); y1 = fy + (xs - fx) * np.sin(a) + (ys - fy) * np.cos(a)
    b = 9.0 * breath; y1 = y1 + b * wb - nod * wh; x1 = x1 - (x1 - fx) * 0.012 * breath * wc
    t = np.deg2rad(-head) * wh; dx, dy = x1 - NECK[0], y1 - NECK[1]
    x2 = NECK[0] + dx * np.cos(t) - dy * np.sin(t); y2 = NECK[1] + dx * np.sin(t) + dy * np.cos(t)
    src = MOUTH[shape]
    return cv2.remap(src, x2.astype(np.float32), y2.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

# --- lip sync con Rhubarb (riconoscitore fonetico, va bene anche per l'italiano) ---
RH = '/tmp/rh/Rhubarb-Lip-Sync-1.13.0-Linux/rhubarb'
def lipsync(track, sr, n_frames, fps=24, tag='x'):
    p = f'/tmp/vo_{tag}.wav'; x = np.clip(track * 32767, -32768, 32767).astype(np.int16)
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes())
    out = sp.run([RH, '-r', 'phonetic', '-f', 'json', '--extendedShapes', 'GHX', p], capture_output=True, text=True).stdout
    cues = json.loads(out)['mouthCues']; S = ['X'] * n_frames
    for c in cues:
        for f in range(int(c['start'] * fps), min(n_frames, int(np.ceil(c['end'] * fps)))): S[f] = c['value']
    return S

def pose_track(S, env, perp, fps=24):
    """per ogni fotogramma: (bocca, testa, respiro, ondeggio, cenno).  env = volume 0..1, perp = 0..1 faccia perplessa"""
    n = len(S); out = []; env = np.convolve(env, np.ones(5) / 5, 'same')
    on = np.clip(np.diff(env, prepend=0) * 6, 0, 1)                     # attacchi delle sillabe → piccoli cenni
    nod = np.zeros(n)
    for f in np.nonzero(on > 0.35)[0]:
        for j in range(8):
            if f + j < n: nod[f + j] = max(nod[f + j], 7 * np.sin(np.pi * j / 8))
    for f in range(n):
        t = f / fps; p = perp[f]
        head = 1.6 * np.sin(t * 0.9) + 0.9 * np.sin(t * 2.3 + 1) + 2.2 * env[f] * np.sin(t * 3.1) + 7.5 * p
        breath = np.sin(2 * np.pi * t / 3.4)
        sway = 0.7 * np.sin(t * 0.6 + 0.5) - 1.6 * p
        m = S[f]
        if m == 'X' and p > 0.5: m = 'P'
        out.append((m, head, breath, sway, nod[f] - 6 * p))
    return out

def perp_env(times, n, fps=24, hold=1.7):
    e = np.zeros(n)
    for t0 in times:
        for f in range(int(t0 * fps), min(n, int((t0 + hold + 0.5) * fps))):
            r = f / fps - t0; e[f] = max(e[f], min(1, r / 0.25) if r < hold else max(0, 1 - (r - hold) / 0.45))
    return e * e * (3 - 2 * e)
