import cv2, numpy as np, sys
K = cv2.imread('/home/claude/amarelli/bb/img/proc/kf2.jpg')
# kf2 label panel (inner lid cream) – region of interest
KX0, KY0, KX1, KY1 = 1012, 266, 1164, 340
def grad(g):
    g = cv2.GaussianBlur(g, (0, 0), 1.2).astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1)
    return cv2.magnitude(gx, gy)
def ecc(tmpl, img, warp, mask=None, it=200):
    c = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, it, 1e-6)
    _, w = cv2.findTransformECC(tmpl, img, warp, cv2.MOTION_HOMOGRAPHY, c, mask, 5)
    return w

def T(x, y): return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], np.float64)
RX0, RY0, RX1, RY1 = 990, 250, 1190, 352          # lid with teal border (kf2 coords)
M = 40
def align(src, dst, Hinit, mask_src=None):
    """homography mapping src full-image coords -> dst full-image coords, refined on the lid ROI of src"""
    t = grad(cv2.cvtColor(src[RY0:RY1, RX0:RX1], cv2.COLOR_BGR2GRAY))
    # dst crop around where the ROI lands
    c = cv2.perspectiveTransform(np.float32([[[RX0, RY0]], [[RX1, RY1]]]), Hinit).reshape(-1, 2)
    dx0, dy0 = int(c[0, 0]) - M, int(c[0, 1]) - M; dx1, dy1 = int(c[1, 0]) + M, int(c[1, 1]) + M
    d = grad(cv2.cvtColor(dst[dy0:dy1, dx0:dx1], cv2.COLOR_BGR2GRAY))
    # warp maps template coords -> image coords (findTransformECC convention: template = 1st, input = 2nd)
    w0 = (np.linalg.inv(T(dx0, dy0)) @ Hinit @ T(RX0, RY0)).astype(np.float32)
    w = ecc(t, d, w0, mask_src)
    return T(dx0, dy0) @ w.astype(np.float64) @ np.linalg.inv(T(RX0, RY0))
