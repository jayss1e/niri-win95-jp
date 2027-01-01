"""PC-98 style pixel art scenes: few colours and ordered dithering. All drawings are original."""
import glob, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
LETRA = next(iter(glob.glob('/usr/share/fonts/**/DotGothic16*.ttf', recursive=True) + glob.glob(os.path.expanduser('~/.local/share/fonts/**/DotGothic16*.ttf'), recursive=True)), None)
NOTO = next(iter(glob.glob('/usr/share/fonts/**/NotoSansCJK-Bold.ttc', recursive=True)), None)

def degradado(W, H, cols, t):
    """Mezcla los colores con trama de puntos. t: 0 a 1 por pixel."""
    y, x = np.mgrid[0:H, 0:W]; P = np.array([hx(c) for c in cols], np.uint8)
    v = np.clip(t, 0, .9999) * (len(cols) - 1); i = v.astype(int)
    return P[np.minimum(i + ((v - i) > B[y % 4, x % 4]), len(cols) - 1)]

def atardecer(W, H):
    r = random.Random(1985); y, x = np.mgrid[0:H, 0:W]; hor = 172; cx = W // 2
    a = degradado(W, H, ['#07070f', '#0f0d22', '#211438', '#43194c', '#7a2358', '#c23f5c'], (y / hor) ** 1.25)
    for _ in range(W // 4):
        a[int(r.random() ** 1.6 * hor * .75), r.randrange(W)] = hx(r.choice(['#5f7d9d', '#9db0d0', '#f1e8cb']))
    R = 72; cy = hor - 38; d = np.hypot(x - cx, y - cy); q = (y - cy + R) / (2 * R)
    halo = (d < R * 1.35) & (d >= R) & ((1 - (d - R) / (R * .35)) * .5 > B[y % 4, x % 4]); a[halo] = hx('#a83258')
    sol = degradado(W, H, ['#fff0a0', '#f7dc5a', '#ffb52e', '#ff7d4a', '#ff4f86'], q)
    ran = (q > .42) & (((y - cy) % 9) < (q - .42) * 11); m = (d < R) & ~ran; a[m] = sol[m]
    # dos cordilleras de alambre, bajas al centro para que se vea el sol
    for tono, linea, alto, paso, sem in (('#1a1030', '#7a4fb0', 58, 30, 3), ('#0c0a1a', '#5fd6e6', 40, 22, 8)):
        rr = random.Random(sem); px, k = [], -paso
        while k < W + 2 * paso:
            lejos = min(1, abs(k - cx) / (W * .34)); px.append((k, (rr.uniform(.55, 1) if len(px) % 2 else rr.uniform(.05, .25)) * alto * lejos)); k += rr.randint(paso // 2, paso)
        im = Image.fromarray(a); dr = ImageDraw.Draw(im); pts = [(p, hor - h) for p, h in px]
        dr.polygon([(-paso, hor)] + pts + [(W + paso * 2, hor)], fill=hx(tono))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): dr.line((x0, y0, x1, y1), fill=hx(linea))
        for (x0, y0), (x1, y1) in zip(pts, pts[2:]):
            dr.line((x0, y0, (x0 + x1) / 2, hor), fill=tuple(int(u * .45 + v * .55) for u, v in zip(hx(linea), hx(tono))))
        a = np.array(im)
    im = Image.fromarray(a); dr = ImageDraw.Draw(im); dr.rectangle((0, hor, W, H), fill=hx('#0a0616'))
    a = np.array(im); p = (y - hor) / (H - hor); refl = (y > hor) & (np.abs(x - cx) < 52 - 20 * p) & (B[y % 4, x % 4] > .45 + .6 * p); a[refl] = hx('#5a1c48')
    im = Image.fromarray(a); dr = ImageDraw.Draw(im); L = hx('#e0409a')
    for i in range(-60, 61): dr.line((cx + i * 13, hor, cx + i * 105, H + 30), fill=L)
    z = 1.0
    while z < 26: dr.line((0, hor + (H - hor) / z, W, hor + (H - hor) / z), fill=L); z *= 1.24
    dr.line((0, hor, W, hor), fill=hx('#ffc0dc'))
    return im

class L:
    """Lienzo de pixeles."""
    def __init__(s, W, H, cols, t=None):
        s.W, s.H = W, H; s.y, s.x = np.mgrid[0:H, 0:W]; s.im = Image.fromarray(degradado(W, H, cols, s.y / H if t is None else t(s.x, s.y))); s.d = ImageDraw.Draw(s.im)
    def r(s, x, y, w, h, c):
        if w > 0 and h > 0: s.d.rectangle((int(x), int(y), int(x + w) - 1, int(y + h) - 1), fill=hx(c))
    def l(s, x0, y0, x1, y1, c, w=1): s.d.line((x0, y0, x1, y1), fill=hx(c), width=w)
    def p(s, pts, c): s.d.polygon([(int(a), int(b)) for a, b in pts], fill=hx(c))
    def e(s, x, y, rx, ry, c): s.d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=hx(c))
    def np(s): return np.array(s.im)
    def de(s, a): s.im = Image.fromarray(a.astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def g(s, x, y, w, h, cols, eje='y'):
        """Rectángulo con degradado tramado."""
        x, y, w, h = map(int, (x, y, w, h)); yy, xx = np.mgrid[0:h, 0:w]; s.im.paste(Image.fromarray(degradado(w, h, cols, (yy / h if eje == 'y' else xx / w))), (x, y))
    def luz(s, x, y, rx, ry, c, f=.6):
        """Resplandor de puntos alrededor de una luz."""
        a = s.np(); d = np.hypot((s.x - x) / rx, (s.y - y) / ry); m = (d < 1) & ((1 - d) * f > B[s.y % 4, s.x % 4]); a[m] = (a[m] * .45 + np.array(hx(c)) * .55); s.de(a)
    def t(s, txt, x, y, c, n=16, vert=False, sombra=None):
        f = ImageFont.truetype(LETRA, n) if LETRA and n % 16 == 0 else ImageFont.truetype(NOTO, n, index=0)
        for i, ch in enumerate(txt):
            X, Y = (x, y + i * (n + 1)) if vert else (x + sum(int(f.getlength(q)) for q in txt[:i]), y)
            b = Image.new('1', (n + 4, n * 2)); ImageDraw.Draw(b).text((0, n * 1.3), ch, fill=1, font=f, anchor='ls')
            q = b.getbbox(); 
            if not q: continue
            if sombra: s.im.paste(hx(sombra), (int(X) + 1, int(Y) + 1 - int(n * .42)), b)
            s.im.paste(hx(c), (int(X), int(Y) - int(n * .42)), b)
        s.d = ImageDraw.Draw(s.im)
def cables(z, xs, ys, c='#0a0812'):
    for k in range(len(ys)):
        for x0, x1 in zip(xs, xs[1:]):
            pts = [(x0 + (x1 - x0) * t, ys[k] + math.sin(math.pi * t) * (7 + k * 2)) for t in np.linspace(0, 1, 24)]; z.d.line(pts, fill=hx(c))
def poste(z, x, y0, y1, c='#0a0812', tr=True):
    z.r(x, y0, 4, y1 - y0, c); z.r(x - 13, y0 + 7, 30, 2, c); z.r(x - 9, y0 + 17, 22, 2, c)
    for k in (-12, -5, 6, 13): z.r(x + k, y0 + 4, 2, 3, c)
    if tr: z.r(x + 5, y0 + 24, 7, 13, c)
def maquina(z, x, y, cuerpo='#d83a4a'):
    """Máquina expendedora."""
    z.r(x, y, 25, 47, '#0a0812'); z.r(x + 1, y + 1, 23, 45, cuerpo); z.r(x + 3, y + 4, 19, 22, '#f4fbff'); col = ['#d83a4a', '#3f8fe0', '#5fc14b', '#f7b538', '#8a5fd0', '#e8f0f0']
    for f in range(3):
        for k in range(5): z.r(x + 4 + k * 3.6, y + 6 + f * 7, 2, 4, col[(k * 2 + f) % 6]); 
        z.r(x + 3, y + 11 + f * 7, 19, 1, '#8fa6b8')
    z.r(x + 4, y + 37, 13, 5, '#0a0812'); z.r(x + 19, y + 29, 3, 6, '#f1e8cb'); z.r(x + 19, y + 37, 3, 2, '#f7d038')

def tokio(W, H):
    r = random.Random(1989); s0 = 206; z = L(W, H, ['#07061a', '#120c30', '#2a1450', '#5a1e6a', '#a02c70'], lambda x, y: y / s0)
    for x in range(0, W, 1):
        pass
    k = 0
    while k < W: # ciudad lejana
        w, h = r.randint(14, 34), r.randint(60, 128); z.r(k, s0 - h, w, h, r.choice(['#1b1040', '#22124a']))
        for a in range(k + 2, k + w - 2, 4):
            for b in range(s0 - h + 4, s0 - 20, 5):
                if r.random() < .33: z.r(a, b, 2, 2, r.choice(['#f7b538', '#c86a9a', '#5fb8e0', '#6a4a90']))
        if r.random() < .3: z.l(k + w // 2, s0 - h - 12, k + w // 2, s0 - h, '#22124a'); z.r(k + w // 2, s0 - h - 13, 1, 1, '#ff4a5a')
        k += w
    # torre al centro
    tx = W // 2 + 14
    z.p([(tx, 34), (tx + 3, 34), (tx + 7, 96), (tx + 22, s0), (tx + 14, s0), (tx + 3, 122), (tx, 122), (tx - 11, s0), (tx - 19, s0), (tx - 4, 96)], '#e8483f'); z.r(tx - 6, 94, 15, 6, '#ffd8a0'); z.r(tx - 10, 134, 23, 5, '#ffd8a0')
    for q in range(46, s0, 8): z.r(tx - 20, q, 44, 1, '#22124a') if q > 104 else z.r(tx - 3, q, 9, 1, '#ffb08a')
    z.luz(tx + 1, 96, 80, 80, '#ff6a50', .55)
    LET = ['酒場', '電気', 'ラーメン', 'カラオケ', '喫茶店', '薬', '寿司', 'ゲーム', 'パチンコ', '本', '居酒屋', 'レコード', 'ホテル', '写真']; r.shuffle(LET)
    NEO = [('#ff3f7f', '#ffd0e4'), ('#2fd8e8', '#e0ffff'), ('#ffb52e', '#fff4c0'), ('#5fe07a', '#e8ffe8'), ('#b060ff', '#f0dcff'), ('#ff5a3c', '#ffe0c0')]
    li = 0; pend = []
    for lado in (0, 1): # dos hileras de edificios que se achican hacia el centro
        x = 0; n = 0; gr = [(74, 6), (62, 26), (50, 52), (38, 78), (26, 100)] if W > 500 else [(62, 8), (48, 40), (34, 76), (22, 100)]
        for w, y0 in gr:
            X = x if lado == 0 else W - x - w; tono = ['#100a24', '#160e30', '#1c123a', '#221644', '#281a4c'][n]; z.r(X, y0, w, s0 - y0, tono); z.r(X, y0, w, 2, '#3a2a68'); z.r(X + (w - 1 if lado == 0 else 0), y0, 1, s0 - y0, '#4a3478')
            for b in range(y0 + 10, s0 - 48, 13):
                for a in range(int(X) + 6, int(X + w) - 9, 11):
                    q = r.random(); z.r(a, b, 7, 8, '#ffcf70' if q < .22 else '#f08a50' if q < .3 else '#7fb8d8' if q < .36 else '#0a0718')
                    if q < .3: z.r(a + 3, b, 1, 8, '#8a5030'); 
            if r.random() < .8: z.r(X + 8, y0 - 6, 10, 6, tono); z.r(X + w - 14, y0 - 10, 3, 10, tono)
            t, (c, cl) = LET[li % len(LET)], NEO[li % 6]; li += 1; tam = 16 if n < 2 else 12; an = tam + 6; al = len(t) * (tam + 1) + 7
            sx = X + w - 7 if lado == 0 else X + 7 - an; sy = min(y0 + 14, s0 - 60 - al); sy = max(4, sy)
            pend.append((sx, sy, an, al, c, cl, t, tam))
            if 0: z.r(sx - 1, sy - 1, an + 2, al + 2, '#07061a'); z.r(sx, sy, an, al, c); z.r(sx + 2, sy + 2, an - 4, al - 4, '#1a0a28'); z.t(t, sx + 3, sy + 4, cl, tam, True)
            # local de abajo
            z.r(X, s0 - 44, w, 44, '#0c0818'); c2, cl2 = NEO[(li + 2) % 6]; z.r(X + 2, s0 - 46, w - 4, 10, c2)
            if w > 44: z.t(['ラーメン', '営業中', '大安売', 'ようこそ'][(n + lado * 2) % 4], X + 6, s0 - 46, '#fffbe8', 10)
            z.g(X + 4, s0 - 34, w - 8, 34, ['#fff0b0', '#ffc860', '#e08a40']); z.r(X + w // 2, s0 - 34, 1, 34, '#7a4028'); z.r(X + 4, s0 - 12, w - 8, 1, '#7a4028')
            for q in range(int(X) + 5, int(X + w) - 8, 9): z.r(q, s0 - 34, 8, 9, ['#28408a', '#8a2436'][(n + lado) % 2]); z.r(q + 3, s0 - 31, 2, 3, '#f1e8cb')
            for q in (X + 1, X + w - 9):
                if n < 3: z.e(q + 4, s0 - 27, 4, 6, '#e8382f'); z.r(q + 2, s0 - 34, 5, 1, '#0a0812'); z.r(q + 2, s0 - 21, 5, 1, '#0a0812'); z.r(q + 3, s0 - 30, 1, 6, '#ff9a70')
            x += w; n += 1
    for sx, sy, an, al, c, cl, t, tam in pend: z.luz(sx + an / 2, sy + al / 2, an * 1.9, al * .85, c, .7)
    for sx, sy, an, al, c, cl, t, tam in pend: z.r(sx - 1, sy - 1, an + 2, al + 2, '#07061a'); z.r(sx, sy, an, al, c); z.r(sx + 2, sy + 2, an - 4, al - 4, '#1a0a28'); z.t(t, sx + 3, sy + 4, cl, tam, True)
    maquina(z, (74 + 62 + 6 if W > 500 else 62 + 50), s0 - 44)
    poste(z, W - (150 if W > 500 else 118), 60, s0); cables(z, [-60, W * .32, W - (148 if W > 500 else 116), W + 90], [62, 70, 78])
    # calle mojada: reflejo ondulado de lo de arriba
    a = z.np(); h = H - s0; yy, xx = np.mgrid[0:h, 0:W]; on = (np.sin(yy * 1.3) * (1 + yy * .07) + np.sin(yy * .47 + xx * .05) * 1.4).astype(int); src = np.clip(s0 - 1 - (yy * 1.9).astype(int), 0, s0 - 1)
    ref = a[src, np.clip(xx + on, 0, W - 1)].astype(float); m = B[yy % 4, xx % 4] < .72 - yy / h * .35; sue = np.zeros((h, W, 3)); sue[:] = hx('#0c0a20'); sue[m] = (ref[m] * .62 + np.array([10, 10, 30])); a[s0:] = sue; z.de(a); z.r(0, s0, W, 2, '#4a3a78')
    # paso de cebra y persona con paraguas
    for q in range(-4, 9): z.p([(W / 2 + q * 24, 236), (W / 2 + q * 24 + 12, 236), (W / 2 + q * 31 + 17, 256), (W / 2 + q * 31, 256)], '#6a6494')
    px, py = W // 2 - 52, 236
    z.r(px - 4, py - 12, 3, 14, '#0a0812'); z.r(px + 2, py - 12, 3, 14, '#0a0812'); z.p([(px - 7, py - 34), (px + 8, py - 34), (px + 9, py - 10), (px - 8, py - 10)], '#28305a'); z.r(px - 4, py - 42, 9, 9, '#0a0812'); z.r(px + 6, py - 50, 1, 24, '#c8b8d8')
    z.p([(px - 19, py - 46), (px - 10, py - 57), (px + 5, py - 61), (px + 19, py - 57), (px + 28, py - 46)], '#e8382f'); z.p([(px + 5, py - 61), (px + 11, py - 46), (px + 28, py - 46), (px + 19, py - 57)], '#a8242c'); z.r(px + 4, py - 63, 2, 3, '#f1e8cb')
    for _ in range(W // 2):
        x, y = r.randrange(W), r.randrange(H); n = r.randint(4, 9); z.l(x, y, x - n // 3, y + n, r.choice(['#4a4a88', '#6a6aa8', '#8f94d0']))
    for _ in range(W // 14): x, y = r.randrange(W), r.randrange(s0 + 6, H); z.r(x, y, 5, 1, '#8f94d0'); z.r(x + 1, y - 1, 1, 1, '#d0d4ff')
    return z.im

def tren(W, H):
    r = random.Random(1991); hor = 150; cx = int(W * .63); z = L(W, H, ['#2a1c5a', '#6a2a78', '#c0406a', '#f07850', '#ffb45a', '#ffe08a'], lambda x, y: (y / hor) ** 1.1)
    y, x = z.y, z.x; a = z.np(); d = np.hypot(x - cx, y - 112); a[(d < 58) & ((1 - (d - 40) / 18) * .5 > B[y % 4, x % 4])] = hx('#ffd070'); a[d < 40] = degradado(W, H, ['#fff6c0', '#ffd860', '#ff7a40', '#f03a38'], (y - 72) / 80)[d < 40]; z.de(a)
    for cxx, cyy, s in ((W * .12, 128, 1.5), (W * .33, 138, .9), (W * .9, 130, 1.3)): # cumulonimbos
        bo = [(cxx + r.uniform(-46, 46) * s, cyy - min(44, abs(r.gauss(0, 22))) * s, r.uniform(10, 20) * s) for _ in range(20)]
        for c, dx, dy in (('#8a3a78', 3, 4), ('#e87a78', 0, 1), ('#ffd0a8', -3, -3)):
            for bx, by, br in bo: br2 = br if c != '#ffd0a8' else br * .72; z.e(bx + dx, by + dy, br2, br2 * .85, c)
        
    for _ in range(7): px, py = r.randint(int(W * .3), int(W * .8)), r.randint(26, 80); z.l(px - 3, py - 1, px, py + 1, '#2a1c4a'); z.l(px, py + 1, px + 3, py - 1, '#2a1c4a')
    z.g(0, hor, W, 62, ['#e8785a', '#b04a78', '#6a3488', '#3a2470']); a = z.np() # mar
    for q in range(hor + 1, hor + 62):
        an = 34 + (q - hor) * 1.0; f = (np.abs(np.arange(W) - cx) < an) & (np.sin(np.arange(W) * .35 + q * 2.3) + np.sin(np.arange(W) * .13 - q * 1.1) > .25); a[q, f] = hx('#ffd87a' if q % 3 else '#fff0b0')
        g = np.sin(np.arange(W) * .21 + q * 3.7) + np.sin(np.arange(W) * .07 + q * 1.9) > 1.45; a[q, g & ~f] = hx('#f0a088')
    z.de(a); z.p([(0, hor + 1), (0, hor - 16), (30, hor - 24), (66, hor - 13), (96, hor - 9), (128, hor + 1)], '#4a2468'); z.r(0, hor, W, 1, '#ffd890')
    bx = int(W * .42); z.p([(bx, hor + 7), (bx + 30, hor + 7), (bx + 25, hor + 12), (bx + 5, hor + 12)], '#2a1c4a'); z.p([(bx + 14, hor - 14), (bx + 14, hor + 5), (bx + 27, hor + 5)], '#fff0d8')
    # muro, vía y tren
    v = 212; z.r(0, v - 4, W, H, '#241a40'); z.r(0, v - 4, W, 2, '#8a5a88'); z.g(0, v + 14, W, 12, ['#5a4468', '#3a2c50'])
    for q in range(0, W, 10): z.r(q, v + 15, 6, 4, '#1a1230')
    z.r(0, v + 13, W, 2, '#e8b090')
    tx = -14 if W < 500 else 26; n = 2
    for k in range(n):
        X = tx + k * 172; z.r(X, v - 50, 168, 60, '#1a1230'); z.r(X + 1, v - 49, 166, 57, '#f1e4c8'); z.r(X + 1, v - 49, 166, 3, '#fffaf0'); z.r(X + 1, v - 19, 166, 13, '#d8433f'); z.r(X + 1, v - 7, 166, 15, '#c8b49a'); z.r(X + 1, v + 5, 166, 3, '#8a7488'); z.r(X + 8, v - 54, 148, 5, '#8a7a98')
        for q in (14, 72, 130):
            z.r(X + q, v - 42, 25, 47, '#1a1230'); z.r(X + q + 1, v - 41, 11, 45, '#e8d8b8'); z.r(X + q + 13, v - 41, 11, 45, '#e8d8b8'); z.r(X + q + 1, v - 19, 23, 13, '#d8433f'); 
            for w in (3, 15): z.g(X + q + w, v - 37, 8, 17, ['#ffe9a0', '#ffb860'])
        for q in (42, 100):
            z.r(X + q, v - 39, 27, 19, '#1a1230'); z.g(X + q + 1, v - 38, 25, 17, ['#ffe9a0', '#ffb860', '#e87850']); z.r(X + q + 13, v - 38, 1, 17, '#1a1230')
            for w in (r.randint(3, 8), r.randint(16, 19)): z.e(X + q + w, v - 28, 2, 2, '#4a2a50'); z.r(X + q + w - 3, v - 25, 7, 4, '#4a2a50')
        for q in (20, 40, 124, 144): z.e(X + q, v + 10, 5, 4, '#1a1230'); z.r(X + q - 1, v + 9, 2, 2, '#8a7a98')
        if k < n - 1: z.r(X + 168, v - 42, 4, 46, '#0f0a20')
    X = tx + n * 172 - 5; z.r(X - 1, v - 42, 3, 22, '#5a90b8'); z.r(X, v - 15, 3, 4, '#fff6c0'); z.luz(X + 8, v - 13, 34, 12, '#fff0a0', .8); z.t('江ノ浜', tx + 176 + 142 - 100, v - 48, '#2a1c4a', 9) if False else None
    for q in (60, 80): z.l(tx + 172 + q, v - 54, tx + 172 + 70, v - 66, '#1a1230')
    z.r(tx + 172 + 56, v - 67, 28, 1, '#1a1230'); z.r(0, v - 68, W, 1, '#2a1c4a')
    # camino, cruce y poste
    z.g(0, v + 26, W, H - v - 26, ['#4a3a60', '#2c2244']); z.r(0, v + 26, W, 1, '#8a6a90')
    for q in range(10, W, 62): z.r(q, v + 43, 34, 2, '#d8b8a0')
    for q in range(0, W, 3):
        hh = r.randint(3, 12); z.l(q, v + 26, q + r.randint(-2, 2), v + 26 - hh, r.choice(['#2a4a48', '#1e3640', '#3f6a50']))
        if r.random() < .06: z.r(q, v + 26 - hh, 2, 2, r.choice(['#ff9a5a', '#ffe08a', '#f0608a']))
    kx = W - 84; z.r(kx, 122, 4, v - 92, '#1a1230')
    for q in range(126, v + 26, 12): z.r(kx, q, 4, 6, '#f7c838')
    for s in (-1, 1): z.p([(kx + 2 - 17 * s, 109), (kx + 2 - 13 * s, 105), (kx + 2 + 17 * s, 131), (kx + 2 + 13 * s, 135)], '#1a1230'); z.p([(kx + 2 - 15 * s, 109), (kx + 2 - 13 * s, 107), (kx + 2 + 15 * s, 131), (kx + 2 + 13 * s, 133)], '#f7c838')
    z.r(kx - 13, 143, 30, 3, '#1a1230')
    for s, c in ((-10, '#ff3a3a'), (13, '#7a2430')): z.e(kx + s, 149, 5, 5, '#1a1230'); z.e(kx + s, 149, 3, 3, c)
    z.luz(kx - 10, 149, 20, 20, '#ff4a4a', .7); poste(z, W - 30, 44, v + 28, '#1a1230'); cables(z, [-80, W * .4, W - 28, W + 100], [48, 56, 64], '#1a1230')
    return z.im

def konbini(W, H):
    r = random.Random(1996); s0 = 214; z = L(W, H, ['#050818', '#0a1230', '#142250', '#24386e'], lambda x, y: y / s0)
    for _ in range(W // 5): z.r(r.randrange(W), r.random() ** 1.5 * 120, 1, 1, r.choice(['#5f78b0', '#c8d8ff', '#fff4d0']))
    mx = int(W * .14); z.luz(mx, 40, 44, 44, '#8fa8e0', .5); z.e(mx, 40, 13, 13, '#fff4d0'); z.e(mx + 5, 37, 11, 11, '#0c1636')
    k = 0
    while k < W: # casas atrás
        w, h = r.randint(34, 62), r.randint(38, 72); c = r.choice(['#0c1430', '#0f1838', '#0a1028']); z.r(k, s0 - h, w, h, c); z.p([(k - 4, s0 - h), (k + w + 4, s0 - h), (k + w - 6, s0 - h - 12), (k + 6, s0 - h - 12)], c)
        for a in range(k + 6, k + w - 8, 13):
            if r.random() < .4: z.r(a, s0 - h + 10, 8, 9, '#f0b050'); z.r(a + 3, s0 - h + 10, 1, 9, c)
        k += w + 3
    w = 300 if W > 500 else 262; X = (W - w) // 2 + (26 if W > 500 else 24); y0 = 98
    z.luz(X + w / 2, 180, w * .82, 110, '#9fd8ff', .62); z.r(X - 3, y0 - 6, w + 6, 6, '#26304a'); z.r(X - 2, y0, w + 4, 26, '#f4fbff'); z.r(X - 2, y0 + 2, w + 4, 5, '#1f9a5a'); z.r(X - 2, y0 + 7, w + 4, 3, '#f07a2a'); z.r(X - 2, y0 + 21, w + 4, 4, '#1f9a5a')
    cx = X + w // 2; z.r(cx - 62, y0 - 3, 124, 32, '#0f5a38'); z.r(cx - 60, y0 - 1, 120, 28, '#f4fbff'); z.t('ほしマート', cx - 56, y0 + 6, '#1f7a4a', 16); z.t('24', cx + 32, y0 + 6, '#e8483f', 16)
    z.r(X, y0 + 26, w, s0 - y0 - 26, '#c8d4e0'); vy = y0 + 32; vh = s0 - vy - 8; pu = X + w // 2 - 27
    for a, an in ((X + 6, pu - X - 11), (pu + 59, X + w - pu - 65)): # vitrinas
        z.g(a, vy, an, vh, ['#ffffff', '#f4fbe8', '#fff0c0'])
        for q in range(a + 6, a + an - 14, 30): z.r(q, vy + 3, 20, 2, '#d0e8ff')
        for f in range(3):
            yy = vy + 24 + f * 15; z.r(a + 3, yy + 9, an - 6, 2, '#8a98a8')
            for q in range(a + 5, a + an - 6, 5): h = r.randint(5, 8); z.r(q, yy + 9 - h, 4, h, r.choice(['#e8483f', '#f7b538', '#3f8fe0', '#5fc14b', '#f1a0c0', '#8a5fd0', '#f4f4f4', '#2a3a5a']))
        for q in range(a, a + an, an // 2): z.r(q, vy, 2, vh, '#5a6a80')
        z.r(a, vy, an, 1, '#5a6a80')
    z.r(pu, vy, 54, s0 - vy, '#5a6a80'); z.g(pu + 2, vy + 2, 24, s0 - vy - 2, ['#ffffff', '#e8f8ff', '#ffe8b0']); z.g(pu + 28, vy + 2, 24, s0 - vy - 2, ['#ffffff', '#e8f8ff', '#ffe8b0']); z.r(pu + 23, vy + 36, 2, 14, '#26304a'); z.r(pu + 29, vy + 36, 2, 14, '#26304a'); z.r(pu + 5, vy + 26, 18, 5, '#e8483f'); z.r(pu + 31, vy + 26, 18, 5, '#e8483f')
    # persona adentro, carteles
    qx = X + 34; z.r(qx, vy + 20, 9, 9, '#2a1c20'); z.r(qx + 1, vy + 24, 7, 5, '#f0c8a0'); z.r(qx - 3, vy + 29, 15, 30, '#3a5a9a'); z.r(qx - 2, vy + 36, 13, 9, '#f4e8a0')
    for a, t, c in ((X + w - 58, '新発売', '#e8483f'), (X + 74, 'おでん', '#c8641e')): z.r(a, vy + 6, 34, 14, c); z.t(t, a + 2, vy + 8, '#fffbe8', 10)
    # letrero alto, máquinas, bici
    lx = X + w + 24 if W > 500 else X + w + 8
    if lx + 30 < W: z.r(lx + 10, 84, 5, s0 - 84, '#3a4a68'); z.luz(lx + 13, 64, 50, 50, '#9fd8ff', .6); z.r(lx - 4, 40, 34, 48, '#0f5a38'); z.r(lx - 2, 42, 30, 44, '#f4fbff'); z.r(lx - 2, 44, 30, 6, '#1f9a5a'); z.r(lx - 2, 50, 30, 3, '#f07a2a'); z.t('ほし', lx - 2, 56, '#1f7a4a', 14); z.t('24', lx + 4, 71, '#e8483f', 14)
    for k, c in enumerate(('#d83a4a', '#3f7fd0')): mxx = X - 62 + k * 28; z.luz(mxx + 12, s0 - 28, 34, 40, '#d0f0ff', .5); maquina(z, mxx, s0 - 47, c)
    # calle
    z.g(0, s0, W, H - s0, ['#3a4868', '#1c2544', '#10162e']); z.r(0, s0, W, 2, '#7a8ab0'); z.r(0, s0 + 14, W, 3, '#8a98b8'); z.r(0, s0 + 17, W, 1, '#0a1028')
    a = z.np(); yy, xx = z.y, z.x; m = (yy > s0 + 1) & (xx > X - (yy - s0) * .7) & (xx < X + w + (yy - s0) * .7) & (B[yy % 4, xx % 4] < .62 - (yy - s0) / 90); a[m] = a[m] * .4 + np.array(hx('#fff0c0')) * .6; z.de(a)
    for q in range(-20, W, 90): z.r(q, s0 + 38, 52, 3, '#c8d0e0')
    bx = X + w - 74; c = '#1a2038'
    for q in (0, 32): z.d.ellipse((bx + q - 9, s0 - 10, bx + q + 9, s0 + 8), outline=hx(c), width=2)
    for q in ((0, -1, 11, -17), (11, -17, 27, -17), (11, -17, 16, 0), (16, 0, 28, -19), (0, -1, 16, 0), (32, -1, 27, -22)): z.l(bx + q[0], s0 + q[1], bx + q[2], s0 + q[3], '#d8433f', 2)
    z.r(bx + 7, s0 - 21, 9, 3, c); z.r(bx + 23, s0 - 24, 9, 2, c); z.r(bx + 30, s0 - 20, 11, 8, '#8a98a8')
    # gato
    gx, gy = X - 78, s0 + 12; z.e(gx, gy - 5, 6, 6, '#0a0c18'); z.e(gx + 3, gy - 14, 4, 4, '#0a0c18'); z.p([(gx, gy - 16), (gx, gy - 21), (gx + 3, gy - 17)], '#0a0c18'); z.p([(gx + 4, gy - 17), (gx + 7, gy - 21), (gx + 7, gy - 15)], '#0a0c18'); z.r(gx + 2, gy - 15, 1, 2, '#f7d038'); z.r(gx + 5, gy - 15, 1, 2, '#f7d038'); z.l(gx - 5, gy - 2, gx - 11, gy - 10, '#0a0c18', 2)
    px = 34; poste(z, px, 36, s0 + 6, '#070a18'); z.r(px + 4, 78, 20, 2, '#070a18'); z.r(px + 18, 80, 12, 4, '#fff4c0'); z.luz(px + 24, 86, 34, 60, '#ffe8a0', .6); cables(z, [-90, px + 2, W * .55, W + 60], [42, 50, 58], '#070a18')
    return z.im

def cuarto(W, H):
    r = random.Random(1993); su = 196; z = L(W, H, ['#d8b888', '#c8a070', '#a87c58'], lambda x, y: y / su); E = '#4a2c20'
    a = z.np(); m = B[z.y % 4, z.x % 4] > .72 - z.y / 700; a[m] = a[m] * .9; z.de(a); z.r(0, 0, W, 9, E); z.r(0, 9, W, 1, '#8a5a3c'); z.r(0, 34, W, 5, E); z.r(0, 39, W, 1, '#8a5a3c')
    # ventana de noche con shoji abiertos
    vx = W // 2 - 92; vw = 184; z.r(vx - 5, 39, vw + 10, 118, E); z.im.paste(Image.fromarray(degradado(vw, 108, ['#0a0e2c', '#1c1c54', '#44307a', '#8a4a88'], np.mgrid[0:108, 0:vw][0] / 108)), (vx, 44)); z.d = ImageDraw.Draw(z.im)
    for _ in range(46): z.r(vx + r.randrange(vw), 44 + r.random() * 66, 1, 1, r.choice(['#8f9ad0', '#fff0c8']))
    z.luz(vx + 118, 70, 26, 26, '#b0b8f0', .5); z.e(vx + 118, 70, 12, 12, '#fff2c8'); z.e(vx + 114, 67, 2, 2, '#e0c890'); z.e(vx + 121, 74, 3, 3, '#e0c890')
    z.p([(vx + 34, 152), (vx + 84, 104), (vx + 91, 100), (vx + 98, 104), (vx + 150, 152)], '#2a2258'); z.p([(vx + 76, 112), (vx + 84, 104), (vx + 91, 100), (vx + 98, 104), (vx + 107, 112), (vx + 100, 110), (vx + 95, 115), (vx + 89, 110), (vx + 83, 114)], '#d8d8f4')
    k = vx
    while k < vx + vw:
        w = min(r.randint(12, 24), vx + vw - k); h = r.randint(8, 24); z.r(k, 152 - h, w, h, '#120e2c')
        for q in range(k + 2, k + w - 2, 4):
            if r.random() < .5: z.r(q, 152 - h + 4, 2, 2, r.choice(['#ffd36a', '#ff9a5a']))
        k += w
    for X in (vx, vx + vw - 46): # shoji
        z.r(X, 44, 46, 108, E); z.g(X + 2, 46, 42, 104, ['#fff4dc', '#f4e0bc', '#e0c49a'])
        for q in range(X + 12, X + 44, 11): z.r(q, 46, 1, 104, '#8a5a3c')
        for q in range(62, 150, 17): z.r(X + 2, q, 42, 1, '#8a5a3c')
    z.r(vx - 5, 152, vw + 10, 5, '#7a4a30'); z.r(vx + 92, 40, 1, 12, '#c8b8a0'); z.e(vx + 92, 57, 6, 5, '#8fe0e8'); z.r(vx + 88, 58, 10, 1, '#d8433f'); z.r(vx + 92, 62, 1, 6, '#c8b8a0'); z.r(vx + 89, 68, 7, 13, '#f8f0e0'); z.r(vx + 92, 70, 1, 8, '#d8433f')
    # tatami
    z.g(0, su, W, H - su, ['#b8b068', '#a09a54', '#7a7844'], 'y')
    for q in range(su + 2, H, 3): z.l(0, q, W, q, '#94904e') if q % 2 else None
    for q in range(-6, 8): z.l(W / 2 + q * 86, su, W / 2 + q * 150, H, '#2c4a38', 3)
    z.r(0, su + 30, W, 3, '#2c4a38'); z.r(0, su - 5, W, 5, E); z.r(0, su - 6, W, 1, '#8a5a3c')
    # carteles y calendario
    ax = vx - 84; at = atardecer(280, 270).crop((60, 60, 220, 240)).resize((48, 54), Image.NEAREST); z.r(ax - 2, 50, 52, 58, '#f4ead0'); z.im.paste(at, (ax, 52)); z.d = ImageDraw.Draw(z.im); z.t('夏', ax + 3, 57, '#fff4d0', 16)
    bx = vx + vw + 26; z.r(bx, 50, 40, 50, '#f8f4e8'); z.r(bx, 50, 40, 12, '#d8433f'); z.t('十二月', bx + 5, 52, '#fffbe8', 10)
    for q in range(28): z.r(bx + 3 + q % 7 * 5, 66 + q // 7 * 8, 3, 4, '#d8433f' if q % 7 == 0 else '#5a5a6a')
    # librero con manga a la derecha
    if W > 500:
        lx = bx + 52; z.r(lx, 78, 96, su - 78, E); z.r(lx + 3, 81, 90, su - 84, '#2c1a14')
        for f in range(3):
            q = lx + 5; yb = 114 + f * 36; z.r(lx, yb, 96, 4, '#7a4a30')
            while q < lx + 88: w, h = r.choice([(4, 24), (5, 26), (4, 24), (6, 28)]); z.r(q, yb - h, w, h, r.choice(['#d8433f', '#3f8fe0', '#f7b538', '#f4ead0', '#5fae5b', '#8a5fd0', '#e87aa0'])); z.r(q + 1, yb - h + 4, w - 2, 8, '#fffbe8'); q += w + (1 if r.random() < .8 else 7)
        z.e(lx + 24, 66, 10, 11, '#f4ead0'); z.e(lx + 24, 55, 9, 8, '#f4ead0'); z.p([(lx + 15, 52), (lx + 16, 43), (lx + 22, 48)], '#f4ead0'); z.p([(lx + 33, 52), (lx + 32, 43), (lx + 26, 48)], '#f4ead0'); z.r(lx + 20, 54, 2, 2, '#2c1a14'); z.r(lx + 27, 54, 2, 2, '#2c1a14'); z.r(lx + 16, 61, 17, 3, '#d8433f'); z.e(lx + 24, 65, 2, 2, '#f7d038'); z.e(lx + 36, 46, 4, 6, '#f4ead0')
        # futón doblado y tele con consola a la izquierda
        fx = ax - 106; z.r(fx, su - 46, 82, 5, '#7a4a30'); z.r(fx + 2, su - 41, 78, 41, '#5a3424'); z.r(fx + 12, su - 96, 58, 50, '#2a2a34'); z.r(fx + 14, su - 94, 54, 46, '#4a4a58'); z.g(fx + 18, su - 90, 38, 36, ['#3a78d8', '#7ac0f0', '#5fc14b']); z.r(fx + 18, su - 62, 38, 8, '#a8642c'); z.r(fx + 27, su - 71, 5, 9, '#e8483f'); z.r(fx + 42, su - 76, 9, 5, '#f7b538'); z.e(fx + 62, su - 84, 3, 3, '#8a8a98'); z.e(fx + 62, su - 74, 3, 3, '#8a8a98'); z.l(fx + 34, su - 97, fx + 22, su - 116, '#8a8a98'); z.l(fx + 42, su - 97, fx + 56, su - 118, '#8a8a98'); z.r(fx + 18, su - 34, 34, 11, '#f4ead0'); z.r(fx + 18, su - 27, 34, 4, '#b83040'); z.r(fx + 29, su - 37, 12, 3, '#f7b538')
    # kotatsu con la compu
    kx, ky = W // 2, 206; z.p([(kx - 122, ky + 10), (kx + 122, ky + 10), (kx + 150, 262), (kx - 150, 262)], '#a82c3c'); 
    for q in range(-7, 8): z.l(kx + q * 17, ky + 10, kx + q * 21, 262, '#d8606a', 2)
    for q in (ky + 24, ky + 42): z.r(kx - 128 - (q - ky) // 3, q, 256 + (q - ky) // 3 * 2, 2, '#e8c890')
    z.r(kx - 126, ky, 252, 5, '#c08a58'); z.r(kx - 126, ky + 5, 252, 6, '#8a5a3c'); z.r(kx - 126, ky + 11, 252, 1, E)
    # PC-98: monitor, gabinete con dos lectores al frente, teclado
    mx = kx - 46; z.luz(kx, 158, 120, 70, '#9fe8ff', .5); z.r(mx - 2, ky - 25, 96, 25, '#5a5444'); z.r(mx - 1, ky - 24, 94, 23, '#e4dcc4'); z.r(mx - 1, ky - 24, 94, 2, '#fffbea'); z.r(mx + 44, ky - 19, 44, 6, '#3a362c'); z.r(mx + 44, ky - 11, 44, 6, '#3a362c'); z.r(mx + 76, ky - 17, 8, 2, '#8a8270'); z.r(mx + 76, ky - 9, 8, 2, '#8a8270'); z.r(mx + 47, ky - 17, 2, 2, '#ff5a4a'); z.r(mx + 4, ky - 18, 20, 5, '#2f5fb0'); z.r(mx + 4, ky - 9, 6, 4, '#8a8270'); z.r(mx + 14, ky - 9, 2, 2, '#5fe07a')
    z.r(mx + 4, ky - 92, 84, 66, '#5a5444'); z.r(mx + 5, ky - 91, 82, 64, '#e4dcc4'); z.r(mx + 5, ky - 91, 82, 2, '#fffbea'); z.r(mx + 11, ky - 86, 70, 50, '#2a2820'); z.g(mx + 13, ky - 84, 66, 46, ['#1a1450', '#5a2a80', '#e0608a', '#ffb870']); z.e(mx + 58, ky - 62, 8, 8, '#fff0c0'); z.p([(mx + 13, ky - 52), (mx + 34, ky - 62), (mx + 60, ky - 50), (mx + 79, ky - 56), (mx + 79, ky - 50), (mx + 13, ky - 50)], '#2a1a5a'); z.r(mx + 13, ky - 52, 66, 14, '#0c0a2c'); z.r(mx + 14, ky - 51, 64, 12, '#fffbea'); z.r(mx + 15, ky - 50, 62, 10, '#141048'); z.t('夏の終わり', mx + 17, ky - 49, '#fffbea', 9); z.r(mx + 78, ky - 32, 4, 3, '#5fe07a'); z.r(mx + 62, ky - 32, 9, 3, '#8a8270')
    z.p([(kx - 40, ky + 1), (kx + 40, ky + 1), (kx + 45, ky + 9), (kx - 45, ky + 9)], '#5a5444'); z.p([(kx - 39, ky + 1), (kx + 39, ky + 1), (kx + 43, ky + 7), (kx - 43, ky + 7)], '#f4ecd4')
    for f in range(2):
        for q in range(-36 - f, 36, 5): z.r(kx + q, ky + 2 + f * 3, 4, 2, '#b8ae94')
    # té, mandarinas y cojín
    for q, yy in ((70, 0), (79, 0), (88, 0), (74, -7), (84, -7), (79, -13)): z.e(kx + q + 4, ky - 6 + yy, 4, 4, '#f08a2a'); z.r(kx + q + 3, ky - 10 + yy, 2, 1, '#3f7a3a')
    z.r(kx + 66, ky - 3, 34, 3, '#7a4a30'); z.r(kx - 92, ky - 12, 13, 12, '#4a7a8a'); z.r(kx - 92, ky - 12, 13, 2, '#8fc0c8'); z.r(kx - 88, ky - 19, 1, 5, '#f4ead0'); z.r(kx - 84, ky - 22, 1, 6, '#f4ead0')
    gx = kx + 172 if W > 500 else kx + 168; z.e(gx, 252, 34, 9, '#3a5a9a'); z.e(gx, 249, 31, 7, '#5a80c8'); z.e(gx, 243, 19, 8, '#f0a048'); z.e(gx - 15, 239, 7, 6, '#f0a048'); z.p([(gx - 21, 236), (gx - 20, 229), (gx - 15, 234)], '#f0a048'); z.p([(gx - 13, 234), (gx - 9, 229), (gx - 9, 237)], '#f0a048'); z.r(gx - 18, 239, 2, 1, E); z.r(gx - 13, 239, 2, 1, E)
    for q in (-4, 3, 10): z.r(gx + q, 236, 2, 6, '#c06a28')
    # lámpara de techo
    z.r(kx - 1, 0, 2, 16, '#2c1a14'); z.p([(kx - 22, 28), (kx + 22, 28), (kx + 13, 16), (kx - 13, 16)], '#f4e0a8'); z.r(kx - 22, 28, 44, 2, E); z.luz(kx, 30, W * .42, 150, '#fff0b8', .34)
    return z.im

SCENES = dict(tokyo=tokio, train=tren, konbini=konbini, room=cuarto)
def render(name, W, H):
    k = max(1, round(H / 270)); w, h = -(-W // k), -(-H // k)
    return SCENES[name](w, h).resize((w * k, h * k), Image.NEAREST).crop((0, 0, W, H))
