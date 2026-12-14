import math, sys, numpy as np, cv2, cairocffi as cc
from common import *
W, H = 900, 600
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
L = np.array([-0.45, -0.6, 0.66]); L /= np.linalg.norm(L)
Hv = (L + np.array([0, 0, 1])) / np.linalg.norm(L + np.array([0, 0, 1]))

def mask_from(draw):
    s, c = surface(W, H); draw(c); c.set_source_rgba(1, 1, 1, 1); c.fill(); return to_rgba(s)[..., 3]

def body_path(c):
    c.move_to(230, 190)
    c.curve_to(320, 168, 580, 168, 670, 190)
    c.curve_to(740, 205, 772, 250, 784, 320)
    c.curve_to(806, 420, 796, 492, 742, 502)
    c.curve_to(700, 510, 668, 470, 640, 420)
    c.curve_to(606, 372, 294, 372, 260, 420)
    c.curve_to(232, 470, 200, 510, 158, 502)
    c.curve_to(104, 492, 94, 420, 116, 320)
    c.curve_to(128, 250, 160, 205, 230, 190)
    c.close_path()

body = mask_from(body_path)
height = blur(body, 22) * 60
def circle(cx, cy, r): return np.clip(r + .5 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2), 0, 1)

# features changing the height map
sticks = [(352, 330), (548, 330)]
for (sx, sy) in sticks:
    well = circle(sx, sy, 46); height -= blur(well, 4) * 6                    # recessed well
    cap = circle(sx, sy, 34); d = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2) / 34
    height += cap * (14 + 4 * d ** 2)                                         # concave cap, raised
dpad = mask_from(lambda c: (c.rectangle(262, 250, 22, 66), c.rectangle(240, 272, 66, 22)))
height += blur(dpad, 1.5) * 5
height -= blur(circle(273, 283, 44), 3) * 3
for (bx, by) in [(628, 250), (660, 282), (628, 314), (596, 282)]:
    height += blur(circle(bx, by, 15), 1.2) * 6
pad_m = mask_from(lambda c: (c.rectangle(372, 200, 156, 70)))
height -= blur(pad_m, 2) * 2

gy, gx = np.gradient(blur(height, 1.2))
nx, ny = -gx * .9, -gy * .9; nz = np.ones_like(nx)
n = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nx /= n; ny /= n; nz /= n
dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
spec = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1) ** 26 * .32

base = np.ones((H, W, 3)) * np.array([0.10, 0.105, 0.118])
tex = noise(H, W, 1.2, 4, 1)                                     # fine plastic texture
base *= (0.93 + 0.14 * tex)[..., None]
# face buttons tinted, touchpad slightly glossier
for (bx, by), col in zip([(628, 250), (660, 282), (628, 314), (596, 282)],
                         [(.13, .2, .17), (.22, .12, .13), (.13, .15, .22), (.2, .14, .2)]):
    m = circle(bx, by, 15)[..., None]; base = base * (1 - m) + np.array(col) * m
for (sx, sy) in sticks:
    m = circle(sx, sy, 34); ring = np.clip(1 - np.abs(np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2) - 30) / 2.2, 0, 1)
    base *= (1 - .35 * ring * m)[..., None]                          # rubber grip ring
col = base * (0.28 + 0.95 * dif)[..., None] + spec[..., None]
col += (blur(pad_m, 2) * spec * .6)[..., None]
# seam line around the edge
edge = blur(body, 4); seam = np.clip(1 - np.abs(edge - .62) * 22, 0, 1) * body * .35
col *= (1 - seam)[..., None]
ctrl = np.concatenate([np.clip(col, 0, 1), blur(body, .7)[..., None]], -1)

# dead light bar (dark translucent strip)
lb = mask_from(lambda c: c.rectangle(400, 182, 100, 7))
ctrl[..., :3] = ctrl[..., :3] * (1 - lb[..., None] * .5) + np.array([.18, .05, .05]) * lb[..., None] * .5

# shadow cast onto the cushion
sh = blur(body, 16); M = np.float32([[1, 0, 26], [0, 1, 34]])
sh = cv2.warpAffine(sh, M, (W, H)) * .62
img = over(np.concatenate([np.zeros((H, W, 3)), sh[..., None]], -1), ctrl)

# tilt it like it was dropped
R = cv2.getRotationMatrix2D((W / 2, H / 2), 11, 0.94)
img = cv2.warpAffine(img, R, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
img = grain(img, .006)
save(img, sys.argv[1])
