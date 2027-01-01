#!/usr/bin/env python3
"""Spinning pixel art Windows 95 flag as a kitty graphics animation (windows.kitty).
Usage: make_flag.py FOLDER [seconds per turn] [turns]"""
import base64, io, os, subprocess, sys
import numpy as np
from PIL import Image
A = os.path.dirname(os.path.abspath(__file__)); sal = sys.argv[1]; SEG = float(sys.argv[2]) if len(sys.argv) > 2 else 4; VUELTAS = int(sys.argv[3]) if len(sys.argv) > 3 else 3
N, Z, F, G = 72, 4, 48, 3.0   # lienzo, tamaño de cada pixel, cuadros por vuelta y medio grosor
g = Image.open(io.BytesIO(subprocess.run(['rsvg-convert', '-w', '640', A + '/windows.svg'], capture_output=True, check=True).stdout)).convert('RGBA'); g = g.crop(g.getbbox()); k = 66 / max(g.size)
T = np.array(g.convert('RGBa').resize((round(g.width * k), round(g.height * k)), Image.BOX).convert('RGBA')); LLENO = T[..., 3] > 110; H, W = LLENO.shape
P = np.array([[0, 0, 0], [0xf5, 0x66, 0x2e], [0x69, 0xc7, 0x59], [0x3f, 0x88, 0xd4], [0xfb, 0xc9, 0x04]]); I = ((T[..., None, :3].astype(int) - P) ** 2).sum(-1).argmin(-1)
LUZ = np.array([.62, 1.0]); BORDE = (0xa8, 0xa8, 0xa8, 255); yy, xx = np.mgrid[0:N, 0:N]
def cuadro(ang):
    c, s = np.cos(ang), np.sin(ang); ci, si = np.cos(-.12), np.sin(-.12); X, Y = xx - 35.5, yy - 35.5
    im = np.zeros((N, N, 4), np.uint8); falta = np.ones((N, N), bool)
    for z in np.arange(-42, 42, .4):
        y1, z1 = Y * ci + z * si, -Y * si + z * ci; u, w = X * c - z1 * s, X * s + z1 * c
        a, b = np.floor(u + W / 2).astype(int), np.floor(y1 + H / 2).astype(int); d = (a >= 0) & (a < W) & (b >= 0) & (b < H) & (np.abs(w) <= G)
        d[d] = LLENO[b[d], a[d]]; n = d & falta
        if n.any():
            cara = n & (np.abs(w) > G - .6); q = P[I[b[n], a[n]]]; f = np.where(cara[n], 1.0, .55)[:, None]
            q = np.where((q.sum(1) == 0)[:, None], np.where(cara[n][:, None], 0, 0x40), q * f); im[n, :3] = q; im[n, 3] = 255; falta &= ~n
    m = im[..., 3] > 0; o = m.copy()   # orilla gris, para que el marco negro se vea sobre negro
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): o |= np.roll(m, (dy, dx), (0, 1))
    im[o & ~m] = BORDE; return im
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(6) as p: fr = p.map(cuadro, [2 * np.pi * i / F for i in range(F)])
    def png(a): b = io.BytesIO(); Image.fromarray(a.repeat(Z, 0).repeat(Z, 1)).quantize(32, method=2).convert('RGBA').save(b, 'PNG', optimize=True); return base64.standard_b64encode(b.getvalue()).decode()
    ms = round(SEG * 1000 / F); o = ''; num = 7483
    def manda(ctrl, dato):
        global o
        L = [dato[i:i + 4096] for i in range(0, len(dato), 4096)]
        for i, x in enumerate(L): o += '\x1b_G' + (ctrl + ',' if i == 0 else ('a=f,' if 'a=f' in ctrl else '')) + f'q=2,m={int(i < len(L) - 1)};{x}\x1b\\'
    manda(f'a=T,f=100,I={num},C=1', png(fr[0]))
    for f in fr[1:] + fr[:1]: manda(f'a=f,f=100,I={num},X=1,z={ms}', png(f))
    o += f'\x1b_Ga=a,I={num},r=1,z={ms},q=2\x1b\\\x1b_Ga=a,I={num},s=3,v={VUELTAS + 1},q=2\x1b\\'
    open(sal + '/windows.kitty', 'w').write(o + '\n' * 17)
    q = np.asarray(Image.fromarray(fr[0]).resize((36, 36), 0)); t = ''; c = lambda p, k: f'\x1b[{k}8;2;{p[0]};{p[1]};{p[2]}m'
    for y in range(0, 36, 2):
        for a, b in zip(q[y], q[y + 1]): u, v = a[3] > 127, b[3] > 127; t += '\x1b[0m' + (c(a, 3) + (c(b, 4) if v else '') + '▀' if u else c(b, 3) + '▄' if v else ' ')
        t += '\x1b[0m\n'
    open(sal + '/windows.txt', 'w').write(t); Image.fromarray(np.vstack([np.hstack(fr[i:i + 24:3]) for i in (0, 24)])).save(sal + '/hoja.png'); print(len(o) // 1024, 'KB')
