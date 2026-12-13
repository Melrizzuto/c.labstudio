import sys; sys.path.insert(0, '.')
from lid import *
Hs = np.load('Hs.npy'); IDX = list(range(47, 120))
H60 = np.load('Href.npy')
c = np.float32([[[1088, 303]]])
pts = {i: cv2.perspectiveTransform(c, Hs[k])[0, 0] for k, i in enumerate(IDX)}
ref = pts[60]
good = [i for i in IDX if i >= 55 and not (70 <= i <= 81)]
def smooth(i):
    ws = [j for j in good if abs(j - i) <= 5] or [min(good, key=lambda j: abs(j - i))]
    return np.median([pts[j] for j in ws], 0) - ref
A0, A1 = 55, 60                                        # dissolvenza d'ingresso
# label patch from kf2 (panel interior), feathered
mask = np.zeros(K.shape[:2], np.float32)
cv2.rectangle(mask, (KX0 + 4, KY0 + 4), (KX1 - 4, KY1 - 6), 1.0, -1)
mask = cv2.GaussianBlur(mask, (0, 0), 3)
Kf = cv2.GaussianBlur(K, (0, 0), 0.7)
def fix(i, f):
    if i < A0: return f
    a = min(1.0, (i - A0 + 1) / (A1 - A0 + 1))
    d = smooth(i); H = T(d[0], d[1]) @ H60
    p = cv2.warpPerspective(Kf, H, (f.shape[1], f.shape[0]), flags=cv2.INTER_CUBIC)
    m = cv2.warpPerspective(mask, H, (f.shape[1], f.shape[0]))
    ys, xs = np.nonzero(m > 0.01); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    F, Pp, Mm = f[y0:y1, x0:x1].astype(np.float32), p[y0:y1, x0:x1].astype(np.float32), m[y0:y1, x0:x1]
    # colore: allinea la carta crema del patch a quella del fotogramma
    fl = cv2.cvtColor(F.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    pl = cv2.cvtColor(Pp.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    sel = (Mm > 0.9) & (pl[..., 0] > 170) & (fl[..., 0] > 170)
    if sel.sum() > 200:
        pl += (np.median(fl[sel], 0) - np.median(pl[sel], 0))
        Pp = cv2.cvtColor(np.clip(pl, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    # occlusioni: liquirizie (grandi macchie scure) e scintille gialle restano davanti
    hsv = cv2.cvtColor(F.astype(np.uint8), cv2.COLOR_BGR2HSV)
    dark = (hsv[..., 2] < 95).astype(np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    yel = ((hsv[..., 0] > 15) & (hsv[..., 0] < 40) & (hsv[..., 1] > 110) & (hsv[..., 2] > 150)).astype(np.uint8)
    occ = cv2.dilate(dark | yel, np.ones((5, 5), np.uint8)).astype(np.float32)
    occ = cv2.GaussianBlur(occ, (0, 0), 1.5)
    al = (Mm * (1 - occ) * a)[..., None]
    out = f.copy(); out[y0:y1, x0:x1] = np.clip(F * (1 - al) + Pp * al, 0, 255).astype(np.uint8)
    return out
if __name__ == '__main__':
    import os; os.makedirs('out', exist_ok=True)
    for i in range(1, 121):
        f = cv2.imread(f'fr/{i:03d}.png')
        cv2.imwrite(f'out/{i:03d}.png', fix(i, f) if i <= 119 else f)
