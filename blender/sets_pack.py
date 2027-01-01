# baked pictures and skies of the sets -> site/assets/sets (webp: value / 4, gamma 2.2).   python sets_pack.py [NAME ...]
import numpy as np, os, sys, re, shutil; from PIL import Image, ImageFilter; from concurrent.futures import ThreadPoolExecutor
O = '../site/assets/sets/'; os.makedirs(O, exist_ok=True); K = 4.; N = sys.argv[1:] or ['flood', 'zoo', 'street', 'morning', 'mrt']; src = open('sets.py', encoding='utf8').read()
def go(n):
    a = np.load(f'out/sets/{n}.npy').astype(np.float32)[::-1]; w = (a.sum(2) > 0).astype(np.float32); L = [(a, w)]                       # empty places take the colour of their neighbours, so that small versions of the picture have no dark seams
    while L[-1][1].shape[0] > 1: p, q = L[-1]; h = q.shape[0] // 2; s = lambda x: x.reshape(h, 2, h, 2, -1).sum((1, 3)); q2 = s(q[..., None])[..., 0]; L.append((s(p * q[..., None]) / np.maximum(q2, 1e-6)[..., None], np.minimum(q2, 1)))
    f = L[-1][0]
    for p, q in L[-2::-1]: f = np.where(q[..., None] > 0, p, f.repeat(2, 0).repeat(2, 1))
    a = f; im = Image.fromarray((np.clip(a / K, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)); m = im.filter(ImageFilter.MedianFilter(3)); x, y = np.asarray(im).astype(np.int16), np.asarray(m).astype(np.int16); im = Image.fromarray(np.where((abs(x - y).max(2, keepdims=True) > 26) & (x.sum(2, keepdims=True) > y.sum(2, keepdims=True)), y, x).astype(np.uint8))      # single bright sparks out
    im.save(f'{O}{n}.webp', quality=90, method=5); im.resize((2048, 2048), Image.LANCZOS).save(f'{O}{n}_s.webp', quality=90, method=5); shutil.copy(f'out/sets/{n}.bin', f'{O}{n}.bin'); return n, [os.path.getsize(f'{O}{n}{e}') // 1024 for e in ('.webp', '_s.webp', '.bin')]
def hdr(f):
    """Radiance picture, run length coded"""
    b = open(f, 'rb').read(); i = b.index(b'\n\n') + 2; j = b.index(b'\n', i); h, w = [int(x) for x in re.findall(rb'\d+', b[i:j])]; p = j + 1; out = np.empty((h, 4, w), np.uint8)
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0
            while x < w:
                n = b[p]; p += 1
                if n > 128: out[y, c, x:x + n - 128] = b[p]; p += 1; x += n - 128
                else: out[y, c, x:x + n] = np.frombuffer(b, np.uint8, n, p); p += n; x += n
    o = out.transpose(0, 2, 1).astype(np.float32); return o[..., :3] * np.exp2(o[..., 3:] - 136)
SKY = {'flood': 'overcast', 'zoo': 'moon', 'street': 'sunset', 'morning': 'day', 'mrt': 'dusk'}
def sky(n):
    q = re.search(rf"if NAME == '{n}':\n    SKY, SKYK, TURN = '(\w+)', ([\d.]+)", src); a = hdr(f'out/ph/{q[1]}.hdr')[:512] * float(q[2]); Image.fromarray((np.clip(a / K, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)).save(f'{O}sky_{SKY[n]}.webp', quality=86, method=5); return 'sky', n, a.mean((0, 1)).round(2)
with ThreadPoolExecutor(3) as x: [print(*r) for r in [*x.map(go, N), *x.map(sky, N)]]
Image.open('out/signs/flag.png').resize((512, 342)).save(O + 'flag.webp', quality=88)
