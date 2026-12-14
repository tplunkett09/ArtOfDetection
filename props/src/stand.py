import math, sys, numpy as np, cv2, cairocffi as cc
from common import *
W, H = 640, 760
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
img = np.zeros((H, W, 4), np.float32)
L = np.array([-0.5, -0.55, 0.67]); L /= np.linalg.norm(L)
Hv = (L + np.array([0, 0, 1])) / np.linalg.norm(L + np.array([0, 0, 1]))

def lit(nx, ny, nz, base, sp_pow=40, sp_amt=.4, amb=.3):
    d = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    h = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1)
    return np.clip(base * (amb + .8 * d)[..., None] + (h ** sp_pow * sp_amt)[..., None], 0, 1)

# wood texture: long grain along x with knots of variation
g1 = noise(H, W, 40, 2, 4)
streaks = cv2.resize(np.random.default_rng(3).random((H // 3, 12)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
aniso = cv2.resize(noise(H, W // 10, 6, 31, 3), (W, H), interpolation=cv2.INTER_CUBIC)     # stretched along x
rings = np.sin(yy * .55 + aniso * 22 + g1 * 6) * .5 + .5
rings = rings ** 2.2
wood_base = np.array([0.34, 0.18, 0.08])
wood = wood_base * (0.75 + 0.35 * rings)[..., None] * (0.85 + 0.3 * g1)[..., None]

cx, ty, rx, ry, th = 320, 560, 235, 62, 52
# ---------- base side (cylinder band) ----------
u = (xx - cx) / rx; s = np.sqrt(np.clip(1 - u ** 2, 0, 1))
side = ((np.abs(u) < 1) & (yy >= ty + ry * s * 0) & (yy <= ty + th + ry * s) & (yy >= ty)).astype(np.float32)
side *= (yy >= ty - 0)  # band from top ellipse centre line down
side_col = lit(u, np.zeros_like(u) + .1, s, wood * .85, 30, .3)
# routed edge groove
groove = np.exp(-((yy - (ty + ry * s + 14)) / 2.2) ** 2) * .5
side_col *= (1 - groove[..., None])
img = over(img, np.concatenate([side_col, blur(side, .7)[..., None]], -1))
# ---------- base top (flat ellipse, varnished) ----------
e = ((xx - cx) / rx) ** 2 + ((yy - ty) / ry) ** 2
top = (e <= 1).astype(np.float32)
top_col = lit(np.zeros_like(u) + 0, np.zeros_like(u) - .75, np.zeros_like(u) + .66, wood * 1.05, 25, .0)
sheen = np.exp(-(((xx - (cx - 70)) / 120) ** 2 + ((yy - (ty - 20)) / 22) ** 2)) * .28
top_col = np.clip(top_col + sheen[..., None], 0, 1)
edge_hi = np.clip(1 - np.abs(e - .96) * 25, 0, 1) * .25 * (yy > ty)
top_col += edge_hi[..., None]
img = over(img, np.concatenate([np.clip(top_col, 0, 1), blur(top, .7)[..., None]], -1))

# ---------- velvet pad with empty impression ----------
pcx, pcy, prx, pry = cx + 10, ty - 6, 125, 33
ep = ((xx - pcx) / prx) ** 2 + ((yy - pcy) / pry) ** 2
pad = (ep <= 1).astype(np.float32)
velvet = np.array([0.04, 0.15, 0.09])
fuzz = noise(H, W, 1.5, 8, 2)
vel = velvet * (0.75 + 0.5 * fuzz)[..., None] * (0.8 + 0.4 * np.clip((pcx + 60 - xx) / 250, 0, 1))[..., None] * (1 + 0.6 * np.clip(ep - .7, 0, 1) * 1.5)[..., None]   # velvet brightens at grazing edge
img = over(img, np.concatenate([np.clip(vel, 0, 1), blur(pad, .8)[..., None]], -1))
# where the watch sat: a pressed circle, darker inside, dust-free ring
ew = ((xx - pcx) / 68) ** 2 + ((yy - pcy + 2) / 19) ** 2
dent = np.clip(1 - ew, 0, 1) ** .5 * pad
img[..., :3] *= (1 - .38 * dent)[..., None]
ringl = blur(np.clip(1 - np.abs(ew - 1) * 7, 0, 1) * pad, 1.5) * .12
img[..., :3] += ringl[..., None] * np.array([.5, .55, .45])

# ---------- brass post + hook ----------
brass = np.array([0.80, 0.62, 0.26])
post = np.zeros((H, W), np.uint8)
path = [(cx - 40, ty - 18)] + [(cx - 40, y) for y in range(ty - 18, 210, -4)]
arc_c = (cx + 15, 210); arc_r = 55
for t in np.linspace(math.pi, 2 * math.pi + .5, 80):
    path.append((arc_c[0] + arc_r * math.cos(t), arc_c[1] + arc_r * math.sin(t) * .9))
path_np = np.array(path, np.int32)
cv2.polylines(post, [path_np], False, 255, 1)
dist = cv2.distanceTransform(255 - post, cv2.DIST_L2, 5)
R = 9.0
pm = np.clip(R + .5 - dist, 0, 1)
gy, gx = np.gradient(cv2.GaussianBlur(dist, (0, 0), 1)); gn = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
t = np.clip(dist / R, 0, .999); nz = np.sqrt(1 - t ** 2)
pcol = lit(gx / gn * t, gy / gn * t, nz, brass, 70, .9, .25)
tarnish = noise(H, W, 6, 15, 3)
pcol *= (0.85 + 0.2 * tarnish)[..., None]
# collar where post meets the base
col_m = np.exp(-(((xx - (cx - 40)) / 22) ** 4 + ((yy - (ty - 20)) / 9) ** 4))
img = over(img, np.concatenate([pcol, pm[..., None]], -1))
ccol = lit((xx - (cx - 40)) / 22, np.zeros_like(xx), np.sqrt(np.clip(1 - ((xx - (cx - 40)) / 22) ** 2, 0, 1)), brass * .9, 60, .7)
img = over(img, np.concatenate([ccol, np.clip(col_m * 1.5, 0, 1)[..., None]], -1))

# ---------- broken chain dangling from the hook ----------
hook_end = path[-1]
s_, c_ = surface(W, H)
x0, y0 = hook_end
links = []
for i in range(6):
    links.append((x0 + math.sin(i * .5) * 2, y0 + 16 + i * 25, i % 2))
for (lx, ly, o) in links:
    c_.save(); c_.translate(lx, ly)
    if o: c_.scale(.35, 1)
    else: c_.scale(1, 1)
    c_.arc(0, 0, 13, 0, 2 * math.pi); c_.restore()
    c_.set_line_width(4.2)
    g = cc.LinearGradient(lx - 8, ly - 8, lx + 8, ly + 8)
    g.add_color_stop_rgba(0, 1, .9, .55, 1); g.add_color_stop_rgba(.5, .72, .55, .22, 1); g.add_color_stop_rgba(1, .35, .25, .08, 1)
    c_.set_source(g); c_.stroke()
# last link snapped open
lx, ly, _ = links[-1]
c_.set_source_rgba(0, 0, 0, 0)
chain = to_rgba(s_)
gap = np.exp(-(((xx - (lx + 9)) / 4) ** 2 + ((yy - (ly + 4)) / 5) ** 2))
chain[..., 3] *= (1 - np.clip(gap * 3, 0, 1))
img = over(img, blur(chain, .5))

# ---------- engraved brass plaque on the front ----------
s_, c_ = surface(W, H)
pxp, pyp = cx - 55, ty + ry + 8
c_.rectangle(pxp, pyp, 110, 30)
g = cc.LinearGradient(pxp, pyp, pxp, pyp + 30)
g.add_color_stop_rgba(0, .95, .82, .45, 1); g.add_color_stop_rgba(.5, .74, .57, .24, 1); g.add_color_stop_rgba(1, .5, .36, .12, 1)
c_.set_source(g); c_.fill()
c_.select_font_face('serif', 0, 1); c_.set_font_size(15)
c_.set_source_rgba(.25, .16, .05, .9)
txt = 'W. H. 1952'; ext = c_.text_extents(txt)
c_.move_to(pxp + 55 - ext[2] / 2, pyp + 20); c_.show_text(txt)
img = over(img, blur(to_rgba(s_), .5))

# ---------- shadow ----------
sh = np.exp(-(((xx - cx - 25) / (rx * 1.12)) ** 2 + ((yy - (ty + th + ry + 4)) / 26) ** 2)) * .55
img = over(np.concatenate([np.zeros((H, W, 3)), sh[..., None]], -1), img)
img = grain(img, .008)
save(img, sys.argv[1])
