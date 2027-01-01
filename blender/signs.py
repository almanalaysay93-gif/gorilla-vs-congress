# painted signs, tarpaulins and posters of the cut scene sets -> out/signs/*.png.   python signs.py
import random; from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = 'C:/Windows/Fonts/'; f = lambda s, n='impact': ImageFont.truetype(F + n + '.ttf', s); random.seed(4)
def fit(d, t, box, col, n='impact', stroke=0, sc='#000'):
    n = 'arialbd' if '₱' in t else n; x0, y0, x1, y1 = box; s = int((y1 - y0) * 1.1)
    while s > 8 and (d.textlength(t, font=f(s, n)) > x1 - x0): s -= 2
    d.text(((x0 + x1) / 2, (y0 + y1) / 2), t, font=f(s, n), fill=col, anchor='mm', stroke_width=stroke, stroke_fill=sc)
def worn(im, k=.5):
    w, h = im.size; n = Image.effect_noise((w // 6, h // 6), 90).resize((w, h)).filter(ImageFilter.GaussianBlur(3)); m = n.point(lambda v: int(max(0, v - 150) * 1.6 * k)); im.paste(Image.new('RGB', im.size, '#8a7f6c'), mask=m); return im
def sign(name, w, h, bg, lines, frame=None, wear=.4, extra=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    if extra: extra(d, w, h)
    for t, y0, y1, c, *o in lines: fit(d, t, (w * .05, h * y0, w * .95, h * y1), c, *o)
    if frame: d.rectangle((0, 0, w - 1, h - 1), outline=frame, width=max(4, h // 40))
    worn(im, wear).save(f'out/signs/{name}.png')
bars = lambda c, a, b: lambda d, w, h: d.rectangle((0, h * a, w, h * b), fill=c)
sign('flood', 1024, 620, '#ece7d8', [('FLOOD CONTROL PROJECT', .05, .25, '#fff'), ('₱500,000,000', .31, .6, '#14110c'), ('100% COMPLETED', .63, .84, '#b3261e'), ('Salamat sa inyong buwis! DPWS Saging District 1', .87, .97, '#333', 'arialbd')], '#0c5b3d', .25, bars('#0c5b3d', 0, .28))
sign('store', 1400, 260, '#c8281e', [("ALING NENA SARI-SARI STORE", .1, .68, '#ffe14d', 'impact', 4, '#5c0d08'), ('BIGAS  •  ITLOG  •  LOAD  •  YELO', .72, .95, '#fff', 'arialbd')], '#ffe14d')
sign('vulca', 700, 260, '#f2efe4', [('VULCANIZING', .08, .6, '#b3261e'), ('24 HRS  OPEN', .64, .94, '#1d3a8a')], None, .9)
sign('lugaw', 700, 300, '#ffd22e', [('LUGAWAN NI ATE', .08, .5, '#b3261e'), ('LUGAW ₱20  MAY ITLOG ₱35', .56, .9, '#222', 'arialbd')], '#b3261e')
sign('tubig', 600, 300, '#1f74c4', [('PURIFIED WATER', .1, .5, '#fff'), ('₱30 PER GALON', .56, .9, '#ffe14d')])
sign('pawn', 900, 260, '#0d3b66', [('SANGLAAN NG BAYAN', .1, .64, '#ffd22e'), ('PAWNSHOP  •  PADALA', .68, .94, '#fff', 'arialbd')], '#ffd22e', .2)
sign('bakery', 900, 260, '#7a3b12', [('PANADERIA', .08, .64, '#fff1cf'), ('HOT PANDESAL', .66, .94, '#ffd22e', 'arialbd')], '#fff1cf', .3)
sign('tarp1', 1000, 640, '#17432f', [('HAPPY FIESTA!', .06, .34, '#ffd22e', 'impact', 4), ('Pagbati mula kay', .4, .5, '#fff', 'arialbd'), ('CONG. DOBLE-KARA', .52, .76, '#fff', 'impact', 4), ('at ng kanyang asawa, anak, kapatid at pinsan', .82, .93, '#ffe9a8', 'arial')], '#ffd22e', .15)
sign('tarp2', 640, 900, '#a3271a', [('IBOTO MULI', .05, .2, '#fff'), ('KUYA', .6, .76, '#ffd22e', 'impact', 4), ('SUBOK SA PANGAKO', .8, .92, '#fff', 'arialbd')], '#ffd22e', .2, lambda d, w, h: (d.ellipse((w * .3, h * .22, w * .7, h * .5), fill='#c98e62'), d.pieslice((w * .28, h * .2, w * .72, h * .46), 180, 360, fill='#17100b'), d.rectangle((w * .18, h * .49, w * .82, h * .6), fill='#f1e6cb')))
sign('bawal', 600, 220, '#e9e4d6', [('BAWAL UMIHI DITO', .1, .9, '#b3261e')], None, 1)
sign('kongreso', 2400, 190, '#cfc2a4', [('KONGRESO NG REPUBLIKA NG SAGING', .1, .9, '#6b4a17')], None, .1)
sign('adjourned', 560, 1500, '#17432f', [('SESSION', .1, .22, '#ffe2a0'), ('ADJOURNED', .24, .35, '#ffe2a0'), ('BAYAN', .55, .68, '#fff'), ('NAMAN!', .7, .83, '#fff')], '#d9a032', .05)
sign('zoo', 900, 560, '#2d4a2c', [('GREG', .05, .36, '#ffe2a0'), ('SILVERBACK GORILLA', .38, .54, '#fff'), ('Kumakain ng saging.', .58, .7, '#dfe8d0', 'arial'), ('HUWAG PAKAININ NG PANGAKO', .74, .92, '#ffd22e')], '#c9a45c', .5)
sign('mrt', 1600, 260, '#163f86', [('SAGING AVENUE STATION', .08, .6, '#fff', 'arialbd'), ('PILA: 2 KM     SUSUNOD NA TREN: BAKA MAMAYA', .66, .92, '#ffd22e', 'arialbd')], None, .05)
sign('line', 900, 200, '#ffd22e', [('STAND BEHIND THE YELLOW LINE', .15, .85, '#14110c', 'arialbd')], None, .3)
sign('ad1', 1100, 640, '#f0c030', [('PAGOD KA NA BA?', .08, .36, '#14110c'), ('MAG-OVERTIME KA PA!', .42, .64, '#b3261e'), ('Sipag Energy Drink', .74, .9, '#14110c', 'arialbd')], None, .05)
sign('ad2', 1100, 640, '#245c8c', [('CONDO 45 MINS FROM MRT', .1, .36, '#fff'), ('₱8,900,000 lang!', .42, .7, '#ffe14d'), ('18 SQM   •   STUDIO   •   MAY BINTANA', .78, .9, '#fff', 'arialbd')], None, .05)
sign('fare', 620, 800, '#f4f1e8', [('FARE MATRIX', .03, .15, '#163f86')] + [(f'{a}   ₱{b}', .2 + i * .12, .29 + i * .12, '#222', 'arialbd') for i, (a, b) in enumerate((('SAGING AVE', 13), ('LATUNDAN', 16), ('LAKATAN', 20), ('SABA', 24), ('TURON', 28), ('BANANA Q', 32)))], '#163f86', .1)
im = Image.open('out/flagtex.png').convert('RGB').crop((0, 342, 1024, 1024)).transpose(Image.ROTATE_180); im.save('out/signs/flag.png')
# sari-sari shelves, mural of a jungle, train inside
im = Image.new('RGB', (1000, 500), '#1c130c'); d = ImageDraw.Draw(im)
for r in range(5):
    y = 90 + r * 98; x = 4; d.rectangle((0, y, 1000, y + 8), fill='#5a3b20')
    while x < 990: w = random.randint(14, 40); h = random.randint(34, 78); c = random.choice(['#d8402b', '#f2b21a', '#2f6fb5', '#f2f2ee', '#3f8f4f', '#e77fa8', '#7a4fa0', '#e8772e']); d.rectangle((x, y - h, x + w, y), fill=c); d.rectangle((x + 3, y - h * .7, x + w - 3, y - h * .4), fill='#fff6d8'); x += w + random.randint(2, 7)
im.save('out/signs/shelf.png')
im = Image.new('RGB', (1600, 640), '#35503f'); d = ImageDraw.Draw(im)
for i in range(900):
    x, y = random.randint(-40, 1640), random.randint(0, 680); l = random.randint(40, 190); k = y / 640; c = tuple(int(a * (.55 + .5 * random.random())) for a in (40 + 30 * k, 92 - 20 * k, 50)); a = random.uniform(-.9, .9); import math; X, Y = x + math.sin(a) * l, y - math.cos(a) * l; n = l * .13; d.polygon([(x, y), ((x + X) / 2 + n, (y + Y) / 2), (X, Y), ((x + X) / 2 - n, (y + Y) / 2)], fill=c)
worn(im.filter(ImageFilter.GaussianBlur(1)), .9).save('out/signs/mural.png')
