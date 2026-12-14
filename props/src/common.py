import numpy as np, cairocffi as cairo, cv2
from PIL import Image

def surface(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)

def to_rgba(s):
    """cairo premultiplied BGRA -> straight RGBA float 0..1"""
    w, h = s.get_width(), s.get_height()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w].astype(np.float32) / 255
    rgb = a[..., [2, 1, 0]]; al = a[..., 3:4]
    rgb = np.where(al > 0, rgb / np.maximum(al, 1e-6), 0)
    return np.concatenate([np.clip(rgb, 0, 1), al], -1)

def over(dst, src):
    """alpha composite straight RGBA src over dst"""
    sa = src[..., 3:4]; da = dst[..., 3:4]
    oa = sa + da * (1 - sa)
    rgb = (src[..., :3] * sa + dst[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    return np.concatenate([rgb, oa], -1)

def save(img, path):
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA').save(path)

def noise(h, w, scale, seed, octaves=4):
    """smooth value noise 0..1"""
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        gh, gw = max(2, int(h / scale) + 2), max(2, int(w / scale) + 2)
        g = rng.random((gh, gw)).astype(np.float32)
        out += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= 0.5; scale /= 2
    out /= tot
    return (out - out.min()) / (out.max() - out.min() + 1e-6)

def blur(img, s):
    return cv2.GaussianBlur(img, (0, 0), s)

def grain(img, amt, seed=1):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amt, img.shape[:2]).astype(np.float32)[..., None]
    out = img.copy(); out[..., :3] = np.clip(out[..., :3] + n, 0, 1); return out
