# light.npy and the tiles -> webp
import numpy as np, glob, os; from PIL import Image, ImageFilter
O = '../site/assets/'; a = np.load('out/light.npy').astype(np.float32)[::-1]; a = np.clip(a / 6, 0, 1) ** (1 / 2.2)
im = Image.fromarray((a * 255 + .5).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).resize((2048, 2048), Image.LANCZOS); im.save(O + 'light.webp', quality=86)
for f in glob.glob('out/tile_*.png'):
    n = os.path.basename(f)[5:-4]
    if n in ('opal', 'voteaye', 'votenay', 'graphite', 'brushedbrass'): continue
    Image.open(f).convert('RGB').resize((512, 512), Image.LANCZOS).save(O + n + '.webp', quality=85)
print({os.path.basename(f): os.path.getsize(f) // 1024 for f in glob.glob(O + '*.webp')})
