# polished marble slabs with thin joints, seamless: 2.4 m, 3 x 3 slabs
import numpy as np; from PIL import Image
n = 768; rs = np.random.RandomState(5); fx, fy = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n); f = np.hypot(fx, fy); f[0, 0] = 1
def cloud(p, lo=1): a = np.fft.ifft2(np.fft.fft2(rs.randn(n, n)) * f ** -p * (f >= lo)).real; return (a - a.mean()) / a.std()
y, x = np.mgrid[:n, :n]; out = np.zeros((n, n, 3)); s = n // 3; base, warp, fine = cloud(2.0, 2), cloud(1.9, 2), cloud(1.1, 12)
for i in range(3):
    for j in range(3):
        k = (i * 197 + j * 311) % n; sl = np.s_[i * s:(i + 1) * s, j * s:(j + 1) * s]; b = np.roll(base, k, 0)[sl]; w = np.roll(warp, k * 2, 1)[sl]; v = np.exp(-np.abs(w + .25 * b) * 16) * .6 + np.exp(-np.abs(b - .8) * 22) * .35; c = .66 + .035 * b + .012 * fine[sl] + rs.uniform(-.025, .025); col = np.stack([c * 1.0, c * .955, c * .875], -1); out[sl] = col * (1 - v[..., None] * np.array([.34, .38, .44]))
g = np.minimum(np.minimum(x % s, s - 1 - x % s), np.minimum(y % s, s - 1 - y % s)); out *= np.where(g < 1, .45, 1)[..., None]
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save('out/marble.webp', quality=88)
