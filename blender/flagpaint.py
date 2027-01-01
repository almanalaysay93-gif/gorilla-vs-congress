# flag of the fictional Republika ng Saging: bottle green field, ivory band with two gold bananas at the pole, gold hem. Replaces the whole cloth part of the picture.
import sys; from PIL import Image, ImageDraw, ImageFilter
src, out = sys.argv[1:3]; im = Image.open(src).convert('RGB'); S = 3; w, h = 1024, 682; f = Image.new('RGB', (w * S, h * S), '#17432f'); d = ImageDraw.Draw(f); g, iv = '#d9a032', '#ece0c2'
d.rectangle((560 * S, 0, 1024 * S, h * S), fill=iv); d.rectangle((540 * S, 0, 562 * S, h * S), fill=g)
for k in (150, 250): d.rectangle((k * S, 0, (k + 26) * S, h * S), fill=g)
def banana(cx, cy, r, flip):
    m = Image.new('L', f.size, 0); q = ImageDraw.Draw(m); q.ellipse([(cx - r) * S, (cy - r * 1.3) * S, (cx + r) * S, (cy + r * 1.3) * S], fill=255); o = r * .55 * flip; q.ellipse([(cx - r * 1.02 + o) * S, (cy - r * 1.42) * S, (cx + r * 1.02 + o) * S, (cy + r * 1.42) * S], fill=0); f.paste(g, mask=m)
banana(770, 341, 130, 1); banana(815, 341, 130, -1); d.ellipse([760 * S, 312 * S, 826 * S, 370 * S], fill='#17432f')
for b in ((0, 0, w, 16), (0, h - 16, w, h), (0, 0, 16, h)): d.rectangle([x * S for x in b], fill=g)
im.paste(f.resize((w, h), Image.LANCZOS), (0, 342)); d = ImageDraw.Draw(im); d.polygon([(985, 342), (1024, 285), (1024, 342)], fill='#3a2c1c'); im.save(out)
