import math, sys, numpy as np, cv2, cairocffi as cc
from common import *
# Broken window glass on a surface, with a crumpled pawn-shop flyer tangled in it.
W, H = 760, 520
rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
img = np.zeros((H, W, 4), np.float32)

# ---------- soft contact shadow ----------
sh = np.exp(-(((xx - 380) / 300) ** 2 + ((yy - 360) / 95) ** 2)) * .35
img = over(img, np.concatenate([np.zeros((H, W, 3)), sh[..., None]], -1))

# ---------- crumpled flyer (under some shards) ----------
s, c = surface(W, H)
c.translate(300, 250); c.rotate(-.18)
pts = [(-150, -95), (-60, -108), (40, -100), (150, -88), (162, 10), (148, 98), (30, 110), (-90, 104), (-158, 96), (-165, -5)]
pts = [(x + rng.normal(0, 6), y + rng.normal(0, 6)) for x, y in pts]
c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
c.set_source_rgba(.96, .93, .80, 1); c.fill_preserve(); c.set_source_rgba(.55, .5, .38, .6); c.set_line_width(1.2); c.stroke()
# header band + text
c.rectangle(-140, -92, 285, 46); c.set_source_rgba(.70, .12, .10, .95); c.fill()
c.select_font_face('sans-serif', 0, 1); c.set_font_size(25); c.set_source_rgba(1, .93, .55, 1)
c.move_to(-128, -58); c.show_text('GOLD RUSH PAWN')
c.set_font_size(15); c.set_source_rgba(.15, .12, .1, .9)
for i, t in enumerate(['WE BUY WATCHES & JEWELRY', 'CASH SAME DAY  ·  NO QUESTIONS', '1204 MAIN ST  ·  OPEN LATE']):
    c.move_to(-128, -18 + i*24); c.show_text(t)
# pencil scrawl
c.select_font_face('serif', 1, 0); c.set_font_size(19); c.set_source_rgba(.25, .25, .3, .85)
c.move_to(-40, 80); c.rotate(-.06); c.show_text('owe Jax $200 by FRI!!')
flyer = to_rgba(s)
# crumple shading: folds as light/dark creases
fold = np.zeros((H, W), np.float32)
for i in range(9):
    a = rng.uniform(0, math.pi); cx_, cy_ = rng.uniform(170, 440), rng.uniform(160, 340)
    d = (xx - cx_)*math.cos(a) + (yy - cy_)*math.sin(a)
    fold += np.tanh(d / rng.uniform(6, 14)) * rng.uniform(.04, .09) * np.exp(-((xx - cx_)**2 + (yy - cy_)**2) / (2*120**2))
nz = noise(H, W, 18, 4, 3) - .5
shade = 1 + fold + nz*.06
flyer[..., :3] = np.clip(flyer[..., :3] * shade[..., None], 0, 1)
flyer = blur(flyer, .5)
img = over(img, flyer)

# ---------- glass shards ----------
def shard(cx, cy, r, rot, seed):
    r2 = np.random.default_rng(seed); n = r2.integers(3, 6)
    angs = np.sort(r2.uniform(0, 2*math.pi, n))
    pts = [(cx + math.cos(a + rot)*r*r2.uniform(.45, 1), cy + math.sin(a + rot)*r*r2.uniform(.3, .7)) for a in angs]  # flattened: lying on a surface
    s, c = surface(W, H); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    c.set_source_rgba(1, 1, 1, 1); c.fill(); m = to_rgba(s)[..., 3]
    s2, c2 = surface(W, H); c2.move_to(*pts[0]); [c2.line_to(*p) for p in pts[1:]]; c2.close_path()
    c2.set_line_width(2.2); c2.set_source_rgba(1, 1, 1, 1); c2.stroke(); e = to_rgba(s2)[..., 3]
    return m, e
glass = np.zeros((H, W, 4), np.float32)
layout = [(470, 300, 70, .3), (560, 250, 55, 1.1), (400, 360, 48, 2.0), (520, 380, 40, .7), (620, 330, 36, 2.6),
          (220, 330, 42, 1.4), (330, 200, 30, .2), (660, 270, 26, 1.9), (450, 220, 28, 2.9), (280, 380, 24, .9)]
for i, (cx, cy, r, rot) in enumerate(layout):
    m, e = shard(cx, cy, r, rot, 50 + i)
    tint = np.array([.82, .92, .9])
    refl = np.clip(1 - np.abs((xx - cx)*.7 + (yy - cy) + rng.uniform(-10, 10)) / (r*.35), 0, 1) * .55
    a = m*(.16 + refl*.5)
    layer = np.zeros((H, W, 4), np.float32); layer[..., :3] = tint + refl[..., None]*.15; layer[..., 3] = a
    glass = over(glass, layer)
    edge = np.zeros((H, W, 4), np.float32); edge[..., :3] = np.array([.75, .95, .88]); edge[..., 3] = blur(e, .6) * .85
    glass = over(glass, edge)
    # shard shadow
    shd = np.zeros((H, W, 4), np.float32); shd[..., 3] = cv2.warpAffine(blur(m, 3), np.float32([[1, 0, 5], [0, 1, 6]]), (W, H)) * .22
    img = over(img, shd)
# sparkles
for k in range(28):
    cx, cy, r, _ = layout[rng.integers(len(layout))]
    px, py = cx + rng.normal(0, r*.5), cy + rng.normal(0, r*.3)
    d2 = (xx - px)**2 + (yy - py)**2; sp = np.exp(-d2 / rng.uniform(2, 7)) * rng.uniform(.6, 1)
    l = np.zeros((H, W, 4), np.float32); l[..., :3] = 1; l[..., 3] = sp; glass = over(glass, l)
img = over(img, glass)
img = grain(img, .006)
save(img, sys.argv[1])
