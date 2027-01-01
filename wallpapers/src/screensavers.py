"""Windows 95 mood: clouds and the 3D Pipes / 3D Maze screensavers, drawn from scratch with numpy."""
import numpy as np
from PIL import Image

def ruido(W, H, celda, rng):
    """Ruido suave interpolado."""
    g = rng.random((H // celda + 3, W // celda + 3)); y, x = np.mgrid[0:H, 0:W] / celda; i, j = y.astype(int), x.astype(int); f, h = y - i, x - j
    f, h = f * f * f * (f * (6 * f - 15) + 10), h * h * h * (h * (6 * h - 15) + 10)
    return (g[i, j] * (1 - h) + g[i, j + 1] * h) * (1 - f) + (g[i + 1, j] * (1 - h) + g[i + 1, j + 1] * h) * f

def nubes(W, H):
    """Cúmulos hechos de bolitas suaves, deformadas con ruido, con luz de arriba a la izquierda."""
    rng = np.random.default_rng(951); f = 2; w, h = W // f, H // f; n = lambda cs: sum((ruido(w, h, c, rng) - .5) * .55 ** k for k, c in enumerate(cs))
    y, x = np.mgrid[0:h, 0:w].astype(float); x += n([60, 30, 15, 7]) * 58; y += n([60, 30, 15, 7]) * 46; v = np.zeros((h, w))
    filas = [(.14, 1.25), (.36, 1.0), (.58, .8), (.78, .6), (.93, .48)]
    for k, (fy, s) in enumerate(filas):
        paso = 330 * s; cx = -paso * .3 + (k % 2) * paso * .5
        while cx < w + 100:
            cy = fy * h + rng.uniform(-22, 22) * s; ancho = rng.uniform(70, 125) * s
            for _ in range(15):
                u = rng.uniform(-1, 1); r = rng.uniform(24, 48) * s * (1.15 - .6 * abs(u)); bx, by = cx + u * ancho, cy - rng.uniform(0, 30) * s * (1 - abs(u))
                v += np.exp(-(((x - bx) / r) ** 2 + ((y - by) / (r * .72)) ** 2) * 1.5) * .62
            cx += paso * rng.uniform(.8, 1.2)
    v += n([40, 20, 10, 5, 3]) * .35 * np.clip(v * 2, 0, 1); c = np.clip((v - .12) / .75, 0, 1); c = c * c * (3 - 2 * c)
    luz = np.clip(.72 + (v - np.pad(v, ((9, 0), (6, 0)), "edge")[:h, :w]) * .95, 0, 1)[..., None]; t = np.linspace(0, 1, h)[:, None, None]
    cielo = np.array([64, 124, 200]) * (1 - t) + np.array([136, 186, 232]) * t; nube = np.array([158, 184, 220]) * (1 - luz) + 255 * luz
    r = cielo * (1 - c[..., None]) + nube * c[..., None]; return np.asarray(Image.fromarray(np.clip(r, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC))

def teal(W, H): return np.full((H, W, 3), (0, 128, 128))

def tuberias(W, H):
    rng = np.random.default_rng(1995); a = np.zeros((H, W, 3)); zb = np.full((H, W), 1e9); F = H * 1.05
    col = [(200, 30, 30), (30, 160, 50), (40, 70, 210), (210, 180, 30), (170, 40, 170), (30, 170, 180), (190, 190, 195), (220, 110, 30)]
    L = np.array([-.45, -.65, -.62]); L /= np.linalg.norm(L); hv = L + [0, 0, -1]; hv /= np.linalg.norm(hv)
    def bola(p, r, c):
        x, y, z = p
        if z < 2: return
        R = r * F / z; cx, cy = W / 2 + x * F / z, H / 2 + y * F / z; x0, x1, y0, y1 = max(0, int(cx - R)), min(W, int(cx + R) + 2), max(0, int(cy - R)), min(H, int(cy + R) + 2)
        if x0 >= x1 or y0 >= y1: return
        yy, xx = np.mgrid[y0:y1, x0:x1]; nx, ny = (xx - cx) / R, (yy - cy) / R; q = 1 - nx * nx - ny * ny; nz = -np.sqrt(np.clip(q, 0, 1)); prof = z + nz * r
        m = (q > 0) & (prof < zb[y0:y1, x0:x1]); dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1); esp = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** 40
        s = (np.array(c) * (.16 + .84 * dif)[..., None] + 210 * esp[..., None]) * min(1, 13 / z) ; a[y0:y1, x0:x1][m] = s[m]; zb[y0:y1, x0:x1][m] = prof[m]
    ocup = set(); X = 9 if W > 2000 else 7; D = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    dentro = lambda q: abs(q[0]) <= X and abs(q[1]) <= 4 and 0 <= q[2] <= 7
    for k in range(17 if W > 2000 else 13):
        p = (int(rng.integers(-X, X + 1)), int(rng.integers(-4, 5)), int(rng.integers(0, 8))); d = D[rng.integers(6)]; c = col[k % len(col)]; P = lambda q: np.array([q[0] * 1.0, q[1] * 1.0, q[2] * 1.0 + 7.5])
        if p in ocup: continue
        ocup.add(p); bola(P(p), .3, c)
        for _ in range(60):
            op = [e for e in D if dentro(tuple(np.add(p, e))) and tuple(np.add(p, e)) not in ocup]
            if not op: break
            e = d if d in op and rng.random() < .62 else op[rng.integers(len(op))]
            if e != d: bola(P(p), .3, c)
            q = tuple(int(v) for v in np.add(p, e)); u, w = P(p), P(q); pasos = max(12, int(F / min(u[2], w[2]) / 2))
            for t in np.linspace(0, 1, pasos): bola(u + (w - u) * t, .185, c)
            ocup.add(q); p, d = q, e
        bola(P(p), .3, c)
    return a

def laberinto(W, H):
    rng = np.random.default_rng(8); T = 128; ty, tx = np.mgrid[0:T, 0:T]; fila = ty // 16; bx = (tx + (fila % 2) * 16) % 128; lad = bx // 32
    tono = rng.uniform(.78, 1.12, (8, 4))[fila, lad]; lad3 = np.array([168, 62, 44]) * (tono * rng.uniform(.9, 1.08, (T, T)))[..., None]
    borde = (ty % 16 < 2) | (bx % 32 < 2); lad3[borde] = (178, 170, 158); som = (ty % 16 == 15) | (bx % 32 == 31); lad3[som] *= .7
    piso = np.array([150, 122, 82]) * rng.uniform(.75, 1.15, (T, T))[..., None]; piso[(tx % 64 < 2) | (ty % 64 < 2)] *= .6
    techo = np.array([196, 196, 190]) * rng.uniform(.88, 1.04, (T, T))[..., None]; techo[(tx % 64 < 2) | (ty % 64 < 2)] = (120, 120, 120)
    M = ["###############", "#......#......#", "#.####.#.####.#", "#.#..........##", "#.#.##.###.#..#", "#......#...##.#", "###.##.#.#....#", "#..........##.#", "#.###.##.#.#..#", "#......#......#", "###############"]
    m = np.array([[c == '#' for c in f] for f in M]); px, py, ang = 1.5, 7.5, -.10; a = np.zeros((H, W, 3)); foc = H * .78
    dirx, diry = np.cos(ang), np.sin(ang); yy = np.arange(H) + .5
    for c in range(W):
        k = (c - W / 2) / foc; rx, ry = dirx - diry * k, diry + dirx * k; i, j = int(px), int(py); dx, dy = abs(1 / (rx or 1e-9)), abs(1 / (ry or 1e-9)); sx, sy = (1 if rx > 0 else -1), (1 if ry > 0 else -1)
        tx_, ty_ = ((i + 1 - px) if rx > 0 else (px - i)) * dx, ((j + 1 - py) if ry > 0 else (py - j)) * dy
        while True:
            if tx_ < ty_: t = tx_; tx_ += dx; i += sx; l = 0
            else: t = ty_; ty_ += dy; j += sy; l = 1
            if m[j, i]: break
        u = (py + t * ry) if l == 0 else (px + t * rx); h = foc / t; y0 = H / 2 - h / 2; v = (yy - y0) / h; pared = (v >= 0) & (v < 1); s = (1.0 if l == 0 else .74) * min(1, 1.15 / (1 + t * .16))
        a[pared, c] = lad3[(v[pared] * T).astype(int) % T, int(u % 1 * T)] * s
        for zona, tex in ((v >= 1, piso), (v < 0, techo)):
            r = foc / 2 / np.abs(yy[zona] - H / 2); fx, fy = px + r * rx, py + r * ry; a[zona, c] = tex[(fy % 1 * T).astype(int), (fx % 1 * T).astype(int)] * np.minimum(1, 1.15 / (1 + r * .16))[:, None]
    return a

SCENES = dict(clouds=nubes, teal=teal, pipes=tuberias, maze=laberinto)
def render(name, W, H): return Image.fromarray(np.clip(SCENES[name](W, H), 0, 255).astype(np.uint8))
