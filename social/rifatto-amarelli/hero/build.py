import cv2, numpy as np, cairocffi as cairo, subprocess, math

W, H, FPS = 1920, 1080, 24
C1_END = 5.0          # use clip1 0..5.0
C2_CUT = 3.0          # use clip2 0..3.0 (before the big slabs)
WIPE = 0.92           # rombo wipe length
HOLD = 0.25           # verde hold at the end
CX, CY = 0.52 * W, 0.38 * H   # burst centre in clip2
LIQ = (0x1A, 0x15, 0x13)
VERDE = (0x52, 0xB8, 0xA2)

def frames(path, t_end):
    cap = cv2.VideoCapture(path)
    n = int(round(t_end * FPS))
    out = []
    for _ in range(n):
        ok, f = cap.read()
        if not ok: break
        out.append(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA) if f.shape[1] != W else f)
    return out

def ease(x):  # easeInOutCubic
    return 4*x**3 if x < .5 else 1 - (-2*x + 2)**3 / 2

def diamond(surf_bgr, cx, cy, r, rgb, edge=None, rot=0.0):
    """draw an antialiased rombo (rotated square) onto a BGR frame"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.translate(cx, cy); c.rotate(rot)
    c.move_to(0, -r); c.line_to(r*0.78, 0); c.line_to(0, r); c.line_to(-r*0.78, 0); c.close_path()
    c.set_source_rgb(*[v/255 for v in rgb]); c.fill_preserve()
    if edge:
        c.set_line_width(max(2, r*0.025)); c.set_source_rgba(*[v/255 for v in edge], .9); c.stroke()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)
    alpha = a[..., 3:4].astype(np.uint16)
    col = a[..., :3]  # premultiplied BGRA -> BGR premult
    return ((surf_bgr.astype(np.uint16) * (255 - alpha)) // 255 + col).astype(np.uint8)

f1 = frames('clip1_fix.mp4', C1_END)   # clip v2: prima si apre il coperchio, poi escono; nome ritoccato
f2 = frames('clip2.mp4', C2_CUT)
last = f2[-1]
wipe = []
n = int(WIPE * FPS)
R_MAX = math.hypot(W, H) * 0.75
for i in range(n):
    t = i / (n - 1)
    fr = last.copy()
    # black liquorice rombo grows from the burst, slight spin
    tb = min(1, t / 0.62) ** 2.2
    cx = CX + (W/2 - CX) * tb; cy = CY + (H/2 - CY) * tb
    fr = diamond(fr, cx, cy, 30 + tb * R_MAX * 1.15, LIQ, edge=(0xF2, 0xC5, 0x42), rot=(1 - tb) * 0.5)
    # verde rombo opens inside it
    if t > 0.55:
        tv = ease((t - 0.55) / 0.45)
        fr = diamond(fr, W/2, H/2, 10 + tv * R_MAX * 1.15, VERDE)
    wipe.append(fr)
verde = np.zeros((H, W, 3), np.uint8); verde[:] = VERDE[::-1]
hold = [verde] * int(HOLD * FPS)
# fix colour order of the rombi: diamond() got RGB, cairo stores BGRA -> already BGR in memory

allf = f1 + f2 + wipe + hold
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', 'hero.mp4'],
                     stdin=subprocess.PIPE)
for f in allf: p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()
cv2.imwrite('poster.jpg', f1[0], [cv2.IMWRITE_JPEG_QUALITY, 82])
print(len(f1), len(f2), len(wipe), len(hold), len(allf) / FPS)
