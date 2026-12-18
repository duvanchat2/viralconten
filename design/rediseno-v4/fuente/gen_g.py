#!/usr/bin/env python3
"""Propuesta G · Oficina HD.

Escena isométrica (2:1) estilo juego moderno, dibujada con PIL a 4x del tamaño
CSS (supersampling) y reducida con LANCZOS a 2x (retina). Sin bloques de píxel.
Genera dos imágenes: día y noche. Uso:  python3 fuente/gen_g.py
"""
import math, json, io, base64
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = Path(__file__).resolve().parent
SW, SH = 856, 720          # tamaño CSS de la escena
SS = 4                     # se dibuja a 4x
CX, CY = 428, 150          # esquina del fondo (suelo)
TW, TH = 32, 16            # media baldosa
WH = 250                   # alto de pared

def P(i, j, z=0):
    return (CX + (i - j) * TW, CY + (i + j) * TH - z)

def rgb(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def shade(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c[:3]) + ((c[3] if len(c) > 3 else 255),)

def mix(a, b, t):
    return tuple(int(round(a[k] * (1 - t) + b[k] * t)) for k in range(3)) + (255,)

def arc_pts(cx, cy, rx, ry, a0, a1, n=28):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

# ------------------------------------------------------------------ lienzo
class Canvas:
    """base: lo que se ve. emit: lo que brilla de noche (se tapa con lo que va delante)."""
    def __init__(self):
        self.base = Image.new('RGBA', (SW * SS, SH * SS), (0, 0, 0, 0))
        self.emit = Image.new('RGBA', (SW * SS, SH * SS), (0, 0, 0, 0))
        self.db = ImageDraw.Draw(self.base, 'RGBA')
        self.de = ImageDraw.Draw(self.emit)
    @staticmethod
    def q(pts): return [(x * SS, y * SS) for x, y in pts]
    def poly(self, pts, fill, outline=None, w=1.0, emissive=False):
        q = self.q(pts)
        self.db.polygon(q, fill=fill)
        self.de.polygon(q, fill=fill if emissive else (0, 0, 0, 0))
        if outline:
            self.line(pts + [pts[0]], outline, w)
    def line(self, pts, fill, w=1.0, emissive=False):
        q = self.q(pts); ww = max(1, int(round(w * SS)))
        self.db.line(q, fill=fill, width=ww, joint='curve')
        self.de.line(q, fill=fill if emissive else (0, 0, 0, 0), width=ww, joint='curve')
    def ell(self, cx, cy, rx, ry, fill, outline=None, w=1.0, emissive=False):
        b = [(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS]
        self.db.ellipse(b, fill=fill, outline=outline, width=max(1, int(w * SS)) if outline else 0)
        self.de.ellipse(b, fill=fill if emissive else (0, 0, 0, 0))
    def sprite(self, im, x, y):
        X, Y = int(round(x * SS)), int(round(y * SS))
        self.base.alpha_composite(im, (X, Y))
        self.emit.paste((0, 0, 0, 0), (X, Y), im.split()[3])
    def glass(self, pts, fill):
        """Vidrio translúcido: se mezcla con lo de atrás y no tapa el brillo."""
        self.db.polygon(self.q(pts), fill=fill)

def three(c, top=1.0, left=.86, right=.72):
    c = rgb(c) if isinstance(c, str) else c
    return shade(c, top), shade(c, left), shade(c, right)

def box(cv, i0, j0, di, dj, z0, h, col, edge=True, emissive=False):
    top, left, right = three(col) if not isinstance(col, tuple) or len(col) != 3 else col
    i1, j1, z1 = i0 + di, j0 + dj, z0 + h
    L = [P(i0, j1, z0), P(i1, j1, z0), P(i1, j1, z1), P(i0, j1, z1)]   # cara +j (izquierda)
    R = [P(i1, j0, z0), P(i1, j1, z0), P(i1, j1, z1), P(i1, j0, z1)]   # cara +i (derecha)
    T = [P(i0, j0, z1), P(i1, j0, z1), P(i1, j1, z1), P(i0, j1, z1)]
    cv.poly(L, left, emissive=emissive); cv.poly(R, right, emissive=emissive); cv.poly(T, top, emissive=emissive)
    if edge:
        ol = shade(right, .55)
        cv.line([P(i0, j1, z1), P(i0, j1, z0), P(i1, j1, z0), P(i1, j0, z0), P(i1, j0, z1)], ol, .7)
        cv.line([P(i0, j1, z1), P(i0, j0, z1), P(i1, j0, z1)], ol, .7)
        cv.line([P(i0, j1, z1), P(i1, j1, z1), P(i1, j0, z1)], shade(top, 1.12), .6)
        cv.line([P(i1, j1, z1), P(i1, j1, z0)], shade(left, 1.08), .5)

def segs(a0, a1, step=1.4):
    n = max(1, int(math.ceil((a1 - a0) / step)))
    return [(a0 + (a1 - a0) * k / n, (a1 - a0) / n) for k in range(n)]

# ------------------------------------------------------------------ suelo y paredes (numpy)
def hash2(a, b):
    v = np.sin(a * 12.9898 + b * 78.233) * 43758.5453
    return v - np.floor(v)

def floor_walls():
    H_, W_ = SH * SS, SW * SS
    ys, xs = np.mgrid[0:H_, 0:W_].astype(np.float32)
    xc = (xs + .5) / SS; yc = (ys + .5) / SS
    u = (xc - CX) / TW; v = (yc - CY) / TH
    I = (u + v) / 2; J = (v - u) / 2
    out = np.zeros((H_, W_, 4), np.float32)
    # parqué en espiga simple: tablas a lo largo de i
    fl = (I >= 0) & (J >= 0)
    row = np.floor(J / 0.42)
    off = (row % 5) * 0.47
    pl = np.floor((I + off) / 2.1)
    h = hash2(row, pl)
    base = np.array([205, 152, 101], np.float32)
    var = (h - .5) * .14
    grain = .03 * np.sin(I * 9 + h * 30 + np.sin(J * 47 + h * 5) * 1.4)
    k = 1 + var + grain
    seam = (np.abs(J / .42 - np.round(J / .42)) * .42 < .010) | (np.abs((I + off) / 2.1 - np.round((I + off) / 2.1)) * 2.1 < .012)
    k = np.where(seam, k * .8, k)
    ao = 1 - .28 * np.exp(-np.minimum(I, J) / .45)
    col = base[None, None, :] * (k * ao)[..., None]
    out[fl, :3] = col[fl]; out[fl, 3] = 255
    # paredes
    for side in ('L', 'R'):
        if side == 'L':
            a = (CX - xc) / TW; m0 = xc <= CX + .3
            tint = .90
        else:
            a = (xc - CX) / TW; m0 = xc >= CX - .3
            tint = 1.0
        z = CY + a * TH - yc
        m = m0 & (a >= 0) & (z >= 0) & (z <= WH)
        c = np.zeros(z.shape + (3,), np.float32)
        paper = np.array([244, 236, 222], np.float32)
        stripe = np.where((np.floor(a / .25) % 2) == 0, 1.0, .975)
        upper = paper[None, None] * (stripe * (1 + .04 * (z - 75) / 175))[..., None]
        wain = np.array([212, 186, 150], np.float32)
        groove = (np.abs(a / .9 - np.round(a / .9)) * .9 < .02) | (np.abs(z - 38) < .5)
        lower = wain[None, None] * np.where(groove, .8, 1.0)[..., None]
        inset = ((np.abs(a / .9 - np.round(a / .9)) * .9 > .08) & (z > 12) & (z < 64) & (np.abs(z - 38) > 3))
        lower = lower * np.where(inset, 1.03, .97)[..., None]
        rail = np.array([176, 134, 92], np.float32)
        board = np.array([104, 70, 50], np.float32)
        c[:] = upper
        c = np.where((z < 72)[..., None], lower, c)
        c = np.where(((z >= 68) & (z < 74))[..., None], rail[None, None], c)
        c = np.where((z < 7)[..., None], board[None, None], c)
        ao = (1 - .22 * np.exp(-np.clip(z, 0, None) / 10)) * (1 - .2 * np.exp(-np.clip(a, 0, None) / .35))
        c = c * (tint * ao)[..., None]
        out[m, :3] = c[m]; out[m, 3] = 255
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')

def wall_caps(cv):
    cap = rgb('#8C6A50')
    for side in ('L', 'R'):
        for a0, da in segs(0, 15, 3):
            if side == 'L':
                pts = [P(0, a0, WH), P(0, a0 + da, WH), P(-.22, a0 + da, WH), P(-.22, a0, WH)]
            else:
                pts = [P(a0, 0, WH), P(a0 + da, 0, WH), P(a0 + da, -.22, WH), P(a0, -.22, WH)]
            cv.poly(pts, cap)
    cv.line([P(0, 0, 0), P(0, 0, WH)], (150, 120, 96, 120), .8)

# ---- cosas en la pared
def on_wall(side, a, z):
    return P(0, a, z) if side == 'L' else P(a, 0, z)

def wquad(side, a0, a1, z0, z1, inset=0.0):
    return [on_wall(side, a0, z0), on_wall(side, a1, z0), on_wall(side, a1, z1), on_wall(side, a0, z1)]

def window(cv, side, a0, a1, z0, z1, mode):
    frame = rgb('#F7F3EC'); fr_d = rgb('#C9BFAF')
    cv.poly(wquad(side, a0 - .1, a1 + .1, z0 - 6, z1 + 6), fr_d)
    cv.poly(wquad(side, a0 - .06, a1 + .06, z0 - 4, z1 + 4), frame)
    n = 40
    em = mode == 'n'
    for k in range(n):        # cielo en degradado
        t0, t1 = k / n, (k + 1) / n
        if mode == 'd':
            c = mix(rgb('#7EC3F2'), rgb('#D6EEFB'), t0)
        else:
            c = mix(rgb('#0E1638'), rgb('#25306A'), t0)
        cv.poly(wquad(side, a0, a1, z1 - (z1 - z0) * t1, z1 - (z1 - z0) * t0), c, emissive=em)
    W = a1 - a0
    # ciudad al fondo
    import random
    r = random.Random(int(a0 * 10) + (0 if side == 'L' else 99))
    x = a0
    while x < a1 - .05:
        bw = r.uniform(.18, .38); bh = r.uniform(10, 34)
        xe = min(a1, x + bw)
        bc = rgb('#A9C3DA') if mode == 'd' else rgb('#1A2144')
        cv.poly(wquad(side, x, xe, z0, z0 + bh), bc, emissive=em)
        if mode == 'n':
            for wy in range(int(z0 + 4), int(z0 + bh - 3), 5):
                for wx in np.arange(x + .04, xe - .04, .07):
                    if r.random() < .35:
                        cv.poly(wquad(side, wx, wx + .03, wy, wy + 2), rgb('#FFD98A'), emissive=True)
        x = xe + r.uniform(0, .05)
    if mode == 'd':
        for (cx_, cz, s) in ((a0 + W * .3, z1 - 18, 1.0), (a0 + W * .72, z1 - 34, .7)):
            for dx, dz, rr in ((0, 0, 6), (.16, 2, 7), (.33, 0, 5)):
                x_, y_ = on_wall(side, cx_ + dx * s, cz + dz)
                cv.ell(x_, y_, rr * s * 1.3, rr * s * .8, (255, 255, 255, 235))
    else:
        r2 = random.Random(int(a1 * 7))
        for _ in range(int(W * 9)):
            x_, y_ = on_wall(side, r2.uniform(a0 + .05, a1 - .05), r2.uniform(z0 + 40, z1 - 4))
            cv.ell(x_, y_, .7, .7, (255, 255, 240, 255), emissive=True)
        if side == 'R' and a0 > 8:
            x_, y_ = on_wall(side, a0 + W * .7, z1 - 22)
            cv.ell(x_, y_, 7, 7, rgb('#FFF3C4'), emissive=True)
            cv.ell(x_ + 3, y_ - 2, 6, 6, mix(rgb('#0E1638'), rgb('#25306A'), .2), emissive=True)
    # parteluces y alféizar
    mid = (a0 + a1) / 2
    cv.line([on_wall(side, mid, z0), on_wall(side, mid, z1)], frame, 2.2)
    cv.line([on_wall(side, a0, (z0 + z1) * .5 + 8), on_wall(side, a1, (z0 + z1) * .5 + 8)], frame, 2.2)
    cv.poly(wquad(side, a0 - .16, a1 + .16, z0 - 9, z0 - 5), rgb('#FFFFFF'))
    # brillo del vidrio (día)
    if mode == 'd':
        cv.glass([on_wall(side, a0 + .1, z1 - 10), on_wall(side, a0 + .35, z1 - 10), on_wall(side, a0 + .12, z0 + 30), on_wall(side, a0 - .05 + .1, z0 + 30)], (255, 255, 255, 60))

def sign_board(cv, side, a0, a1, z0, z1, col):
    cv.poly(wquad(side, a0 - .04, a1 + .04, z0 - 2, z1 + 2), shade(rgb('#3A2A22'), 1))
    cv.poly(wquad(side, a0, a1, z0, z1), shade(rgb(col), .52))
    cv.poly(wquad(side, a0, a1, z0, z0 + 3), rgb(col))
    SIGNS.append((side, a0, a1, z0 + 3, z1))

def frame_pic(cv, side, a0, a1, z0, z1, cols):
    cv.poly(wquad(side, a0, a1, z0, z1), rgb('#3A2E28'))
    cv.poly(wquad(side, a0 + .06, a1 - .06, z0 + 3, z1 - 3), rgb('#FBF7EF'))
    cv.poly(wquad(side, a0 + .14, a1 - .14, z0 + 7, z1 - 7), rgb(cols[0]))
    cv.poly(wquad(side, a0 + .14, a1 - .14, z0 + 7, (z0 + z1) / 2), rgb(cols[1]))
    x, y = on_wall(side, (a0 + a1) / 2 + .1, z0 + (z1 - z0) * .62)
    cv.ell(x, y, 5, 5, rgb(cols[2]))

def whiteboard(cv, side, a0, a1, z0, z1):
    cv.poly(wquad(side, a0 - .05, a1 + .05, z0 - 3, z1 + 3), rgb('#B7BDC6'))
    cv.poly(wquad(side, a0, a1, z0, z1), rgb('#FFFFFF'))
    cols = ['#FFD23F', '#FE7295', '#5FD39A', '#8FC7FF', '#FFB36B']
    k = 0
    for a in np.arange(a0 + .2, a1 - .35, .55):
        for z in (z1 - 14, z1 - 36):
            cv.poly(wquad(side, a, a + .35, z - 16, z), rgb(cols[k % 5])); k += 1
            cv.line([on_wall(side, a + .06, z - 6), on_wall(side, a + .28, z - 6)], (60, 60, 70, 150), .6)
    cv.line([on_wall(side, a0 + .2, z0 + 12), on_wall(side, a1 - .5, z0 + 14)], rgb('#4560EF'), 1.2)
    cv.poly(wquad(side, a0 + .1, a1 - .1, z0 - 7, z0 - 3), rgb('#9AA1AC'))

def clock(cv, side, a, z):
    x, y = on_wall(side, a, z)
    cv.ell(x, y, 11, 12, rgb('#3A2E28')); cv.ell(x, y, 9.5, 10.5, rgb('#FFFDF7'))
    for k in range(12):
        an = math.radians(k * 30)
        cv.line([(x + 7.5 * math.sin(an), y - 8.3 * math.cos(an)), (x + 8.6 * math.sin(an), y - 9.5 * math.cos(an))], rgb('#5A4A40'), .6)
    cv.line([(x, y), (x + 4, y - 5)], rgb('#2A2A2A'), 1.1); cv.line([(x, y), (x - 6, y + 1)], rgb('#2A2A2A'), .9)
    cv.ell(x, y, 1.2, 1.2, rgb('#E0482B'))

def sconce(cv, side, a, z, mode, lights):
    x, y = on_wall(side, a, z)
    cv.poly([(x - 2, y + 2), (x + 2, y + 2), (x + 2, y + 10), (x - 2, y + 10)], rgb('#8A6A3A'))
    c = rgb('#FFE7AE') if mode == 'n' else rgb('#FFF3D9')
    cv.poly([(x - 8, y - 8), (x + 8, y - 8), (x + 5, y + 3), (x - 5, y + 3)], c, outline=rgb('#C7A15A'), w=.6, emissive=(mode == 'n'))
    lights.append((x, y - 2, 70, (1.0, .78, .48), .9))

# ------------------------------------------------------------------ muebles
WOOD = '#B07A4E'
def desk(cv, pi, pj, face, hands, lit, mode, lights, extra=0):
    """Escritorio delante de la persona. face 'j': mira a +j (abajo-izq); 'i': a +i."""
    if face == 'j':
        i0, j0, di, dj = pi - .8, pj + .3, 1.6, .8
    else:
        i0, j0, di, dj = pi + .3, pj - .8, .8, 1.6
    top = rgb('#F2EEE8'); leg = rgb('#8C9099')
    # patas y faldón
    if face == 'j':
        box(cv, i0 + .05, j0 + .1, .08, .6, 0, 28, three(leg))
        box(cv, i0 + 1.47, j0 + .1, .08, .6, 0, 28, three(leg))
        box(cv, i0 + .1, j0 + .62, 1.4, .05, 8, 20, three(rgb('#D9D3CA')))
    else:
        box(cv, i0 + .1, j0 + .05, .6, .08, 0, 28, three(leg))
        box(cv, i0 + .1, j0 + 1.47, .6, .08, 0, 28, three(leg))
        box(cv, i0 + .62, j0 + .1, .05, 1.4, 8, 20, three(rgb('#D9D3CA')))
    box(cv, i0, j0, di, dj, 27, 3.2, three(top, 1, .82, .7))
    # monitor a un lado, girado hacia la persona: se ve su parte de atrás
    if face == 'j':
        mi, mj = pi - .55, pj + .5
        box(cv, mi - .08, mj, .16, .14, 30.2, 10, three(rgb('#5A5F6A')))
        box(cv, mi - .32, mj + .04, .64, .07, 36, 24, three(rgb('#3B3F48')))
        if lit:
            cv.line([P(mi - .32, mj + .04, 60), P(mi + .32, mj + .04, 60)], rgb('#9FE6FF'), 1.4, emissive=True)
            cv.line([P(mi - .32, mj + .04, 36), P(mi - .32, mj + .04, 60)], rgb('#9FE6FF'), 1.2, emissive=True)
            x, y = P(mi, mj - .3, 48); lights.append((x, y, 46, (.55, .85, 1.0), .9))
    else:
        mi, mj = pi + .5, pj - .55
        box(cv, mi, mj - .08, .14, .16, 30.2, 10, three(rgb('#5A5F6A')))
        box(cv, mi + .04, mj - .32, .07, .64, 36, 24, three(rgb('#3B3F48')))
        if lit:
            cv.line([P(mi + .04, mj - .32, 60), P(mi + .04, mj + .32, 60)], rgb('#9FE6FF'), 1.4, emissive=True)
            cv.line([P(mi + .04, mj - .32, 36), P(mi + .04, mj - .32, 60)], rgb('#9FE6FF'), 1.2, emissive=True)
            x, y = P(mi - .3, mj, 48); lights.append((x, y, 46, (.55, .85, 1.0), .9))
    # teclado, taza, papeles
    if face == 'j':
        box(cv, pi - .3, pj + .36, .6, .2, 30.2, 1.2, three(rgb('#E6E8EC')), edge=False)
        box(cv, pi + .45, pj + .55, .12, .12, 30.2, 5, three(rgb(['#E0482B', '#4560EF', '#2E8F7E', '#F2C14E'][extra % 4])), edge=False)
        box(cv, pi + .15, pj + .7, .35, .25, 30.2, .8, three(rgb('#FFFFFF')), edge=False)
    else:
        box(cv, pi + .36, pj - .3, .2, .6, 30.2, 1.2, three(rgb('#E6E8EC')), edge=False)
        box(cv, pi + .55, pj + .45, .12, .12, 30.2, 5, three(rgb(['#E0482B', '#4560EF', '#2E8F7E', '#F2C14E'][extra % 4])), edge=False)
        box(cv, pi + .7, pj + .15, .25, .35, 30.2, .8, three(rgb('#FFFFFF')), edge=False)
    if hands is not None:
        im, x, y = hands
        cv.sprite(im, x, y)

def office_chair(cv, pi, pj, face, col='#2F3340'):
    c = rgb(col)
    if face == 'j':
        bi, bj = pi, pj - .32
        box(cv, bi - .05, bj + .2, .1, .1, 0, 14, three(rgb('#6A6E78')), edge=False)
        box(cv, bi - .3, bj + .05, .6, .5, 14, 5, three(c))
        box(cv, bi - .3, bj - .05, .6, .12, 19, 34, three(c))
    elif face == 'i':
        bi, bj = pi - .32, pj
        box(cv, bi + .2, bj - .05, .1, .1, 0, 14, three(rgb('#6A6E78')), edge=False)
        box(cv, bi + .05, bj - .3, .5, .6, 14, 5, three(c))
        box(cv, bi - .05, bj - .3, .12, .6, 19, 34, three(c))
    else:   # de frente: respaldo detrás, en diagonal
        box(cv, pi - .42, pj - .42, .55, .55, 14, 5, three(c))
        box(cv, pi - .55, pj - .5, .14, .7, 19, 40, three(c))
        box(cv, pi - .5, pj - .55, .7, .14, 19, 40, three(c))

def cubicle_panel(cv, side_axis, a, b0, b1, col):
    """Mampara baja de tela entre puestos. side_axis 'i': panel en i=a de j=b0..b1."""
    c = rgb(col)
    if side_axis == 'i':
        box(cv, a - .04, b0, .08, b1 - b0, 0, 50, three(c))
        box(cv, a - .06, b0, .12, b1 - b0, 50, 2.5, three(rgb('#E9E4DC')))
    else:
        box(cv, b0, a - .04, b1 - b0, .08, 0, 50, three(c))
        box(cv, b0, a - .06, b1 - b0, .12, 50, 2.5, three(rgb('#E9E4DC')))

def glass_panel(cv, axis, a, b0, b1, h=92):
    """Tabique de vidrio con marco. axis 'i': plano i=a, de j=b0 a b1."""
    fr = three(rgb('#6E7480'))
    if axis == 'i':
        quad = [P(a, b0, 0), P(a, b1, 0), P(a, b1, h), P(a, b0, h)]
        cv.glass(quad, (190, 225, 240, 70))
        cv.glass([P(a, b0 + .15, h - 8), P(a, b0 + .45, h - 8), P(a, b0 + .2, 10), P(a, b0 - .1 + .15, 10)], (255, 255, 255, 70))
        box(cv, a - .03, b0, .06, b1 - b0, h - 2, 3, fr, edge=False)
        box(cv, a - .03, b0, .06, b1 - b0, 0, 4, fr, edge=False)
        for b in (b0, b1):
            box(cv, a - .03, b - .03, .06, .06, 0, h, fr, edge=False)
    else:
        quad = [P(b0, a, 0), P(b1, a, 0), P(b1, a, h), P(b0, a, h)]
        cv.glass(quad, (190, 225, 240, 70))
        cv.glass([P(b0 + .15, a, h - 8), P(b0 + .45, a, h - 8), P(b0 + .2, a, 10), P(b0 + .05, a, 10)], (255, 255, 255, 70))
        box(cv, b0, a - .03, b1 - b0, .06, h - 2, 3, fr, edge=False)
        box(cv, b0, a - .03, b1 - b0, .06, 0, 4, fr, edge=False)
        for b in (b0, b1):
            box(cv, b - .03, a - .03, .06, .06, 0, h, fr, edge=False)

def planter(cv, i0, j0, di, dj, seed=0):
    box(cv, i0, j0, di, dj, 0, 26, three(rgb('#E9E1D3')))
    box(cv, i0 + .05, j0 + .05, di - .1, dj - .1, 26, 1, three(rgb('#5A3E2C')), edge=False)
    import random
    r = random.Random(seed)
    n = int(max(di, dj) / .35)
    for k in range(n):
        t = (k + .5) / n
        ii = i0 + di * (t if di > dj else .5); jj = j0 + dj * (t if dj >= di else .5)
        x, y = P(ii, jj, 27)
        for _ in range(4):
            g = r.choice(['#3E8E4F', '#4FA65E', '#2F7A43', '#62B86E'])
            cv.ell(x + r.uniform(-6, 6), y - r.uniform(2, 11), r.uniform(4, 7), r.uniform(3, 5.5), rgb(g))
        cv.ell(x - 2, y - 9, 2.5, 1.6, rgb('#8FD69A'))

def plant(cv, i, j, big=True, seed=1):
    import random
    r = random.Random(seed)
    x, y = P(i, j)
    pr = 9 if big else 7
    ph = 22 if big else 16
    pot = rgb('#E8DDCC') if seed % 2 else rgb('#C9673F')
    cv.ell(x, y, pr, pr * .5, shade(pot, .7))
    cv.poly([(x - pr, y), (x + pr, y), (x + pr + 1, y - ph), (x - pr - 1, y - ph)], shade(pot, .9))
    cv.poly([(x, y + pr * .5), (x + pr, y), (x + pr + 1, y - ph), (x, y - ph + pr * .5)], shade(pot, .78))
    cv.ell(x, y - ph, pr + 1, (pr + 1) * .5, shade(pot, 1.05))
    cv.ell(x, y - ph, pr - 1, (pr - 1) * .45, rgb('#5A3E2C'))
    top = y - ph
    H = 46 if big else 28
    greens = ['#2F7A43', '#3E8E4F', '#4FA65E', '#62B86E']
    for k in range(16 if big else 10):
        a = r.uniform(-1.3, 1.3)
        L = r.uniform(H * .5, H)
        tx, ty = x + math.sin(a) * L * .6, top - math.cos(a) * L * .9
        cv.line([(x, top), ((x + tx) / 2, (top + ty) / 2 - 3)], rgb('#2F6B3A'), .8)
        g = rgb(greens[min(3, int((ty - (top - H)) / H * 4) if False else r.randrange(4))])
        ang = math.atan2(ty - top, tx - x)
        pts = []
        for t in np.linspace(0, math.pi, 10):
            w = math.sin(t) * (7 if big else 5)
            px = x + (tx - x) * (t / math.pi) * 1.0
            py = top + (ty - top) * (t / math.pi)
            pts.append((px + math.cos(ang + math.pi / 2) * w, py + math.sin(ang + math.pi / 2) * w))
        for t in np.linspace(math.pi, 0, 10):
            w = math.sin(t) * (2 if big else 1.5)
            px = x + (tx - x) * (t / math.pi); py = top + (ty - top) * (t / math.pi)
            pts.append((px - math.cos(ang + math.pi / 2) * w, py - math.sin(ang + math.pi / 2) * w))
        cv.poly(pts, g, outline=shade(g, .7), w=.5)
        cv.line([(x + (tx - x) * .25, top + (ty - top) * .25), (x + (tx - x) * .85, top + (ty - top) * .85)], shade(g, 1.25), .5)

def floor_lamp(cv, i, j, mode, lights):
    x, y = P(i, j)
    cv.ell(x, y, 7, 3.5, rgb('#3A3A40'))
    cv.line([(x, y - 2), (x, y - 92)], rgb('#4A4A52'), 1.6)
    c = rgb('#FFE2A6') if mode == 'n' else rgb('#F3E6CC')
    cv.poly([(x - 9, y - 112), (x + 9, y - 112), (x + 13, y - 90), (x - 13, y - 90)], c, outline=rgb('#C9A86A'), w=.6, emissive=(mode == 'n'))
    cv.ell(x, y - 90, 13, 3, shade(c, .9), emissive=(mode == 'n'))
    lights.append((x, y - 60, 105, (1.0, .78, .48), .7))

def rug(cv, i0, j0, i1, j1, col, border=None):
    c = rgb(col); b = rgb(border) if border else shade(c, .78)
    cv.poly([P(i0, j0), P(i1, j0), P(i1, j1), P(i0, j1)], b)
    e = .14
    cv.poly([P(i0 + e, j0 + e), P(i1 - e, j0 + e), P(i1 - e, j1 - e), P(i0 + e, j1 - e)], c)
    e2 = .26
    pts = [P(i0 + e2, j0 + e2), P(i1 - e2, j0 + e2), P(i1 - e2, j1 - e2), P(i0 + e2, j1 - e2)]
    cv.line(pts + [pts[0]], shade(c, 1.12), .8)

def sofa(cv, i0, j0, di, dj, col, face):
    c = rgb(col)
    if face == 'i':   # respaldo en i0, mira a +i
        box(cv, i0, j0, di, dj, 4, 14, three(c))
        box(cv, i0 - .02, j0, .28, dj, 18, 22, three(shade(c, 1.05)))
        box(cv, i0, j0 - .02, di, .26, 18, 10, three(shade(c, .95)))
        box(cv, i0, j0 + dj - .24, di, .26, 18, 10, three(shade(c, .95)))
        n = int(dj / .8)
        for k in range(n):
            box(cv, i0 + .28, j0 + .26 + k * (dj - .52) / n, di - .32, (dj - .52) / n - .04, 18, 4, three(shade(c, 1.1)))
    else:
        box(cv, i0, j0, di, dj, 4, 14, three(c))
        box(cv, i0, j0 - .02, di, .28, 18, 22, three(shade(c, 1.05)))
        box(cv, i0 - .02, j0, .26, dj, 18, 10, three(shade(c, .95)))
        box(cv, i0 + di - .24, j0, .26, dj, 18, 10, three(shade(c, .95)))
        n = int(di / .8)
        for k in range(n):
            box(cv, i0 + .26 + k * (di - .52) / n, j0 + .28, (di - .52) / n - .04, dj - .32, 18, 4, three(shade(c, 1.1)))

def bookshelf(cv, i0, j0, di, dj, h=70):
    box(cv, i0, j0, di, dj, 0, h, three(rgb('#8A5A36')))
    import random
    r = random.Random(int(i0 * 13 + j0))
    cols = ['#E0482B', '#4560EF', '#2E8F7E', '#F2C14E', '#FE7295', '#7F86C9', '#E9E1D3']
    if dj < di:   # cara visible +j
        for z in (8, 30, 52):
            cv.poly([P(i0 + .05, j0 + dj, z), P(i0 + di - .05, j0 + dj, z), P(i0 + di - .05, j0 + dj, z + 18), P(i0 + .05, j0 + dj, z + 18)], rgb('#4A2E1C'))
            a = i0 + .08
            while a < i0 + di - .12:
                w = r.uniform(.06, .12); hh = r.uniform(12, 17)
                cv.poly([P(a, j0 + dj, z), P(a + w, j0 + dj, z), P(a + w, j0 + dj, z + hh), P(a, j0 + dj, z + hh)], rgb(r.choice(cols)))
                a += w + .01
    else:
        for z in (8, 30, 52):
            cv.poly([P(i0 + di, j0 + .05, z), P(i0 + di, j0 + dj - .05, z), P(i0 + di, j0 + dj - .05, z + 18), P(i0 + di, j0 + .05, z + 18)], rgb('#4A2E1C'))
            a = j0 + .08
            while a < j0 + dj - .12:
                w = r.uniform(.06, .12); hh = r.uniform(12, 17)
                cv.poly([P(i0 + di, a, z), P(i0 + di, a + w, z), P(i0 + di, a + w, z + hh), P(i0 + di, a, z + hh)], rgb(r.choice(cols)))
                a += w + .01

def big_table(cv, mode, lights):
    box(cv, 8.6, 8.6, .8, .8, 0, 24, three(rgb('#5A3A26')))
    box(cv, 7.8, 7.8, 2.4, 2.4, 24, 5, three(rgb('#8A5532')))
    # cosas sobre la mesa
    box(cv, 8.2, 8.4, .5, .35, 29, 1, three(rgb('#FFFFFF')), edge=False)
    box(cv, 8.25, 8.45, .5, .35, 30, 1, three(rgb('#F3F3F3')), edge=False)
    box(cv, 9.4, 8.1, .5, .3, 29, 1.6, three(rgb('#2B2F38')))
    box(cv, 9.42, 8.12, .46, .26, 30.6, .4, three(rgb('#7FD1FF')), edge=False, emissive=(mode == 'n'))
    box(cv, 9.6, 9.6, .14, .14, 29, 6, three(rgb('#F2F2F2')), edge=False)
    plant_small = P(8.4, 9.7, 29)
    cv.ell(plant_small[0], plant_small[1], 5, 2.5, rgb('#E8DDCC'))
    for dx, dy in ((-3, -5), (2, -7), (0, -10), (4, -4)):
        cv.ell(plant_small[0] + dx, plant_small[1] + dy, 4, 3, rgb('#4FA65E'))
    # lámpara de mesa
    x, y = P(9.85, 8.2, 29)
    cv.line([(x, y), (x, y - 20)], rgb('#3A3A40'), 1.2)
    c = rgb('#FFE2A6') if mode == 'n' else rgb('#F3E6CC')
    cv.poly([(x - 6, y - 30), (x + 6, y - 30), (x + 8, y - 18), (x - 8, y - 18)], c, outline=rgb('#C9A86A'), w=.5, emissive=(mode == 'n'))
    lights.append((x, y - 10, 110, (1.0, .78, .48), 1.0))

def coffee_bar(cv, mode, lights):
    box(cv, 11.0, 15.0, .8, 2.8, 0, 34, three(rgb('#2F7F7A')))
    box(cv, 10.95, 14.95, .9, 2.9, 34, 3, three(rgb('#F2EEE8')))
    box(cv, 11.15, 15.3, .5, .55, 37, 20, three(rgb('#3B3F48')))
    box(cv, 11.65, 15.4, .05, .35, 44, 8, three(rgb('#9AA1AC')), edge=False)
    x, y = P(11.7, 15.55, 52); cv.ell(x, y, 1.4, 1.4, rgb('#FF6A5A'), emissive=True)
    for k, cc in enumerate(('#FFFFFF', '#E0482B', '#FFFFFF')):
        box(cv, 11.35, 16.3 + k * .3, .14, .14, 37, 6, three(rgb(cc)), edge=False)
    box(cv, 11.2, 17.2, .45, .4, 37, 12, three(rgb('#E9E1D3')))
    for jj in (15.6, 16.6, 17.5):
        box(cv, 12.2, jj - .2, .1, .1, 0, 26, three(rgb('#4A4A52')), edge=False)
        box(cv, 12.0, jj - .4, .45, .45, 26, 4, three(rgb('#E8792F')))

def tv(cv, mode, lights):
    """Pantalla de métricas de Análisis, sobre su vidrio (cara +j visible)."""
    j = 13.55
    box(cv, 7.2, j - .1, 2.0, .08, 34, 46, three(rgb('#23262E')))
    em = mode == 'n'
    scr = [P(7.3, j - .02, 38), P(9.1, j - .02, 38), P(9.1, j - .02, 76), P(7.3, j - .02, 76)]
    cv.poly(scr, rgb('#F7F9FC') if not em else rgb('#16203E'), emissive=em)
    hs = [14, 22, 18, 28, 32]
    for k, hh in enumerate(hs):
        a = 7.45 + k * .32
        col = rgb('#6F78D6') if k < 4 else rgb('#5FD39A')
        cv.poly([P(a, j - .02, 42), P(a + .2, j - .02, 42), P(a + .2, j - .02, 42 + hh), P(a, j - .02, 42 + hh)], col, emissive=em)
    if em:
        x, y = P(8.2, j + .4, 50); lights.append((x, y, 70, (.6, .7, 1.0), .8))
    box(cv, 8.1, j - .2, .2, .2, 0, 34, three(rgb('#4A4A52')), edge=False)

def water_cooler(cv, i, j):
    box(cv, i, j, .4, .4, 0, 34, three(rgb('#F2F4F7')))
    x, y = P(i + .2, j + .2, 34)
    cv.ell(x, y - 10, 8, 12, (150, 205, 240, 230))
    cv.ell(x - 3, y - 14, 2, 5, (255, 255, 255, 150))

# ------------------------------------------------------------------ personajes
SKIN = ['#F7D7BA', '#EDB98F', '#CF9165', '#A0643E', '#6E4229']
OUTC = (58, 40, 36, 255)

class Pen:
    def __init__(self, im): self.d = ImageDraw.Draw(im, 'RGBA')
    @staticmethod
    def p(x, y): return (x * SS, y * SS)
    def poly(self, pts, fill): self.d.polygon([self.p(*q) for q in pts], fill=fill)
    def ell(self, x0, y0, x1, y1, fill): self.d.ellipse([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=fill)
    def rr(self, x0, y0, x1, y1, r, fill): self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=r * SS, fill=fill)
    def line(self, pts, fill, w=1.0, cap=True):
        q = [self.p(*a) for a in pts]; ww = max(1, int(round(w * SS)))
        self.d.line(q, fill=fill, width=ww, joint='curve')
        if cap:
            for a in (q[0], q[-1]):
                r = ww / 2; self.d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=fill)
    def arc(self, x0, y0, x1, y1, a0, a1, fill, w=1.0):
        self.d.arc([x0 * SS, y0 * SS, x1 * SS, y1 * SS], a0, a1, fill=fill, width=max(1, int(round(w * SS))))
    def chord(self, x0, y0, x1, y1, a0, a1, fill):
        self.d.chord([x0 * SS, y0 * SS, x1 * SS, y1 * SS], a0, a1, fill=fill)
    def limb(self, a, b, r, fill):
        """Brazo o pierna: segmento grueso con puntas redondas."""
        self.line([a, b], fill, r * 2)

def outlined(im, t=1.0):
    a = im.split()[3]
    k = int(round(t * SS)) * 2 + 1
    big = a.filter(ImageFilter.MaxFilter(k))
    o = Image.new('RGBA', im.size, OUTC); o.putalpha(big)
    o.alpha_composite(im)
    return o

def person(look, pose, turn):
    """Persona de cuerpo entero, cabeza grande, vista 3/4 mirando a la izquierda de la
    pantalla (turn=-1) o de frente (turn=0). Para mirar a la derecha se refleja.
    Devuelve (cuerpo, manos o None). Ancla: (32, 104) = suelo bajo la cadera."""
    Wd, Hd = 64, 112
    im = Image.new('RGBA', (Wd * SS, Hd * SS), (0, 0, 0, 0))
    d = Pen(im)
    sk = rgb(SKIN[look['skin']]); skd = shade(sk, .86); skdd = shade(sk, .7)
    hc = rgb(look['hair_c']); hd = shade(hc, .68); hl = mix(hc, (255, 240, 220), .38)
    tc = rgb(look['top']); td = shade(tc, .8); tl = mix(tc, (255, 255, 255), .18)
    pc = rgb(look['pants']); pd = shade(pc, .78)
    shoe = rgb(look.get('shoes', '#2A2A30'))
    style = look.get('style', 'tee'); hair = look['hair']
    f = -2.6 if turn else 0.0
    seated = pose in ('sit', 'desk')
    oy = 14 if seated else 4
    hx, hy = 32 + (f * .3), 22 + oy
    AY = 104
    # --- pelo de atrás
    if hair == 'long':
        d.rr(hx - 20, hy - 10, hx + 20, hy + 32, 12, hd)
    if hair == 'pony':
        d.ell(hx + 10, hy - 6, hx + 24, hy + 22, hd); d.ell(hx + 12, hy - 4, hx + 21, hy + 16, hc)
    if hair == 'bob':
        d.rr(hx - 20, hy - 12, hx + 20, hy + 14, 12, hd)
    if style == 'hoodie':
        d.ell(22, 38 + oy, 44, 52 + oy, td)
    # --- piernas
    if pose == 'stand':
        d.limb((28, 74), (27, 96), 4.6, pc)
        d.limb((37, 74), (38, 95), 4.6, pd)
        d.line([(27.5, 80), (27, 94)], shade(pc, .85), .6)
        d.ell(20.5, 94, 31.5, 102.5, shoe); d.ell(33.5, 93, 44, 101, shade(shoe, .85))
        d.ell(22.5, 95, 27, 97.5, (255, 255, 255, 60))
    else:
        hipy = 84 + (oy - 14)
        if turn:
            d.limb((36, hipy), (28, hipy + 8), 5, pd); d.limb((28, hipy + 8), (27, 101), 4.2, pd)
            d.ell(20, 98, 31, 105, shade(shoe, .85))
            d.limb((28, hipy - 2), (19, hipy + 5), 5, pc); d.limb((19, hipy + 5), (18, 99), 4.2, pc)
            d.ell(10, 96, 22, 103, shoe)
        else:
            d.limb((27, hipy), (25, hipy + 9), 5, pc); d.limb((25, hipy + 9), (25, 100), 4.2, pc)
            d.limb((37, hipy), (39, hipy + 9), 5, pd); d.limb((39, hipy + 9), (39, 100), 4.2, pd)
            d.ell(19, 97, 30, 104, shoe); d.ell(34, 97, 45, 104, shade(shoe, .85))
    # --- brazo de atrás (derecha de la pantalla)
    sy = 45 + oy
    if pose != 'desk':
        sl = tc if style in ('suit', 'hoodie', 'collar') else sk
        d.limb((44, sy + 5), (46, sy + 22), 4.2, shade(tc, .72))
        d.limb((46, sy + 14), (46.5, sy + 24), 3.8, shade(sl, .8) if sl == sk else shade(tc, .72))
        d.ell(42.5, sy + 22, 50, sy + 29, skd)
    else:
        d.limb((44, sy + 5), (41, sy + 18), 4.2, shade(tc, .72))
    # --- torso
    d.rr(18, sy, 46, sy + 30, 9, td)
    d.rr(18, sy, 41.5 if turn else 44, sy + 29, 9, tc)
    if turn == 0:
        d.rr(41, sy + 2, 46, sy + 28, 4, td)
    # pliegues
    d.arc(22, sy + 14, 34, sy + 26, 200, 300, td, .7)
    d.arc(30, sy + 18, 40, sy + 30, 210, 290, td, .7)
    d.line([(19.5, sy + 27), (44, sy + 27)], shade(tc, .74), .6, cap=False)
    if style == 'stripes':
        for k in range(4):
            yy = sy + 7 + k * 6
            d.line([(19.2, yy), (45, yy)], tl if k % 2 == 0 else (255, 255, 255, 170), 1.6, cap=False)
    if style == 'suit':
        d.poly([(27.5, sy), (36.5, sy), (32, sy + 15)], rgb('#F4F4F2'))
        d.poly([(31, sy + 2), (33, sy + 2), (34, sy + 12), (32, sy + 15), (30, sy + 12)], rgb('#C0392B'))
        d.poly([(24, sy + 1), (28, sy), (31.5, sy + 16), (27, sy + 9)], shade(tc, 1.25))
        d.poly([(40, sy + 1), (36, sy), (32.5, sy + 16), (37, sy + 9)], shade(tc, 1.1))
        for yy in (sy + 19, sy + 24):
            d.ell(31.2, yy, 32.8, yy + 1.6, shade(tc, 1.4))
    elif style == 'vest':
        d.rr(18, sy, 46, sy + 30, 9, rgb('#F4F1EA'))
        d.poly([(19, sy + 4), (28, sy + 2), (32, sy + 16), (36, sy + 2), (45, sy + 4), (45, sy + 28), (19, sy + 28)], tc)
        d.poly([(39, sy + 4), (45, sy + 4), (45, sy + 28), (40, sy + 28)], td)
        for yy in (sy + 18, sy + 23):
            d.ell(31.4, yy, 32.8, yy + 1.4, shade(tc, .6))
    elif style == 'collar':
        d.poly([(25.5, sy - .5), (32, sy + 4), (28.5, sy + 7)], tl)
        d.poly([(38.5, sy - .5), (32, sy + 4), (35.5, sy + 7)], shade(tl, .95))
        d.line([(32, sy + 4), (32, sy + 28)], td, .6, cap=False)
        for yy in (sy + 10, sy + 16, sy + 22):
            d.ell(32.6, yy, 33.8, yy + 1.2, (255, 255, 255, 220))
    elif style == 'hoodie':
        d.line([(29, sy + 3), (28.5, sy + 11)], (255, 255, 255, 230), .8)
        d.line([(35, sy + 3), (35.5, sy + 11)], (255, 255, 255, 230), .8)
        d.rr(23, sy + 17, 39, sy + 26, 3, td)
    else:   # tee
        d.chord(26, sy - 4, 38, sy + 5, 0, 180, skd)
        d.arc(25.5, sy - 4.5, 38.5, sy + 5.5, 10, 170, td, .8)
    # --- cuello y cabeza
    d.rr(28, hy + 12, 36, hy + 22, 3, skd)
    d.ell(hx - 17, hy - 18, hx + 17, hy + 17, skd)
    if turn:
        d.ell(hx - 17, hy - 18, hx + 13, hy + 15, sk)
    else:
        d.ell(hx - 16, hy - 18, hx + 16, hy + 14, sk)
    # orejas
    if turn:
        d.ell(hx + 12, hy - 1, hx + 19, hy + 9, skd); d.ell(hx + 13.5, hy + 1, hx + 17, hy + 7, skdd)
    else:
        for s_ in (-1, 1):
            d.ell(hx + s_ * 17 - 3, hy - 1, hx + s_ * 17 + 3, hy + 8, skd)
    # cara
    eye = rgb(look.get('eye', '#2B1D16'))
    exs = (hx - 7 + f, hx + 5 + f * .8)
    ey = hy + 3
    for k, ex in enumerate(exs):
        sq = .86 if (turn and k == 1) else 1.0
        d.ell(ex - 2.7 * sq, ey - 3.2, ex + 2.7 * sq, ey + 3.2, (255, 255, 255, 255))
        d.ell(ex - 2.1 * sq + f * .2, ey - 2.4, ex + 1.9 * sq + f * .2, ey + 3.0, eye)
        d.ell(ex - .9 + f * .2, ey - 1.9, ex + .5 + f * .2, ey - .5, (255, 255, 255, 255))
        d.arc(ex - 3.1, ey - 3.6, ex + 3.1, ey + 3.4, 195, 345, rgb('#2A1A14'), .9)
        bc = hd if hair not in ('buzz',) else shade(hc, .6)
        d.line([(ex - 3.0, ey - 6.2), (ex + 2.6, ey - 6.9)], bc, 1.4)
    d.ell(exs[0] - 3.5, ey + 4.5, exs[0] + 1.5, ey + 7.2, (240, 120, 110, 80))
    d.ell(exs[1] - 1.2, ey + 4.5, exs[1] + 3.5, ey + 7.2, (240, 120, 110, 70))
    nx = hx - 1 + f * 1.1
    d.line([(nx + .5, ey + 3), (nx - .8, ey + 6.2), (nx + 1.2, ey + 6.6)], skdd, .8)
    mx = hx - 1 + f
    if look.get('mouth') == 'open':
        d.chord(mx - 3.5, ey + 7.5, mx + 3.5, ey + 13, 0, 180, rgb('#7A2E2A'))
        d.chord(mx - 2.6, ey + 7.6, mx + 2.6, ey + 10, 0, 180, (255, 255, 255, 255))
    else:
        d.arc(mx - 3.6, ey + 6, mx + 3.6, ey + 11.5, 25, 155, rgb('#8E3B32'), 1.1)
    # barba
    if look.get('beard'):
        d.chord(hx - 16, hy - 6, hx + (13 if turn else 16), hy + 17, 15, 165, hc)
        d.chord(hx - 15.5, hy - 5, hx + (12.5 if turn else 15.5), hy + 16, 15, 165, shade(hc, 1.1))
        d.ell(mx - 4, ey + 6.5, mx + 4, ey + 11, sk)
        d.poly([(mx - 5, ey + 6.5), (mx + 4.5, ey + 6.5), (mx + 3, ey + 8.4), (mx - 3.5, ey + 8.4)], hc)
        d.arc(mx - 3, ey + 7.5, mx + 3, ey + 11, 25, 155, rgb('#8E3B32'), 1.0)
    # --- pelo de delante
    hair_front(d, hair, hx, hy, hc, hd, hl, turn, look)
    if look.get('glasses'):
        gc = rgb('#1E1E24')
        for ex in exs:
            d.d.rounded_rectangle([(ex - 4.2) * SS, (ey - 3.8) * SS, (ex + 4.2) * SS, (ey + 3.8) * SS], radius=1.6 * SS, outline=gc, width=int(1.0 * SS))
        d.line([(exs[0] + 4.2, ey - 1), (exs[1] - 4.2, ey - 1)], gc, .9)
        d.line([(exs[1] + 4.2, ey - 1.5), (hx + 14, ey - 2.5)], gc, .9)
        d.line([(exs[0] - 3, ey - 3), (exs[0] - 1, ey - 3)], (255, 255, 255, 140), .6)
    if look.get('headset'):
        hs = rgb('#2A2A30')
        d.arc(hx - 18, hy - 22, hx + 18, hy + 14, 195, 345, hs, 2.0)
        d.ell(hx + 12, hy - 1, hx + 20, hy + 10, hs); d.ell(hx + 13.5, hy + 1, hx + 17.5, hy + 6, shade(hs, 1.6))
        d.line([(hx + 14, hy + 8), (hx + 6, hy + 13), (mx + 4, ey + 9)], hs, 1.0)
        d.ell(mx + 2.5, ey + 7.8, mx + 5.5, ey + 10.4, hs)
    # --- brazo delantero (izquierda de la pantalla)
    hands = None
    if pose != 'desk':
        sl = tc if style in ('suit', 'hoodie', 'collar') else sk
        d.limb((20, sy + 5), (17.5, sy + 15), 4.4, tc)
        d.limb((17.5, sy + 13), (17, sy + 24), 3.9, sl if sl != sk else sk)
        if sl == sk:
            d.limb((20, sy + 5), (18.5, sy + 11), 4.5, tc)
        d.ell(13.5, sy + 22, 21, sy + 29.5, sk)
        d.line([(15, sy + 26.5), (19, sy + 27.5)], skd, .5)
    else:
        d.limb((20, sy + 5), (19, sy + 16), 4.4, tc)
        hands = Image.new('RGBA', im.size, (0, 0, 0, 0)); h = Pen(hands)
        sl = tc if style in ('suit', 'hoodie', 'collar') else sk
        # antebrazos hacia el teclado, apoyados en la mesa
        h.limb((37, sy + 18), (27.5, AY - 21), 3.9, shade(sl, .9))
        h.limb((19, sy + 15), (12, AY - 29), 3.9, sl)
        if sl != sk:
            h.ell(23.5, AY - 25, 31.5, AY - 18, skd)
            h.ell(8, AY - 33, 16, AY - 26, sk)
        else:
            h.ell(23.5, AY - 25, 31.5, AY - 18, skd)
            h.ell(8, AY - 33, 16, AY - 26, sk)
        h.line([(25, AY - 20), (29.5, AY - 19.5)], skdd, .5)
        h.line([(9.5, AY - 28), (14, AY - 27.5)], skdd, .5)
        hands = outlined(hands, .8)
    return outlined(im, 1.0), hands

def hair_front(d, hair, hx, hy, hc, hd, hl, turn, look):
    sh = -2 if turn else 0
    if hair == 'cap':
        cc = rgb(look.get('cap_c', '#2C4A8A'))
        d.poly(arc_pts(hx, hy - 2, 18.5, 18, 180, 360), cc)
        d.poly([(hx - 18.5, hy - 2), (hx + 18.5, hy - 2), (hx + 17, hy + 1), (hx - 17, hy + 1)], shade(cc, .8))
        d.poly([(hx - 10 + sh * 3, hy - 3), (hx - 27 + sh * 2, hy), (hx - 25 + sh * 2, hy + 3.5), (hx - 8 + sh * 3, hy + 1.5)], shade(cc, .75))
        d.arc(hx - 13, hy - 18, hx + 5, hy - 4, 200, 260, shade(cc, 1.35), 1.6)
        d.ell(hx - 1.5, hy - 21, hx + 1.5, hy - 18.5, shade(cc, 1.3))
        d.poly([(hx + 14, hy - 1), (hx + 18.5, hy - 2), (hx + 18, hy + 6), (hx + 15, hy + 4)], hc)
        return
    if hair == 'curly':
        pts = arc_pts(hx, hy - 2, 18, 18.5, 170, 370, 12)
        d.poly(arc_pts(hx, hy - 1, 18.5, 19, 180, 360) + [(hx + 17, hy - 3), (hx - 17, hy - 3)], hc)
        for k, (x, y) in enumerate(pts):
            d.ell(x - 5.2, y - 5.2, x + 5.2, y + 5.2, hc if k % 2 else hd)
        for x, y in pts[2:9:2]:
            d.arc(x - 3, y - 3, x + 3, y + 3, 200, 280, hl, 1.1)
        for x in (hx - 12, hx - 5, hx + 2, hx + 9):
            d.ell(x - 4.5, hy - 12, x + 4.5, hy - 4, hc)
        return
    top = arc_pts(hx, hy - 1, 18.5, 19.5, 180, 360)
    if hair == 'buzz':
        d.poly(arc_pts(hx, hy - 1, 17.6, 18.6, 185, 355) + [(hx + 15, hy - 9), (hx - 15, hy - 9)], hd)
        d.arc(hx - 12, hy - 18, hx + 4, hy - 8, 200, 260, shade(hc, 1.15), 1.2)
        return
    if hair == 'spiky':
        spikes = []
        for k in range(7):
            a = 195 + k * 25
            x0, y0 = hx + 18 * math.cos(math.radians(a)), hy - 1 + 19 * math.sin(math.radians(a))
            x1, y1 = hx + 25 * math.cos(math.radians(a + 12)), hy - 1 + 26 * math.sin(math.radians(a + 12))
            spikes += [(x0, y0), (x1, y1)]
        d.poly(spikes + [(hx + 17, hy - 4), (hx + 6, hy - 9), (hx - 4, hy - 6), (hx - 17, hy - 4)], hc)
        d.poly(top + [(hx + 17, hy - 4), (hx - 17, hy - 4)], hc)
        d.arc(hx - 14, hy - 20, hx + 6, hy - 6, 200, 255, hl, 1.6)
        return
    fr = [(hx + 18.4, hy - 1), (hx + 12, hy - 8), (hx + 5, hy - 6.5), (hx - 1, hy - 11), (hx - 8, hy - 7), (hx - 14, hy - 4), (hx - 18.4, hy + 1)]
    if turn:
        fr = [(hx + 18.4, hy - 1), (hx + 10, hy - 7), (hx + 2, hy - 9), (hx - 6, hy - 6), (hx - 13, hy - 1), (hx - 18.4, hy + 3)]
    side_l = side_r = []
    if hair in ('long', 'bob'):
        L = 22 if hair == 'long' else 12
        side_r = [(hx + 19.5, hy + 4), (hx + 19, hy + L), (hx + 13, hy + L - 3), (hx + 14, hy + 2)]
        side_l = [(hx - 19.5, hy + 4), (hx - 19, hy + L), (hx - 14, hy + L - 4), (hx - 15, hy)]
    d.poly(top + fr, hc)
    if side_r: d.poly(side_r, shade(hc, .85))
    if side_l: d.poly(side_l, hc)
    # mechones y brillo
    d.line([(hx - 3, hy - 18), (hx - 7, hy - 8)], hd, .7)
    d.line([(hx + 5, hy - 18), (hx + 3, hy - 9)], hd, .7)
    d.line([(hx + 12, hy - 14), (hx + 13, hy - 7)], hd, .7)
    d.arc(hx - 15, hy - 19, hx + 4, hy - 4, 200, 255, hl, 1.8)
    d.arc(hx - 4, hy - 20, hx + 12, hy - 8, 240, 280, shade(hl, 1.05), 1.1)
    if hair == 'bun':
        d.ell(hx - 1, hy - 28, hx + 13, hy - 15, hc)
        d.arc(hx + 1, hy - 26, hx + 9, hy - 18, 200, 270, hl, 1.4)
        d.line([(hx + 1, hy - 17), (hx + 11, hy - 18)], hd, .8)
    if hair == 'pony':
        d.ell(hx + 12, hy - 8, hx + 17, hy - 3, rgb('#E0482B'))

# ------------------------------------------------------------------ equipo
#  nombre, zona, (i, j), mira ('j','i','f'), postura, aspecto, estado, qué hace, tarea
TEAM = [
    ('Guionista', 'Guion', (0.9, 1.35), 'i', 'desk', dict(skin=1, hair='bob', hair_c='#6B3A1E', top='#E0482B', pants='#2F3A5A', style='tee'), 'work', 'Escribe lo que vas a decir en cada video.', '2 guiones para el lunes'),
    ('Experto en historias', 'Guion', (0.9, 3.3), 'i', 'desk', dict(skin=3, hair='curly', hair_c='#1E1410', top='#2E8F7E', pants='#3A3A40', style='tee', mouth='open'), 'free', 'Hace que tus videos enganchen desde el inicio.', 'Sin tareas ahora'),
    ('Editor de video', 'Edición', (0.9, 6.1), 'i', 'desk', dict(skin=0, hair='cap', hair_c='#5A3A22', cap_c='#2C4A8A', top='#3A3F4A', pants='#1F2330', style='hoodie', headset=True), 'work', 'Corta y arma tus videos.', 'Cortando «Brackets: 5 dudas»'),
    ('Director de edición', 'Edición', (0.9, 8.0), 'i', 'desk', dict(skin=2, hair='short', hair_c='#2A1A12', top='#F07A2A', pants='#2F3A5A', style='collar'), 'free', 'Revisa el ritmo y el estilo de cada edición.', 'Sin tareas ahora'),
    ('Diseño de carruseles', 'Edición', (0.9, 9.9), 'i', 'desk', dict(skin=1, hair='pony', hair_c='#C9902E', top='#8F98D6', pants='#2A2A30', style='stripes'), 'free', 'Arma tus carruseles de Instagram.', 'Sin tareas ahora'),
    ('Diseñador', 'Edición', (0.9, 11.8), 'i', 'desk', dict(skin=4, hair='buzz', hair_c='#141010', top='#FE7295', pants='#E9E1D3', style='tee', mouth='open'), 'free', 'Hace portadas y piezas gráficas.', 'Listo para tu próxima portada'),
    ('Banco de ideas', 'Inteligencia', (5.0, 0.9), 'j', 'desk', dict(skin=0, hair='bun', hair_c='#8A3B1E', top='#4560EF', pants='#2A2A30', style='tee'), 'free', 'Guarda tus ideas para que no se pierdan.', '24 ideas guardadas'),
    ('Referenciador', 'Inteligencia', (6.85, 0.9), 'j', 'desk', dict(skin=2, hair='spiky', hair_c='#1A1A1A', top='#BF834D', pants='#3A3A40', style='hoodie'), 'free', 'Busca videos de otros que te sirvan de ejemplo.', 'Sin tareas ahora'),
    ('Viralidad', 'Inteligencia', (8.7, 0.9), 'j', 'desk', dict(skin=1, hair='long', hair_c='#2A1A12', top='#E8457A', pants='#2F3A5A', style='tee'), 'work', 'Mira qué temas están creciendo hoy.', 'Revisando tendencias de salud dental'),
    ('Estratega digital', 'Inteligencia', (10.55, 0.9), 'j', 'desk', dict(skin=3, hair='short', hair_c='#141010', top='#5FD39A', pants='#24242A', style='collar', glasses=True), 'free', 'Arma el plan de cada mes.', 'El plan de enero ya está listo'),
    ('Actualizaciones', 'Inteligencia', (12.4, 0.9), 'j', 'desk', dict(skin=0, hair='short', hair_c='#D9B25A', top='#7A6FD0', pants='#3A3A40', style='stripes', mouth='open'), 'free', 'Te avisa de cambios en las redes.', 'Sin tareas ahora'),
    ('Director', 'Dirección', (7.05, 7.05), 'f', 'sit', dict(skin=2, hair='short', hair_c='#1A1210', top='#23283A', pants='#23283A', style='suit', beard=True), 'boss', 'Coordina al equipo y habla contigo.', 'Toca para hablar con él'),
    ('Director creativo', 'Dirección', (7.2, 10.95), 'f', 'sit', dict(skin=0, hair='long', hair_c='#B0381E', top='#FE7295', pants='#2A2A30', style='vest', mouth='open'), 'free', 'Cuida que todo se vea como tu marca.', 'Las portadas de la semana ya están aprobadas'),
    ('Project manager', 'Dirección', (10.95, 7.2), 'f', 'sit', dict(skin=4, hair='bob', hair_c='#141010', top='#BF834D', pants='#24242A', style='collar', glasses=True), 'free', 'Ordena las tareas y las fechas.', 'Todo va a tiempo'),
    ('Jefe de Calidad', 'Dirección', (10.75, 11.55), 'f', 'stand', dict(skin=1, hair='short', hair_c='#5A3A22', top='#2E8F7E', pants='#2F3A5A', style='collar'), 'wait', 'Revisa cada pieza antes de que salga.', 'Te toca aprobar 3 videos'),
    ('Gerente de redes', 'Distribución', (14.45, 5.3), 'i', 'desk', dict(skin=2, hair='pony', hair_c='#1E1410', top='#4560EF', pants='#E9E1D3', style='tee', headset=True), 'work', 'Publica en tus redes a la mejor hora.', 'Programando 3 publicaciones'),
    ('Community manager', 'Distribución', (14.45, 7.8), 'i', 'desk', dict(skin=0, hair='curly', hair_c='#C9902E', top='#E0482B', pants='#2A2A30', style='hoodie', mouth='open'), 'free', 'Responde comentarios y mensajes.', 'No hay mensajes pendientes'),
    ('Analizador', 'Análisis', (6.0, 14.45), 'j', 'desk', dict(skin=3, hair='bun', hair_c='#141010', top='#7F86C9', pants='#24242A', style='collar', glasses=True), 'free', 'Lee tus números y te dice qué funcionó.', 'El informe del lunes ya está listo'),
]
ACCENT = {'Guion': '#E9A23B', 'Edición': '#E0573F', 'Inteligencia': '#2F9E8F', 'Dirección': '#F07A2A',
          'Distribución': '#E0607E', 'Análisis': '#6F78D6'}

# ------------------------------------------------------------------ escena
SIGNS, PEOPLE = [], []

def render(mode):
    global SIGNS, PEOPLE
    SIGNS, PEOPLE = [], []
    lights = []
    cv = Canvas()
    cv.base = floor_walls(); cv.db = ImageDraw.Draw(cv.base, 'RGBA')
    wall_caps(cv)
    # alfombras de cada zona
    rug(cv, 0.15, 0.15, 3.45, 4.5, '#E9B45E', '#C98A2E')         # Guion
    rug(cv, 0.15, 5.0, 3.45, 13.6, '#E57A62', '#C0533C')         # Edición
    rug(cv, 4.3, 0.15, 13.8, 3.35, '#5DB3A5', '#2F8577')         # Inteligencia
    rug(cv, 6.2, 6.2, 11.8, 11.8, '#F2924A', '#D2652A')          # Dirección
    rug(cv, 13.9, 4.0, 17.0, 9.4, '#EC8FA4', '#C9607A')          # Distribución
    rug(cv, 4.0, 13.9, 9.4, 17.0, '#959DE6', '#6F78D6')          # Análisis
    rug(cv, 14.2, 13.4, 19.4, 18.6, '#9CCB8C', '#6FA35E')        # Rincón común
    # paredes: ventanas, letreros, cuadros
    window(cv, 'L', 4.9, 7.3, 140, 222, mode)
    window(cv, 'L', 9.6, 12.0, 140, 222, mode)
    window(cv, 'R', 4.6, 7.0, 140, 222, mode)
    window(cv, 'R', 9.4, 11.8, 140, 222, mode)
    sign_board(cv, 'L', 0.9, 3.7, 104, 128, ACCENT['Guion'])
    sign_board(cv, 'L', 7.2, 10.0, 104, 128, ACCENT['Edición'])
    sign_board(cv, 'R', 6.8, 9.8, 104, 128, ACCENT['Inteligencia'])
    whiteboard(cv, 'R', 0.6, 3.5, 140, 196)
    frame_pic(cv, 'L', 1.3, 3.1, 150, 205, ('#2F7F7A', '#8FD3FF', '#F2C14E'))
    frame_pic(cv, 'L', 12.6, 13.6, 140, 190, ('#E8792F', '#FFE0A8', '#E0482B'))
    clock(cv, 'R', 8.2, 186)
    for side, a in (('L', 4.3), ('L', 8.6), ('R', 4.0), ('R', 12.6)):
        sconce(cv, side, a, 200, mode, lights)

    # --- sombras suaves en el suelo
    sh = Image.new('L', cv.base.size, 0); sd = ImageDraw.Draw(sh)
    def shadow_box(i0, j0, di, dj, k=150):
        pts = [P(i0, j0), P(i0 + di + .12, j0), P(i0 + di + .12, j0 + dj + .12), P(i0, j0 + dj + .12)]
        sd.polygon([(x * SS, y * SS) for x, y in pts], fill=k)
    def shadow_dot(i, j, r=12, k=170):
        x, y = P(i, j); sd.ellipse([(x - r) * SS, (y - r * .5) * SS, (x + r) * SS, (y + r * .5) * SS], fill=k)

    items = []
    def add(key, fn): items.append((key, len(items), fn))

    sprites = {}
    for t in TEAM:
        name, zone, (pi, pj), face, pose, look, st, *_ = t
        body, hands = person(look, pose, 0 if face == 'f' else -1)
        if face == 'i':
            body = body.transpose(Image.FLIP_LEFT_RIGHT)
            hands = hands.transpose(Image.FLIP_LEFT_RIGHT) if hands else None
        sprites[name] = (body, hands)

    for t in TEAM:
        name, zone, (pi, pj), face, pose, look, st, *_ = t
        body, hands = sprites[name]
        x, y = P(pi, pj)
        sx, sy = x - 32, y - 104
        bb = body.getbbox()
        PEOPLE.append((name, sx + bb[0] / SS, sy + bb[1] / SS, (bb[2] - bb[0]) / SS, (bb[3] - bb[1]) / SS, x, y))
        shadow_dot(pi, pj, 13, 150)
        if pose == 'desk':
            lit = st == 'work'
            if face == 'j':
                add(pi + pj - .32, lambda pi=pi, pj=pj: office_chair(cv, pi, pj, 'j'))
                shadow_box(pi - .8, pj + .3, 1.6, .8)
            else:
                add(pi + pj - .32, lambda pi=pi, pj=pj: office_chair(cv, pi, pj, 'i'))
                shadow_box(pi + .3, pj - .8, .8, 1.6)
            hs = (hands, sx, sy) if hands else None
            add(pi + pj + .7, lambda pi=pi, pj=pj, face=face, hs=hs, lit=lit, k=len(items): desk(cv, pi, pj, face, hs, lit, mode, lights, k))
        elif pose == 'sit':
            add(pi + pj - .5, lambda pi=pi, pj=pj, c=('#7A2418' if name == 'Director' else '#6E2A1A'): office_chair(cv, pi, pj, 'f', c))
        add(pi + pj + .01, lambda body=body, sx=sx, sy=sy: cv.sprite(body, sx, sy))

    # mamparas entre puestos
    for jj in (2.32, 7.05, 8.95, 10.85):
        add(1.2 + jj + .05, lambda jj=jj: cubicle_panel(cv, 'j', jj, 0.05, 1.25, '#B9A58A'))
        shadow_box(0.05, jj - .05, 1.2, .1, 120)
    for ii in (5.92, 7.77, 9.62, 11.47):
        add(ii + 1.2 + .05, lambda ii=ii: cubicle_panel(cv, 'i', ii, 0.05, 1.25, '#9FB7B0'))
        shadow_box(ii - .05, 0.05, .1, 1.2, 120)
    # vidrios entre zonas
    for a0, da in segs(0.0, 3.4, 1.2):
        add(3.95 + a0 + da / 2 + .4, lambda a0=a0, da=da: glass_panel(cv, 'i', 3.95, a0, a0 + da))
    for a0, da in segs(0.0, 3.4, 1.2):
        add(4.75 + a0 + da / 2 + .4, lambda a0=a0, da=da: glass_panel(cv, 'j', 4.75, a0, a0 + da))
    for a0, da in segs(4.0, 9.4, 1.4):
        add(13.75 + a0 + da / 2 - .3, lambda a0=a0, da=da: glass_panel(cv, 'i', 13.75, a0, a0 + da, 84))
    for a0, da in segs(4.0, 9.4, 1.4):
        add(13.75 + a0 + da / 2 - .3, lambda a0=a0, da=da: glass_panel(cv, 'j', 13.75, a0, a0 + da, 84))
    add(13.55 + 8.2 + .2, lambda: tv(cv, mode, lights))
    # jardineras bajas que cierran Guion/Edición e Inteligencia hacia el pasillo
    for a0, da in segs(5.2, 8.4, 1.6) + segs(9.6, 13.6, 1.6):
        add(3.75 + a0 + da / 2 + .2, lambda a0=a0, da=da, s=int(a0 * 10): planter(cv, 3.55, a0, .4, da, s))
        shadow_box(3.55, a0, .4, da, 110)
    for a0, da in segs(4.6, 7.6, 1.5) + segs(8.8, 13.6, 1.6):
        add(a0 + da / 2 + 3.75 + .2, lambda a0=a0, da=da, s=int(a0 * 7): planter(cv, a0, 3.55, da, .4, s))
        shadow_box(a0, 3.55, da, .4, 110)
    # Dirección
    shadow_box(7.8, 7.8, 2.4, 2.4, 170)
    add(18.0, lambda: big_table(cv, mode, lights))
    # rincón común: sofá, mesa, café, plantas
    add(14.6 + 16.0, lambda: sofa(cv, 14.6, 14.2, .9, 3.4, '#2F7F7A', 'i')); shadow_box(14.6, 14.2, .9, 3.4)
    add(16.6 + 15.9, lambda: box(cv, 16.2, 15.1, 1.0, 1.4, 0, 14, three(rgb('#8A5532')))); shadow_box(16.2, 15.1, 1.0, 1.4)
    add(17.0 + 13.9, lambda: sofa(cv, 15.6, 13.6, 2.6, .9, '#E8792F', 'j')); shadow_box(15.6, 13.6, 2.6, .9)
    add(11.4 + 16.4, lambda: coffee_bar(cv, mode, lights)); shadow_box(11.0, 15.0, .9, 2.9)
    for (pi, pj, big, sd_) in ((3.95, 4.75, True, 3), (13.8, 3.75, True, 4), (3.75, 13.8, True, 5), (13.9, 12.8, True, 6),
                               (12.8, 13.9, False, 7), (19.0, 13.2, True, 8), (12.4, 19.2, True, 9), (5.95, 5.95, False, 10),
                               (17.8, 9.8, True, 11), (9.8, 17.8, True, 12)):
        add(pi + pj, lambda pi=pi, pj=pj, big=big, sd_=sd_: plant(cv, pi, pj, big, sd_)); shadow_dot(pi, pj, 11, 140)
    add(19.5 + 10.5, lambda: bookshelf(cv, 19.2, 9.6, .5, 2.4, 74)); shadow_box(19.2, 9.6, .5, 2.4)
    add(10.0 + 19.6, lambda: bookshelf(cv, 9.4, 19.2, 2.4, .5, 74)); shadow_box(9.4, 19.2, 2.4, .5)
    add(13.0 + 3.4 + .4, lambda: water_cooler(cv, 13.0, 3.9))
    for (pi, pj) in ((4.9, 5.5), (17.4, 11.9), (13.2, 18.6)):
        add(pi + pj, lambda pi=pi, pj=pj: floor_lamp(cv, pi, pj, mode, lights)); shadow_dot(pi, pj, 7, 120)

    # aplicar sombras
    shb = sh.filter(ImageFilter.GaussianBlur(5 * SS))
    arr = np.asarray(cv.base).astype(np.float32)
    s_ = np.asarray(shb).astype(np.float32)[..., None] / 255.0
    arr[..., :3] *= (1 - .42 * s_)
    cv.base = Image.fromarray(arr.clip(0, 255).astype(np.uint8), 'RGBA'); cv.db = ImageDraw.Draw(cv.base, 'RGBA')
    # todo lo demás, de atrás hacia delante
    for _, _, fn in sorted(items):
        fn()
    return cv, lights

def finish(cv, lights, mode):
    base = np.asarray(cv.base).astype(np.float32)
    a = base[..., 3:4]
    rgbf = base[..., :3] / 255.0
    H_, W_ = rgbf.shape[:2]
    if mode == 'd':
        # luz del sol que entra por las ventanas (manchas cálidas en el suelo)
        sun = Image.new('L', (W_, H_), 0); sd = ImageDraw.Draw(sun)
        for (side, a0, a1) in (('L', 4.9, 7.3), ('L', 9.6, 12.0), ('R', 4.6, 7.0), ('R', 9.4, 11.8)):
            k0, k1 = 140 * .012, 222 * .012
            if side == 'L':
                pts = [P(k0, a0 + .3), P(k0, a1 + .3), P(k1, a1 + .9), P(k1, a0 + .9)]
            else:
                pts = [P(a0 + .3, k0), P(a1 + .3, k0), P(a1 + .9, k1), P(a0 + .9, k1)]
            sd.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
        sunf = np.asarray(sun.filter(ImageFilter.GaussianBlur(4 * SS))).astype(np.float32)[..., None] / 255
        out = rgbf * (1 + sunf * np.array([.16, .12, .05]))
        emit = None
    else:
        amb = np.array([.30, .33, .52], np.float32)
        gl = Image.new('RGB', (W_ // 4, H_ // 4), (0, 0, 0)); gd = ImageDraw.Draw(gl, 'RGB')
        glow = np.zeros((H_ // 4, W_ // 4, 3), np.float32)
        yy, xx = np.mgrid[0:H_ // 4, 0:W_ // 4].astype(np.float32)
        for (x, y, r, col, k) in lights:
            X, Y, R = x * SS / 4, y * SS / 4, r * SS / 4
            d2 = ((xx - X) ** 2 + ((yy - Y) * 1.6) ** 2) / (R * R)
            fall = np.clip(1 - d2, 0, 1) ** 2 * k
            glow += fall[..., None] * np.array(col, np.float32)
        # luz de luna por las ventanas
        moon = Image.new('L', (W_, H_), 0); md = ImageDraw.Draw(moon)
        for (side, a0, a1) in (('L', 4.9, 7.3), ('L', 9.6, 12.0), ('R', 4.6, 7.0), ('R', 9.4, 11.8)):
            k0, k1 = 140 * .012, 222 * .012
            pts = [P(k0, a0 + .3), P(k0, a1 + .3), P(k1, a1 + .9), P(k1, a0 + .9)] if side == 'L' else [P(a0 + .3, k0), P(a1 + .3, k0), P(a1 + .9, k1), P(a0 + .9, k1)]
            md.polygon([(x * SS, y * SS) for x, y in pts], fill=255)
        moonf = np.asarray(moon.filter(ImageFilter.GaussianBlur(5 * SS))).astype(np.float32)[..., None] / 255
        g = Image.fromarray((np.clip(glow, 0, 4) * 60).astype(np.uint8), 'RGB').resize((W_, H_), Image.BILINEAR)
        g = np.asarray(g.filter(ImageFilter.GaussianBlur(2 * SS))).astype(np.float32) / 60
        light = amb + g * 1.15 + moonf * np.array([.10, .14, .26])
        out = rgbf * light
        emit = np.asarray(cv.emit).astype(np.float32)
    out = np.clip(out * 255, 0, 255)
    img = Image.fromarray(np.concatenate([out, a], -1).astype(np.uint8), 'RGBA')
    if emit is not None:
        e = cv.emit
        halo = e.filter(ImageFilter.GaussianBlur(3 * SS))
        h2 = np.asarray(halo).astype(np.float32)
        h2[..., 3] *= .7
        img.alpha_composite(Image.fromarray(h2.clip(0, 255).astype(np.uint8), 'RGBA'))
        img.alpha_composite(e)
    return img.resize((SW * 2, SH * 2), Image.LANCZOS)

def head_icon(look):
    body, _ = person(look, 'stand', 0)
    im = body.crop((10 * SS, 0, 54 * SS, 44 * SS)).resize((88, 88), Image.LANCZOS)
    return im

def webp_uri(im, q=88):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

def png_uri(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

def build():
    imgs = {}
    for mode in ('d', 'n'):
        cv, lights = render(mode)
        imgs[mode] = finish(cv, lights, mode)
        imgs[mode].save(AQUI / f'g-escena-{mode}.png')
    heads = {t[0]: png_uri(head_icon(t[5])) for t in TEAM}
    return imgs, heads

if __name__ == '__main__':
    import sys
    imgs, heads = build()
    meta = dict(people=PEOPLE, signs=SIGNS,
                team=[dict(name=t[0], zone=t[1], state=t[6], what=t[7], task=t[8], face=t[3]) for t in TEAM])
    (AQUI / 'g-meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    if '--solo-escena' not in sys.argv:
        import g_html
        g_html.write(imgs={k: webp_uri(v) for k, v in imgs.items()}, heads=heads, meta=meta)
    print('ok')
