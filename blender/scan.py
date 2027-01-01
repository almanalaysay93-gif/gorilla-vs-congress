# scanned CC0 materials (Poly Haven) graded to the art bible -> site/assets/pbr/NAME_c (sRGB colour), _n (normal, OpenGL), _r (roughness, linear, grey)
import numpy as np, os; from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); I = H + '/out/scan/'; O = H + '/../site/assets/pbr/'; os.makedirs(O, exist_ok=True); N = 1024
L = lambda f, m='RGB': np.asarray(Image.open(f).convert(m).resize((N, N), Image.LANCZOS)).astype(np.float32) / 255
def out(n, c, nor, r, lo, hi, size=1024):
    a, b = np.percentile(r, [2, 98]); r = np.clip((r - a) / (b - a + 1e-5), 0, 1) * (hi - lo) + lo                 # map range: the scan's contrast, our limits
    for s, x, q, z in (('c', c, 86, size), ('n', nor, 90, size), ('r', np.repeat(r[..., None], 3, 2), 80, size // 2)): Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).resize((z, z), Image.LANCZOS).save(f'{O}{n}_{s}.webp', quality=q)
    print(n, 'rough', round(float(r.mean()), 2), 'kB', sum(os.path.getsize(f'{O}{n}_{s}.webp') for s in 'cnr') // 1024)
def grade(c, hexa, con=1.0, keep=.5):
    t = np.array([int(hexa[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255; l = c @ np.array([.3, .59, .11], np.float32); k = (l / l.mean()) ** con; hue = c / c.mean((0, 1)); return t * (k[..., None] * (1 - keep) + hue * keep)
def boost(n, k): v = n * 2 - 1; v[..., :2] *= k; v /= np.linalg.norm(v, axis=2, keepdims=True); return v / 2 + .5
def relief(h, k): gy, gx = np.gradient(h); v = np.dstack([-gx * k, gy * k, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True); return v / 2 + .5
def seamless(c):                                                                                                          # the scans already repeat
    return c
g = lambda n: (L(I + n + '_d.jpg'), L(I + n + '_n.jpg'), L(I + n + '_r.jpg', 'L'))
c, n, r = g('dark_wood'); out('narra', grade(c, '6a3a22', .85, .35), boost(n, 2.2), r, .24, .52)
c, n, r = g('american_walnut_veneer'); out('walnut', grade(c, '3b2217', 2.6, .1), boost(n, 2.5), r, .28, .56)
c, n, r = g('brown_leather'); out('leather', grade(c, '1d3a2b', 1.2, 0), boost(n, 1.8), r, .34, .66, 512)
c, n, r = g('dirty_carpet'); c = np.minimum(c, np.median(c, (0, 1)) * 1.7); out('carpet', grade(c, '3a4f3d', .8, 0), boost(n, 1.1), r, .9, 1, 512)
m = np.asarray(Image.open(H + '/out/marble.webp').convert('RGB').resize((N, N), Image.LANCZOS)).astype(np.float32) / 255; l = m @ np.array([.3, .59, .11], np.float32); mm = L(I + 'marble_01_r.jpg', 'L'); pore = np.clip(mm - np.median(mm), 0, 1)
s = N // 3; y, x = np.mgrid[:N, :N]; e = np.minimum(np.minimum(x % s, s - 1 - x % s), np.minimum(y % s, s - 1 - y % s)).astype(np.float32); joint = np.clip(e / 3, 0, 1)
out('marble', grade(m, 'a79c88', 1.25, .5), relief(joint * 1.4 - pore * 1.2, .8), .12 * (1 - l) + pore * .8 + (1 - joint) * .7, .1, .62)
c, n, r = g('rough_linen'); out('linen', np.ones((N, N, 3), np.float32), boost(n, 1.3), r, .7, .95, 512); os.remove(O + 'linen_c.webp')
# the light map again with deeper shade: the sheet has dark corners and pools of light
a = np.load(H + '/out/light.npy').astype(np.float32)[::-1]; lum = a.mean(2, keepdims=True); a = a * np.clip((lum / .9), .02, 9) ** .28; a = np.clip(a / 6, 0, 1) ** (1 / 2.2)
Image.fromarray((a * 255 + .5).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).resize((2048, 2048), Image.LANCZOS).save(H + '/../site/assets/light.webp', quality=88)
