import math, sys, numpy as np, cv2
from common import *
W, H = 640, 760
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
img = np.zeros((H, W, 4), np.float32)

L = np.array([-0.55, -0.45, 0.70]); L /= np.linalg.norm(L)
V = np.array([0, 0, 1.0]); Hv = (L + V) / np.linalg.norm(L + V)
glaze = np.array([0.93, 0.90, 0.84])
speck = noise(H, W, 3, 4, 2)
speck = (speck > .82).astype(np.float32) * 0.06

def shade(nx, ny, nz, base, spec_pow=60, spec_amt=.55, amb=.32):
    d = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    h = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1)
    sp = h ** spec_pow * spec_amt
    fres = (1 - nz) ** 3 * .25                       # rim darkening/reflection
    col = base * (amb + .78 * d)[..., None] + sp[..., None] - fres[..., None] * .35
    return np.clip(col, 0, 1)

cx, yt, yb = 280, 215, 640
rx, rxb = 190, 178
ry, ryb = 46, 42
thick = 13

# ---------- handle (drawn first, body overlaps its ends) ----------
hc = np.zeros((H, W), np.uint8)
hx, hy, hrx, hry = cx + rx - 10, (yt + yb) / 2 - 5, 95, 150
pts = np.array([[hx + hrx * math.cos(t), hy + hry * math.sin(t)] for t in np.linspace(-1.35, 1.35, 300)], np.int32)
cv2.polylines(hc, [pts], False, 255, 1)
dist = cv2.distanceTransform(255 - hc, cv2.DIST_L2, 5)
R = 25.0
hm = np.clip(R + .5 - dist, 0, 1)
gy, gx = np.gradient(cv2.GaussianBlur(dist, (0, 0), 1))
gn = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
t = np.clip(dist / R, 0, .999)
nz = np.sqrt(1 - t ** 2); nx = gx / gn * t; ny = gy / gn * t
hcol = shade(nx, ny, nz, glaze) * (1 + speck[..., None] * -1)
img = over(img, np.concatenate([hcol, hm[..., None]], -1))

# ---------- body ----------
fy = (yy - yt) / (yb - yt)
rxy = rx + (rxb - rx) * np.clip(fy, 0, 1)
u = (xx - cx) / rxy
inside_x = np.abs(u) < 1
s = np.sqrt(np.clip(1 - u ** 2, 0, 1))
ry_y = ry + (ryb - ry) * np.clip(fy, 0, 1)
top_front = yt + ry * s
bot_front = yb + ryb * s
body = (inside_x & (yy >= yt) & (yy <= bot_front)).astype(np.float32)
# soften silhouette
body = blur(body, .7)
nx = u; nz = s; ny = np.zeros_like(u) + .05
bcol = shade(nx, ny, nz, glaze)
# thin navy band near the top
band = ((yy - top_front > 38) & (yy - top_front < 50)).astype(np.float32)
band = blur(band, .6)
bcol = bcol * (1 - band[..., None]) + bcol * np.array([.22, .27, .45]) * band[..., None] * 1.2
# ambient occlusion near the base + speckle
ao = np.clip((yy - (bot_front - 60)) / 60, 0, 1)
bcol *= (1 - .3 * ao)[..., None]
bcol -= speck[..., None] * .8
img = over(img, np.concatenate([np.clip(bcol, 0, 1), body[..., None]], -1))

# ---------- rim & opening ----------
e_out = ((xx - cx) / rx) ** 2 + ((yy - yt) / ry) ** 2
e_in = ((xx - cx) / (rx - thick)) ** 2 + ((yy - yt - 2) / (ry - thick * ry / rx)) ** 2
rim = ((e_out <= 1) & (e_in > 1)).astype(np.float32)
rim_col = np.ones((H, W, 3)) * glaze * 1.02
rim_col *= (0.9 + 0.1 * ((yy - yt) / ry))[..., None]                          # front lip lighter
img = over(img, np.concatenate([np.clip(rim_col, 0, 1), blur(rim, .6)[..., None]], -1))
# inner wall (back of the mug, in shadow toward the front)
inner = (e_in <= 1).astype(np.float32)
wall = glaze * 0.55
wall_col = np.ones((H, W, 3)) * wall * (1.15 - 0.6 * np.clip((yy - (yt - ry)) / (2 * ry), 0, 1))[..., None]
img = over(img, np.concatenate([np.clip(wall_col, 0, 1), blur(inner, .6)[..., None]], -1))
# tea surface
cy = yt + 30
e_tea = ((xx - cx) / (rx - thick - 2)) ** 2 + ((yy - cy) / (ry - 12)) ** 2
tea = ((e_tea <= 1) & (e_in <= 1)).astype(np.float32)
tea_col = np.ones((H, W, 3)) * np.array([0.30, 0.15, 0.06])
tea_col *= (0.75 + 0.35 * np.clip((xx - (cx - rx)) / (2 * rx), 0, 1))[..., None]
# reflection of a window on the liquid
refl = np.exp(-(((xx - (cx - 60)) / 55) ** 2 + ((yy - (cy - 6)) / 9) ** 2)) * .55
tea_col = tea_col + refl[..., None] * np.array([1, .95, .85])
meniscus = np.clip(1 - np.abs(e_tea - .93) * 14, 0, 1) * .25
tea_col += meniscus[..., None]
img = over(img, np.concatenate([np.clip(tea_col, 0, 1), blur(tea, .6)[..., None]], -1))

# ---------- lipstick print on the front rim ----------
lx = cx - 70
ly = yt + ry * math.sqrt(1 - ((lx - cx) / rx) ** 2) + 9
lip = np.zeros((H, W), np.float32)
dx, dy = (xx - lx) / 40, (yy - ly) / 17
upper = ((dx ** 2 + ((dy + .55) * 1.25) ** 2) < 1) & (dy < .1)
cupid = np.exp(-((dx / .18) ** 2)) * .45                                        # cupid's bow dip
upper &= (dy + .55 + cupid > -0.55)
lower = ((dx * 1.05) ** 2 + ((dy - .45) * 1.1) ** 2 < 1) & (dy > -.05)
lip = (upper | lower).astype(np.float32)
lip *= (np.abs(dy) > .07)                                                          # gap between lips
lines = noise(H, W, 2.2, 9, 2)
lines = cv2.resize(cv2.resize(lines, (W, H // 6)), (W, H))                         # vertical lip creases
patchy = noise(H, W, 14, 12, 3)
alpha = lip * np.clip(0.95 * (0.55 + 0.6 * patchy) * (0.6 + 0.5 * lines), 0, .92)
alpha = blur(alpha, .9) * np.clip(rim + body * (1 - inner), 0, 1)
lip_col = np.ones((H, W, 3)) * np.array([0.62, 0.04, 0.12])
lip_col += (np.clip(lines - .75, 0, 1) * .5)[..., None]                            # gloss on ridges
img = over(img, np.concatenate([np.clip(lip_col, 0, 1), alpha[..., None]], -1))
# smudge dragged down the outside
sm = np.exp(-(((xx - (lx + 8)) / 26) ** 2 + ((yy - (ly + 30)) / 22) ** 2)) * .28 * body
img = over(img, np.concatenate([np.ones((H, W, 3)) * np.array([.6, .05, .12]), (sm * patchy)[..., None]], -1))

# ---------- contact shadow ----------
sh = np.exp(-(((xx - cx - 30) / (rx * 1.15)) ** 2 + ((yy - (yb + ryb + 6)) / 22) ** 2)) * .5
shadow = np.concatenate([np.zeros((H, W, 3)), sh[..., None]], -1)
img = over(shadow, img)
img = grain(img, .008)
save(img, sys.argv[1])
