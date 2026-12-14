import math, numpy as np, cv2, sys
from common import *
W, H = 1280, 720
rng = np.random.default_rng(7)

# ---------- night exterior ----------
y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
sky = np.zeros((H, W, 3), np.float32)
top = np.array([0.035, 0.06, 0.12]); bot = np.array([0.10, 0.13, 0.17])
sky[:] = top * (1 - y[..., None]) + bot * y[..., None]
# clouds lit by moon
cl = noise(H, W, 260, 3, 5)
cl = np.clip((cl - 0.45) * 2.2, 0, 1)
mx, my = 0.76, 0.2
md = np.sqrt(((x - mx) * W / H) ** 2 + (y - my) ** 2)
moonlight = np.exp(-md * 3.2)
sky += cl[..., None] * (0.05 + 0.22 * moonlight[..., None]) * np.array([0.75, 0.82, 1.0])
sky += (np.exp(-md * 9) * 0.35)[..., None] * np.array([0.7, 0.8, 1.0])          # halo
moon = np.clip(1 - (md * H - 26) / 3, 0, 1)                                        # moon disc
sky = sky * (1 - moon[..., None]) + moon[..., None] * np.array([0.93, 0.94, 0.88])
# warm streetlight bokeh far away
for (bx, by, r, c) in [(0.12, 0.74, 30, (1, .72, .38)), (0.2, 0.77, 18, (1, .78, .45)), (0.9, 0.8, 22, (1, .7, .35))]:
    d = np.sqrt((x * W - bx * W) ** 2 + (y * H - by * H) ** 2)
    sky += (np.exp(-(d / r) ** 2) * 0.55)[..., None] * np.array(c)
img = np.concatenate([np.clip(sky, 0, 1), np.ones((H, W, 1), np.float32)], -1)

# ---------- tree silhouettes ----------
s, c = surface(W, H)
def branch(c, x0, y0, ang, ln, wd, depth):
    if depth == 0 or ln < 6: return
    x1 = x0 + math.cos(ang) * ln; y1 = y0 + math.sin(ang) * ln
    c.set_line_width(wd); c.move_to(x0, y0)
    c.curve_to(x0 + (x1 - x0) * .3 + rng.normal(0, ln * .08), y0 + (y1 - y0) * .3,
               x0 + (x1 - x0) * .7, y0 + (y1 - y0) * .7 + rng.normal(0, ln * .08), x1, y1)
    c.stroke()
    n = 2 if depth > 3 else rng.integers(2, 4)
    for i in range(n):
        branch(c, x1, y1, ang + rng.normal(0, .5) + (i - (n - 1) / 2) * .45, ln * rng.uniform(.62, .8), wd * .66, depth - 1)
c.set_source_rgba(0.012, 0.02, 0.03, 1); c.set_line_cap(1)
branch(c, 140, H + 20, -math.pi / 2 + .12, 210, 34, 9)
branch(c, 1180, H + 30, -math.pi / 2 - .25, 170, 26, 8)
c.rectangle(0, H - 70, W, 70); c.fill()                       # hedge line
trees = to_rgba(s)
hedge = noise(H, W, 30, 11, 3)
trees[..., 3] = np.maximum(trees[..., 3], (y[:, 0][:, None] * H > (H - 95 + hedge * 45)).astype(np.float32))
trees[..., :3] = np.array([0.012, 0.02, 0.03])
trees = blur(trees, 1.2)
img = over(img, trees)

# rain streaks
s, c = surface(W, H); c.set_line_width(1)
for i in range(420):
    x0, y0 = rng.uniform(0, W), rng.uniform(0, H); L = rng.uniform(14, 40)
    c.set_source_rgba(.75, .82, 1, rng.uniform(.04, .14)); c.move_to(x0, y0); c.line_to(x0 - L * .18, y0 + L); c.stroke()
img = over(img, blur(to_rgba(s), .6))

# ---------- window frame (painted wood, cross muntin, grain + bevel) ----------
import cairocffi as cc
fw = 34; mw = 24
s, c = surface(W, H)
def rail(c, x0, y0, w, h, vertical):
    g = cc.LinearGradient(x0, y0, x0 + (w if vertical else 0), y0 + (0 if vertical else h))
    g.add_color_stop_rgba(0, .95, .93, .88, 1); g.add_color_stop_rgba(.18, .88, .86, .81, 1)
    g.add_color_stop_rgba(.8, .74, .72, .67, 1); g.add_color_stop_rgba(1, .52, .5, .47, 1)
    c.set_source(g); c.rectangle(x0, y0, w, h); c.fill()
rail(c, 0, 0, W, fw, False); rail(c, 0, H - fw, W, fw, False); rail(c, 0, 0, fw, H, True); rail(c, W - fw, 0, fw, H, True)
rail(c, W / 2 - mw / 2, 0, mw, H, True); rail(c, 0, H / 2 - mw / 2, W, mw, False)
frame = to_rgba(s)
grainv = noise(H, W, 6, 21, 3)
streak = cv2.resize(np.random.default_rng(5).random((H // 2, 40)).astype(np.float32), (W, H))  # long streaks
wood = 0.92 + 0.08 * (0.6 * grainv + 0.4 * streak)
frame[..., :3] *= wood[..., None]
fmask = (frame[..., 3] > 0).astype(np.float32)
sh = blur(fmask, 7)
img[..., :3] *= (1 - 0.6 * np.clip(sh - fmask, 0, 1))[..., None]          # shadow cast into glass

exterior = img.copy()

# ---------- crack geometry (impact in lower-left pane) ----------
px0, py0, pw, ph = fw, H / 2 + mw / 2, W / 2 - mw / 2 - fw, H / 2 - mw / 2 - fw
ix, iy = 330, 500
nr = 22
rays = []
for k in range(nr):
    a = k / nr * 2 * math.pi + rng.normal(0, .1)
    pts = [(ix, iy)]; r = 0; aa = a
    while r < 700:
        r += rng.uniform(22, 60); aa += rng.normal(0, .035)
        pts.append((ix + math.cos(aa) * r, iy + math.sin(aa) * r))
    rays.append(pts)
def pt_at(ray, R):
    for p in ray:
        if math.hypot(p[0] - ix, p[1] - iy) >= R: return p
    return ray[-1]
hole = [pt_at(rays[k], rng.uniform(34, 58) if k % 2 else rng.uniform(46, 80)) for k in range(nr)]
rings = [rng.uniform(95, 115), rng.uniform(170, 210), rng.uniform(270, 320)]
ring_pts = [[pt_at(rays[k], R * rng.uniform(.85, 1.15)) for k in range(nr)] for R in rings]

def poly_mask(pts):
    s, c = surface(W, H); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    c.set_source_rgba(1, 1, 1, 1); c.fill(); return to_rgba(s)[..., 3]
pane_m = np.zeros((H, W), np.float32); pane_m[int(py0):int(py0 + ph), int(px0):int(px0 + pw)] = 1
hole_m = poly_mask(hole)

# ---------- glass: haze, reflections, refraction per shard ----------
glass_rgb = exterior[..., :3] * 0.9 + np.array([.08, .09, .11]) * 0.1
refl = np.clip(1 - np.abs((x + y * 0.6) - 0.55) * 3.0, 0, 1) * 0.06 + np.clip(1 - np.abs((x + y * 0.6) - 1.18) * 9, 0, 1) * 0.045
glass_rgb = glass_rgb + refl[..., None] * np.array([.85, .9, 1])
out_rgb = glass_rgb.copy()
inner = hole
for ri, rp in enumerate(ring_pts):
    for k in range(nr):
        k2 = (k + 1) % nr
        m = poly_mask([inner[k], rp[k], rp[k2], inner[k2]]) * pane_m
        dx, dy = rng.normal(0, 6 - ri * 1.6), rng.normal(0, 6 - ri * 1.6)
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        shifted = cv2.warpAffine(glass_rgb, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        tint = 1 + rng.uniform(-.1, .28) * (1 - ri * .3)
        out_rgb = out_rgb * (1 - m[..., None]) + np.clip(shifted * tint, 0, 1) * m[..., None]
    inner = rp
# through the hole you see the exterior clean (no glass)
out_rgb = out_rgb * (1 - hole_m[..., None]) + exterior[..., :3] * hole_m[..., None]
img[..., :3] = out_rgb * pane_m[..., None] + glass_rgb * (1 - pane_m[..., None])

# ---------- crack lines ----------
def crack_layer(col, wd, off, seed):
    r2 = np.random.default_rng(seed)
    s, c = surface(W, H); c.rectangle(px0, py0, pw, ph); c.clip()
    c.set_line_cap(1); c.set_line_join(1)
    for ray in rays:
        L = len(ray)
        for i in range(1, L):
            p0, p1 = ray[i - 1], ray[i]
            d = math.hypot(p1[0] - ix, p1[1] - iy)
            fade = max(0, 1 - d / 520)
            c.set_source_rgba(col[0], col[1], col[2], col[3] * (0.35 + 0.65 * fade) * r2.uniform(.6, 1))
            c.set_line_width(wd * (0.5 + fade))
            c.move_to(p0[0] + off[0], p0[1] + off[1]); c.line_to(p1[0] + off[0], p1[1] + off[1]); c.stroke()
            if r2.random() < .05 and d < 400:                     # small side branch
                a = math.atan2(p1[1] - p0[1], p1[0] - p0[0]) + r2.choice([-1, 1]) * r2.uniform(.5, 1.1)
                Lb = r2.uniform(15, 50); c.set_line_width(wd * .5)
                c.move_to(p1[0] + off[0], p1[1] + off[1]); c.line_to(p1[0] + math.cos(a) * Lb + off[0], p1[1] + math.sin(a) * Lb + off[1]); c.stroke()
    for rp in ring_pts:
        for k in range(nr):
            if r2.random() < .7:
                a, b = rp[k], rp[(k + 1) % nr]
                m1 = ((a[0] * 2 + b[0]) / 3 + r2.normal(0, 5), (a[1] * 2 + b[1]) / 3 + r2.normal(0, 5))
                m2 = ((a[0] + b[0] * 2) / 3 + r2.normal(0, 5), (a[1] + b[1] * 2) / 3 + r2.normal(0, 5))
                c.set_source_rgba(col[0], col[1], col[2], col[3] * .8); c.set_line_width(wd * .8)
                c.move_to(a[0] + off[0], a[1] + off[1]); c.line_to(m1[0] + off[0], m1[1] + off[1]); c.line_to(m2[0] + off[0], m2[1] + off[1]); c.line_to(b[0] + off[0], b[1] + off[1]); c.stroke()
    L = to_rgba(s); L[..., 3] *= (1 - hole_m); return L
dark = blur(crack_layer((0, 0, 0, .5), 1.6, (0.8, 1.0), 3), .8)
light = blur(crack_layer((1, 1, 1, .8), .8, (0, 0), 3), .35)
glow = blur(light, 2.5); glow[..., 3] *= .4
img = over(img, dark); img = over(img, glow); img = over(img, light)

# glass edge around the hole: thick green-white rim
edge = cv2.morphologyEx((hole_m > .5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((2, 2), np.uint8)).astype(np.float32)
# crushed glass haze around the impact
dd = np.sqrt((x * W - ix) ** 2 + (y * H - iy) ** 2)
hz = np.zeros((H, W, 4), np.float32); hz[..., :3] = .9; hz[..., 3] = np.exp(-((dd - 70) / 45) ** 2) * .16 * (1 - hole_m) * pane_m
img = over(img, hz)
eg = np.zeros((H, W, 4), np.float32); eg[..., :3] = np.array([.82, .95, .9]); eg[..., 3] = blur(edge, .6) * .55
img = over(img, eg)
# sparkles near the impact only
sp = np.zeros((H, W, 4), np.float32); sp[..., :3] = 1
for k in range(26):
    ray = rays[rng.integers(nr)]; p = ray[rng.integers(2, 9)]
    if not (px0 < p[0] < px0 + pw and py0 < p[1] < py0 + ph): continue
    yy, xx = int(p[1]), int(p[0]); r = int(rng.uniform(2, 4))
    patch = np.exp(-((np.arange(-8, 9)[:, None]) ** 2 + (np.arange(-8, 9)[None, :]) ** 2) / (r * r)) * rng.uniform(.5, .95)
    ys, xs = slice(max(0, yy - 8), yy + 9), slice(max(0, xx - 8), xx + 9)
    sp[ys, xs, 3] = np.maximum(sp[ys, xs, 3], patch[:sp[ys, xs, 3].shape[0], :sp[ys, xs, 3].shape[1]])
img = over(img, sp)

img = over(img, frame)
img = grain(img, 0.01)
img[..., 3] = 1
save(img, sys.argv[1])
