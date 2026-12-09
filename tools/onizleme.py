# Widget'in ana gorunumunun yaklasik bir onizlemesini cizer (Rainmeter disinda, sadece tanitim icin)
import sys
from PIL import Image, ImageDraw, ImageFont
F = '/mnt/project-files/ders-defteri/github-repo/rainmeter/DersDefteri/@Resources/Fonts/'
K = 2
OY = 70
def c(s, a=255): return tuple(int(x) for x in s.split(',')) + (a,)
P = dict(Ink='90,42,62', HeadInk='58,16,39', Pink='247,198,217', Pink2='229,143,177', Berry='185,85,127', Red='194,24,91',
         Mute='160,113,134', Line='246,220,231', Soft='255,241,246', Paper='255,250,252')
def font(name, pt): return ImageFont.truetype(F + name, round(pt * 1.333 * K))
nun = {700: 'Nunito-Bold.ttf', 800: 'Nunito-ExtraBold.ttf', 900: 'Nunito-Black.ttf'}
habits = [('Su iç (bardak)', '236,150,143', [0, 1, 1, 1, 1, 1, 0], 5, 9),
          ('Kitap oku', '84,178,232', [1, 1, 0, 1, 1, 1, 1], 4, 6),
          ('Spor yap', '96,196,150', [0, 1, 0, 1, 0, 1, 0], 1, 2),
          ('Erken uyu', '176,104,196', [1, 0, 0, 1, 1, 0, 0], 0, 3)]
n = len(habits); nd = sum(h[2][6] for h in habits)
foot = 118 + n * 56 + 6
PH = foot + 52
W, H = 420, OY + PH + 20
im = Image.new('RGBA', (W * K, H * K), c('252,238,244'))
d = ImageDraw.Draw(im)
def R(x0, y0, w, h, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([x0 * K, y0 * K, (x0 + w) * K, (y0 + h) * K], r * K, fill=fill, outline=outline, width=int(width * K))
def E(cx, cy, r, fill=None, outline=None, width=1):
    d.ellipse([(cx - r) * K, (cy - r) * K, (cx + r) * K, (cy + r) * K], fill=fill, outline=outline, width=int(width * K))
def T(x, y, s, f, col, anchor='lm'): d.text((x * K, y * K), s, font=f, fill=col, anchor=anchor)
ox = 10
# tabs
# mini icon + badge
ico = Image.open('/tmp/al/out/AliskanlikDefteri/@Resources/Images/aliskanlik.png').resize((56 * K, 60 * K), Image.LANCZOS)
im.alpha_composite(ico, ((ox + 338) * K, 4 * K))
E(ox + 390, 10, 9, fill=c(P['Red']), outline=c('255,255,255'), width=2)
T(ox + 390, 10, str(n - nd), font(nun[900], 8), c('255,255,255'), 'mm')
# frame
R(ox + 1.5, OY + 1.5, 397, PH - 3, 20, fill=c(P['Paper']), outline=c(P['Pink']), width=3)
R(ox + 1.5, OY + 1.5, 397, 58, 19, fill=c(P['Pink']))
d.rectangle([(ox + 1.5) * K, (OY + 30) * K, (ox + 398.5) * K, (OY + 60) * K], fill=c(P['Pink']))
for i in range(29): d.ellipse([(ox + 7 + i * 14 - 7) * K, (OY + 54) * K, (ox + 7 + i * 14 + 7) * K, (OY + 66) * K], fill=c(P['Pink']))
im.alpha_composite(ico.resize((28 * K, 30 * K), Image.LANCZOS), ((ox + 14) * K, (OY + 13) * K))
T(ox + 50, OY + 30, 'Alışkanlıklarım', ImageFont.truetype(F + 'CormorantGaramond-BoldItalic.ttf', round(19 * 1.333 * K)), c(P['HeadInk']))
for x, w, s in [(254, 66, 'Ayarlar'), (326, 62, 'Küçült')]:
    R(ox + x, OY + 16, w, 28, 14, fill=c('255,255,255', 140))
    T(ox + x + w / 2, OY + 30, s, font(nun[800], 9), c(P['HeadInk']), 'mm')
scr = ImageFont.truetype(F + 'CormorantGaramond-BoldItalic.ttf', round(15 * 1.333 * K))
def tabs(active):
    R(ox + 232, OY + 70, 154, 26, 13, fill=c(P['Soft']), outline=c(P['Pink']), width=1.5)
    R(ox + 234 + 75 * active, OY + 72, 75, 22, 11, fill=c(P['Pink2']))
    for i, t in enumerate(['Bugün', '21 gün']):
        T(ox + 271 + 76 * i, OY + 83, t, font(nun[900], 8.5), c('255,255,255') if i == active else c(P['Berry']), 'mm')
tabs(0)
T(ox + 16, OY + 86, '9 Aralık, Çarşamba', scr, c(P['Berry']))
DOTX = [70 + 20 * k for k in range(7)]
for k, s in enumerate(['Pe', 'Cu', 'Ct', 'Pz', 'Pt', 'Sa', 'Ça']):
    T(ox + DOTX[k], OY + 106, s, font(nun[800], 7), c(P['Berry'] if k == 6 else P['Mute']), 'mm')
T(ox + DOTX[6] + 16, OY + 106, 'son 7 gün', font(nun[700], 7), c(P['Mute']))
for r, (name, col, days, st, best) in enumerate(habits):
    y = OY + 118 + 56 * r
    dn = days[6]
    R(ox + 14, y, 372, 50, 16, fill=c(P['Soft'] if dn else '255,255,255'), outline=c(P['Line']), width=1.5)
    E(ox + 39, y + 25, 13, fill=c(col) if dn else None, outline=c(col), width=2.5)
    if r == 0:
        T(ox + 39, y + 25, '5', font(nun[900], 11), c(col), 'mm')
        T(ox + 212, y + 36, '5/8', font(nun[900], 8.5), c(P['Berry']))
        E(ox + 263, y + 25, 10, fill=c('255,255,255'), outline=c(col), width=1.5)
        d.line([((ox + 258.5) * K, (y + 25) * K), ((ox + 267.5) * K, (y + 25) * K)], fill=c(col), width=int(2.2 * K))
    if dn:
        d.line([((ox + 33) * K, (y + 25.5) * K), ((ox + 37.5) * K, (y + 30) * K), ((ox + 45) * K, (y + 20.5) * K)],
               fill=(255, 255, 255), width=3 * K, joint='curve')
    T(ox + 64, y + 16, name, font(nun[800], 10.5), c(P['Ink']))
    for k in range(7):
        cx, cy = ox + DOTX[k], y + 36
        E(cx, cy, 5.5, fill=c(col) if days[k] else c('255,255,255'), outline=c(col), width=1.5)
        if k == 6: E(cx, cy, 8.5, outline=c(P['Pink2']), width=1)
    fc = c('255,150,90') if st else c(P['Line'])
    fx, fy = ox + 296, y + 9
    def bez(p0, p1, p2, p3):
        return [(((1-t)**3*p0[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*p3[0]), ((1-t)**3*p0[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*p3[1])) for t in [i/30 for i in range(31)]]
    # same path as the skin: 8,0 | CurveTo 8,20,17,9,17,16 | CurveTo 8,0,-1,16,-1,9
    pts = [((fx + x) * K, (fy + y) * K) for x, y in bez((8, 0), (17, 9), (17, 16), (8, 20)) + bez((8, 20), (-1, 16), (-1, 9), (8, 0))]
    d.polygon(pts, fill=fc)
    E(fx + 8, fy + 14.5, 3.5, fill=c('255,214,102') if st else c(P['Line']))
    T(ox + 318, y + 19, str(st), font(nun[900], 14), c(P['HeadInk']))
    T(ox + 296, y + 38, 'gün seri', font(nun[700], 7.5), c(P['Mute']))
fy = OY + foot
T(ox + 18, fy + 8, f'Bugün {nd}/{n} tamam', font(nun[900], 9), c(P['Berry']))
T(ox + 384, fy + 8, 'Güzel gidiyorsun!', ImageFont.truetype(F + 'CormorantGaramond-BoldItalic.ttf', round(13 * 1.333 * K)), c(P['Berry']), 'rm')
R(ox + 14, fy + 22, 372, 12, 6, fill=c(P['Soft']), outline=c(P['Pink']), width=1)
R(ox + 14, fy + 22, int(372 * nd / n), 12, 6, fill=c(P['Pink2']))
main = im

# ---------- 21-day page ----------
chs = [('Sigarasız gün', '96,196,150', 9, {1, 2, 3, 5, 6, 7, 8, 9}, '7 Ara başladı' if False else '1 Ara başladı'),
       ('Kitap: 20 sayfa', '176,104,196', 4, {1, 2, 4}, '6 Ara başladı')]
nc = len(chs)
PH = 120 + 128 * nc + 40 + 16
H2 = OY + PH + 20
im = Image.new('RGBA', (W * K, H2 * K), c('252,238,244'))
d = ImageDraw.Draw(im)
im.alpha_composite(ico, ((ox + 338) * K, 4 * K))
E(ox + 390, 10, 9, fill=c(P['Red']), outline=c('255,255,255'), width=2)
T(ox + 390, 10, '2', font(nun[900], 8), c('255,255,255'), 'mm')
R(ox + 1.5, OY + 1.5, 397, PH - 3, 20, fill=c(P['Paper']), outline=c(P['Pink']), width=3)
R(ox + 1.5, OY + 1.5, 397, 58, 19, fill=c(P['Pink']))
d.rectangle([(ox + 1.5) * K, (OY + 30) * K, (ox + 398.5) * K, (OY + 60) * K], fill=c(P['Pink']))
for i in range(29): d.ellipse([(ox + 7 + i * 14 - 7) * K, (OY + 54) * K, (ox + 7 + i * 14 + 7) * K, (OY + 66) * K], fill=c(P['Pink']))
im.alpha_composite(ico.resize((28 * K, 30 * K), Image.LANCZOS), ((ox + 14) * K, (OY + 13) * K))
T(ox + 50, OY + 30, 'Alışkanlıklarım', ImageFont.truetype(F + 'CormorantGaramond-BoldItalic.ttf', round(19 * 1.333 * K)), c(P['HeadInk']))
for x, w, s_ in [(254, 66, 'Ayarlar'), (326, 62, 'Küçült')]:
    R(ox + x, OY + 16, w, 28, 14, fill=c('255,255,255', 140))
    T(ox + x + w / 2, OY + 30, s_, font(nun[800], 9), c(P['HeadInk']), 'mm')
T(ox + 16, OY + 86, '21 gün kuralı', scr, c(P['Berry']))
tabs(1)
T(ox + 18, OY + 108, 'Her nokta bir gün. Yaptığın günün noktasına dokun, 21 günü doldur!', font(nun[700], 8), c(P['Mute']))
for ci, (name, col, ti, done_, start) in enumerate(chs):
    y0 = OY + 120 + 128 * ci
    R(ox + 14, y0, 372, 120, 16, fill=c('255,255,255'), outline=c(P['Line']), width=1.5)
    R(ox + 14, y0 + 14, 5, 92, 2.5, fill=c(col))
    T(ox + 28, y0 + 16, name, font(nun[800], 10.5), c(P['Ink']))
    T(ox + 326, y0 + 16, start, font(nun[700], 7.5), c(P['Mute']), 'rm')
    for xx, tt in [(344, '‹'), (370, '›')]:
        E(ox + xx, y0 + 16, 9.5, fill=c(P['Soft']), outline=c(P['Pink']), width=1)
        T(ox + xx, y0 + 15, tt, font(nun[900], 11), c(P['Berry']), 'mm')
    for dd in range(1, 22):
        row, cl = divmod(dd - 1, 7)
        cx, cy = ox + 40 + 28 * cl, y0 + 42 + 26 * row
        if dd in done_: E(cx, cy, 10.5, fill=c(col), outline=c(col), width=1.5); tc = c('255,255,255')
        elif dd == ti: E(cx, cy, 10.5, fill=c('255,255,255'), outline=c(P['Berry']), width=2.5); tc = c(P['Berry'])
        elif dd < ti: E(cx, cy, 10.5, fill=c(P['Line']), outline=c(P['Line']), width=1.5); tc = c(P['Mute'])
        else: E(cx, cy, 10.5, outline=c(P['Line']), width=1.5); tc = c(P['Mute'], 130)
        T(cx, cy, str(dd), font(nun[900], 7.5), tc, 'mm')
    n_ = len(done_)
    run = 0; x_ = ti if ti in done_ else ti - 1
    while x_ in done_: run += 1; x_ -= 1
    T(ox + 306, y0 + 50, f'{n_}/21', font(nun[900], 18), c(P['HeadInk']), 'mm')
    T(ox + 306, y0 + 70, 'gün tamam', font(nun[700], 7.5), c(P['Mute']), 'mm')
    T(ox + 306, y0 + 88, f'{run} gündür üst üste' if run >= 2 else f'Bugün {ti}. gün', font(nun[900], 8), c(P['Berry']), 'mm')
    T(ox + 268, y0 + 107, 'baştan başla', font(nun[800], 7.5), c(P['Mute']), 'mm')
    T(ox + 352, y0 + 107, 'sil', font(nun[800], 7.5), c(P['Red']), 'mm')
y0 = OY + 120 + 128 * nc
R(ox + 14, y0, 372, 40, 16, fill=c(P['Soft']), outline=c(P['Pink2']), width=1.5)
T(ox + 200, y0 + 20, '+ 21 günlük yeni hedef başlat (ör. Sigarasız gün)', font(nun[800], 9), c(P['Berry']), 'mm')
both = Image.new('RGB', (W * 2 * K, max(H, H2) * K), c('252,238,244')[:3])
both.paste(main.convert('RGB'), (0, 0)); both.paste(im.convert('RGB'), (W * K, 0))
both.save(sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/aliskanlik/onizleme.png')
print('ok')
