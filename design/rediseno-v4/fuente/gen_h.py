#!/usr/bin/env python3
"""Propuesta H · Oficina pixel.

La misma planta de G (mismas áreas, muebles y posiciones: se toma de gen_g.py),
pero dibujada en pixel art estilo juego isométrico, como F:
  - resolución nativa 428×360 (la mitad del tamaño CSS) y 2x exactos en pantalla
    con image-rendering: pixelated;
  - escalones isométricos 2:1 nítidos, sin suavizado;
  - contorno oscuro de 1 px y 2 o 3 tonos por color;
  - de noche, halos en bandas de color (sin degradados suaves).
Las imágenes se guardan aparte (h-escena-d.png y h-escena-n.png), con paleta.

Uso:  python3 fuente/gen_h.py
"""
import inspect, io, base64, json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import gen_g as G
for _t in G.TEAM:          # el Director, sentado tras la mesa: piernas bajo la mesa
    if _t[0] == 'Director':
        _t[5]['no_legs'] = True

AQUI = Path(__file__).resolve().parent
DEST = AQUI.parent
K = 0.5                     # 1 px nativo = 2 px CSS
W, H = int(G.SW * K), int(G.SH * K)
OUT = (34, 22, 18, 255)     # contorno oscuro
rgb, shade, mix = G.rgb, G.shade, G.mix

# ------------------------------------------------------------------ lienzo nativo, sin suavizado
G.SS = K
def _canvas_init(self):
    self.base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    self.emit = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    self.db = ImageDraw.Draw(self.base, 'RGBA')
    self.de = ImageDraw.Draw(self.emit)
G.Canvas.__init__ = _canvas_init
G.Canvas.q = staticmethod(lambda pts: [(int(math.floor(x * K + .5)), int(math.floor(y * K + .5))) for x, y in pts])

def box_px(cv, i0, j0, di, dj, z0, h, col, edge=True, emissive=False):
    top, left, right = G.three(col) if not (isinstance(col, tuple) and len(col) == 3) else col
    P = G.P
    i1, j1, z1 = i0 + di, j0 + dj, z0 + h
    L = [P(i0, j1, z0), P(i1, j1, z0), P(i1, j1, z1), P(i0, j1, z1)]
    R = [P(i1, j0, z0), P(i1, j1, z0), P(i1, j1, z1), P(i1, j0, z1)]
    T = [P(i0, j0, z1), P(i1, j0, z1), P(i1, j1, z1), P(i0, j1, z1)]
    cv.poly(L, left, emissive=emissive); cv.poly(R, right, emissive=emissive); cv.poly(T, top, emissive=emissive)
    if edge:
        if h >= 3:
            cv.line([P(i0, j1, z1), P(i1, j1, z1), P(i1, j0, z1)], shade(top, 1.14), emissive=emissive)
        sil = [P(i0, j0, z1), P(i1, j0, z1), P(i1, j0, z0), P(i1, j1, z0), P(i0, j1, z0), P(i0, j1, z1)]
        cv.line(sil + [sil[0]], OUT, emissive=emissive)
G.box = box_px

# ------------------------------------------------------------------ suelo y paredes, píxel a píxel
def hashi(a, b):
    v = np.sin(a * 12.9898 + b * 78.233) * 43758.5453
    return v - np.floor(v)

def floor_walls_px():
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float64)
    cx, cy, tw, th = G.CX * K, G.CY * K, G.TW * K, G.TH * K
    def IJ(x, y):
        u = (x + .5 - cx) / tw; v = (y + .5 - cy) / th
        return (u + v) / 2, (v - u) / 2
    I, J = IJ(xs, ys)
    out = np.zeros((H, W, 4), np.float64)
    # parqué: tablas de media baldosa a lo largo de i, juntas de 1 px y bisel claro
    def plank(I, J):
        row = np.floor(J * 2.0)
        off = (row % 4) * 0.55
        return row, np.floor((I + off) / 1.6)
    row, pl = plank(I, J)
    rowU, plU = plank(*IJ(xs, ys - 1))
    rowL, plL = plank(*IJ(xs - 1, ys))
    rowD, _ = plank(*IJ(xs, ys + 1))
    tones = np.array([[214, 160, 104], [203, 148, 94], [192, 137, 86]], np.float64)
    t = (hashi(row, pl) * 3).astype(int).clip(0, 2)
    col = tones[t]
    seam = (row != rowU) | (pl != plU) | (pl != plL)
    col[seam] = [150, 98, 58]
    bevel = (~seam) & ((row != rowD))
    col[bevel] = col[bevel] * 0.92
    hi = (~seam) & (rowU != row)
    knot = (hashi(np.floor(I * 9), np.floor(J * 9)) > .985) & ~seam
    col[knot] = [170, 116, 70]
    edge = np.minimum(I, J)
    col[edge < .10] = col[edge < .10] * .78
    col[(edge >= .10) & (edge < .2)] = col[(edge >= .10) & (edge < .2)] * .9
    fl = (I >= 0) & (J >= 0)
    out[fl, :3] = col[fl]; out[fl, 3] = 255
    # paredes: papel a rayas, zócalo de paneles, moldura y rodapié
    for side in ('L', 'R'):
        if side == 'L':
            a = (cx - (xs + .5)) / tw; m0 = xs + .5 <= cx + .5; tint = .9
        else:
            a = ((xs + .5) - cx) / tw; m0 = xs + .5 >= cx - .5; tint = 1.0
        z = cy + a * th - (ys + .5)
        m = m0 & (a >= 0) & (z >= 0) & (z <= G.WH * K)
        c = np.zeros(z.shape + (3,), np.float64)
        stripe = (np.floor(a * 4) % 2) == 0
        c[:] = [244, 236, 222]
        c[stripe] = [236, 226, 208]
        dots = stripe & ((np.floor(z) % 8) == 0) & ((np.floor(a * 16) % 4) == 1)
        c[dots] = [222, 200, 170]
        low = z < 34
        c[low] = [214, 188, 152]
        pnl = low & (np.abs(a / .9 - np.round(a / .9)) * tw * .9 < .6)
        c[pnl] = [176, 146, 108]
        c[low & (np.abs(z - 18) < .5)] = [190, 160, 122]
        c[(z >= 33) & (z < 35)] = [196, 152, 104]
        c[(z >= 35) & (z < 36)] = [226, 186, 140]
        c[z < 3] = [104, 70, 50]
        c[(z >= 3) & (z < 4)] = [140, 98, 70]
        c = c * tint
        c[a < .06] = c[a < .06] * .85
        out[m, :3] = c[m]; out[m, 3] = 255
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA')
G.floor_walls = floor_walls_px

# ------------------------------------------------------------------ personajes en pixel art
SKINS = [  # base, sombra, luz
    ('#F6D2B5', '#E1AE8C', '#FFE6D2'), ('#E7B48A', '#C98E63', '#F5CBA5'), ('#C58A5E', '#A26B43', '#D9A276'),
    ('#8D5A3B', '#6E4229', '#A56E4B'), ('#5E3A26', '#472918', '#77492F')]

def tri(h):
    c = rgb(h); return c, shade(c, .74), shade(c, 1.2)

def outline_pass(im, col=OUT):
    a = np.asarray(im)[..., 3] > 0
    n = np.zeros_like(a)
    n[1:, :] |= a[:-1, :]; n[:-1, :] |= a[1:, :]; n[:, 1:] |= a[:, :-1]; n[:, :-1] |= a[:, 1:]
    ring = n & ~a
    arr = np.asarray(im).copy()
    arr[ring] = col
    return Image.fromarray(arr, 'RGBA')

def person_px(look, pose, turn):
    """32×56 px, ancla (16, 52) = suelo bajo la cadera. turn=-1: 3/4 mirando a la izquierda;
    0: de frente. Para mirar a la derecha se refleja. Devuelve (cuerpo, manos o None)."""
    im = Image.new('RGBA', (32, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sk, sk1, sk2 = [rgb(c) for c in SKINS[look['skin']]]
    hc, hc1, hc2 = tri(look['hair_c'])
    tc, tc1, tc2 = tri(look['top'])
    pc, pc1, pc2 = tri(look['pants'])
    shoe, shoe1, shoe2 = tri(look.get('shoes', '#2A2A30'))
    style = look.get('style', 'tee'); hs = look['hair']
    seated = pose in ('sit', 'desk')
    oy = 8 if seated else 0
    f = -1 if turn else 0
    x0, y0 = 8 + f, 4 + oy                 # caja de la cabeza (16×16)
    long_sleeve = style in ('suit', 'hoodie', 'collar')
    # pelo de atrás (largo y coleta) va primero
    if hs == 'long':
        d.rectangle((x0 - 1, y0 + 4, x0 + 16, y0 + 21), hc1)
    if hs == 'pony' and turn == 0:
        d.rectangle((x0 + 13, y0 + 4, x0 + 16, y0 + 16), hc1)
    # piernas (el Director las tiene bajo la mesa: no se ven)
    if look.get('no_legs'):
        pass
    elif not seated:
        d.rectangle((10, 34, 14, 47), pc); d.rectangle((17, 34, 21, 47), pc1)
        d.line((11, 35, 11, 45), pc2); d.line((14, 35, 14, 47), pc1)
        d.rectangle((9, 48, 14, 51), shoe); d.rectangle((17, 48, 22, 51), shoe1)
        d.line((10, 48, 12, 48), shoe2)
    else:
        d.rectangle((9, 42, 22, 44), pc)
        d.rectangle((17, 42, 22, 44), pc1)
        d.rectangle((10, 45, 13, 49), pc1); d.rectangle((18, 45, 21, 49), pc1)
        d.line((10, 45, 13, 45), pc)
        d.rectangle((9, 50, 14, 51), shoe); d.rectangle((17, 50, 22, 51), shoe1)
    # brazo de atrás (derecha de la pantalla)
    ty = 22 + oy
    if pose == 'desk':
        d.rectangle((23, ty + 1, 25, ty + 6), tc1)
    else:
        d.rectangle((23, ty + 1, 25, ty + 9), tc1 if long_sleeve else tc1)
        if not long_sleeve:
            d.rectangle((23, ty + 4, 25, ty + 9), sk1)
        d.rectangle((23, ty + 10, 25, ty + 11), sk1)
    # torso
    d.rectangle((9, ty, 22, ty + 11), tc)
    d.rectangle((19, ty, 22, ty + 11), tc1)
    d.line((10, ty + 1, 10, ty + 9), tc2)
    d.line((9, ty + 11, 22, ty + 11), tc1)
    d.point((13, ty + 8), tc1); d.point((14, ty + 9), tc1); d.point((17, ty + 7), tc1)   # pliegues
    cxm = 15 + f
    if style == 'suit':
        d.polygon([(cxm - 2, ty), (cxm + 3, ty), (cxm + 1, ty + 6), (cxm, ty + 6)], fill=rgb('#F4F1EA'))
        d.rectangle((cxm, ty + 2, cxm + 1, ty + 8), rgb('#C0392B')); d.point((cxm, ty + 2), rgb('#FF7A5A'))
        d.line((cxm - 2, ty, cxm, ty + 7), tc2); d.line((cxm + 3, ty, cxm + 1, ty + 7), tc1)
        d.point((cxm + 2, ty + 9), shade(tc, 1.6))
    elif style == 'hoodie':
        d.rectangle((cxm - 3, ty - 1, cxm + 4, ty), tc1)
        d.line((cxm - 1, ty + 1, cxm - 1, ty + 5), shade(tc, 1.5)); d.line((cxm + 2, ty + 1, cxm + 2, ty + 5), shade(tc, 1.5))
        d.rectangle((cxm - 3, ty + 7, cxm + 4, ty + 10), tc1); d.line((cxm - 3, ty + 7, cxm + 4, ty + 7), tc2)
    elif style == 'collar':
        d.polygon([(cxm - 3, ty), (cxm, ty + 3), (cxm + 3, ty)], fill=rgb('#F4F1EA'))
        d.point((cxm - 3, ty + 1), rgb('#D8D2C4')); d.point((cxm + 3, ty + 1), rgb('#D8D2C4'))
        for y in range(ty + 4, ty + 11, 2): d.point((cxm, y), tc1)
    elif style == 'stripes':
        for y in range(ty + 2, ty + 11, 3): d.line((9, y, 22, y), rgb('#F4F1EA') if y % 2 else shade(tc, .8))
        d.rectangle((19, ty, 22, ty + 11), None)
    elif style == 'vest':
        d.rectangle((9, ty, 22, ty + 11), rgb('#F4F1EA')); d.rectangle((19, ty, 22, ty + 11), rgb('#D8D2C4'))
        d.polygon([(9, ty + 1), (cxm - 1, ty), (cxm, ty + 6), (cxm + 1, ty), (22, ty + 1), (22, ty + 11), (9, ty + 11)], fill=tc)
        d.rectangle((19, ty + 1, 22, ty + 11), tc1)
        d.point((cxm, ty + 7), tc1); d.point((cxm, ty + 9), tc1)
    else:
        d.rectangle((cxm - 2, ty, cxm + 2, ty + 1), sk1)
    # cuello
    d.rectangle((13 + f, ty - 2, 17 + f, ty - 1), sk1)
    # cabeza
    d.rounded_rectangle((x0, y0, x0 + 15, y0 + 15), radius=5, fill=sk)
    if turn:
        d.rounded_rectangle((x0 + 11, y0 + 1, x0 + 15, y0 + 15), radius=3, fill=sk1)
        d.rectangle((x0 + 15, y0 + 7, x0 + 16, y0 + 10), sk1); d.point((x0 + 15, y0 + 8), shade(sk1, .85))
    else:
        d.rounded_rectangle((x0 + 13, y0 + 2, x0 + 15, y0 + 15), radius=2, fill=sk1)
        d.rectangle((x0 - 1, y0 + 7, x0, y0 + 10), sk1); d.rectangle((x0 + 15, y0 + 7, x0 + 16, y0 + 10), sk1)
    d.point((x0 + 2, y0 + 3), sk2); d.point((x0 + 3, y0 + 2), sk2); d.point((x0 + 2, y0 + 4), sk2)
    # cara
    ex = (x0 + 3, x0 + 9) if turn else (x0 + 4, x0 + 10)
    ey = y0 + 8
    dark = rgb('#2A1A14')
    for x in ex:
        d.rectangle((x, ey, x + 1, ey + 2), dark); d.point((x, ey), rgb('#FFFFFF'))
        d.line((x - 1, ey - 2, x + 1, ey - 2), hc1 if hs != 'buzz' else shade(hc, .6))
    d.point((ex[0] - 1, ey + 3), rgb('#F29A8E')); d.point((ex[0], ey + 3), rgb('#F29A8E'))
    d.point((ex[1] + 1, ey + 3), rgb('#F29A8E')); d.point((ex[1] + 2, ey + 3), rgb('#F29A8E'))
    nx = x0 + 7 + f
    d.point((nx, ey + 3), sk1)
    mx = x0 + 5 + (0 if turn else 1)
    if look.get('mouth') == 'open':
        d.rectangle((mx, ey + 5, mx + 3, ey + 6), rgb('#7A2E2A')); d.line((mx, ey + 5, mx + 3, ey + 5), rgb('#FFFFFF'))
    else:
        d.point((mx, ey + 4), rgb('#8E3B32')); d.line((mx + 1, ey + 5, mx + 2, ey + 5), rgb('#8E3B32')); d.point((mx + 3, ey + 4), rgb('#8E3B32'))
    if look.get('beard'):
        d.rectangle((x0 + 1, ey + 5, x0 + 14, y0 + 15), hc)
        d.rectangle((x0 + 4, y0 + 15, x0 + 11, y0 + 16), hc)
        d.rectangle((x0 + 1, ey + 2, x0 + 2, ey + 5), hc); d.rectangle((x0 + 13, ey + 2, x0 + 14, ey + 5), hc)
        d.rectangle((mx, ey + 5, mx + 3, ey + 6), sk); d.line((mx, ey + 6, mx + 3, ey + 6), rgb('#8E3B32'))
        d.line((mx - 1, ey + 4, mx + 4, ey + 4), hc1)
        d.point((x0 + 3, ey + 7), hc2); d.point((x0 + 11, ey + 8), hc1)
    hair_px(d, hs, x0, y0, hc, hc1, hc2, turn, look)
    if look.get('glasses'):
        g = rgb('#1C1C22') if look['skin'] < 3 else rgb('#E6E2DA')
        for x in ex:
            d.rectangle((x - 1, ey - 1, x + 2, ey + 3), outline=g)
        d.line((ex[0] + 2, ey, ex[1] - 1, ey), g)
        d.line((ex[1] + 2, ey, x0 + 15, ey - 1), g)
    if look.get('headset'):
        hsc = rgb('#2A2A30')
        d.line((x0 + 1, y0 - 2, x0 + 14, y0 - 2), hsc)
        d.rectangle((x0 + 14, y0 + 6, x0 + 17, y0 + 11), hsc); d.point((x0 + 15, y0 + 7), rgb('#6A6A78'))
        d.line((x0 + 14, y0 + 11, mx + 4, ey + 5), hsc)
    # brazo delantero (izquierda de la pantalla) o manos al teclado
    hands = None
    if pose != 'desk':
        d.rectangle((6, ty + 1, 8, ty + 9), tc2 if not long_sleeve else tc)
        if not long_sleeve:
            d.rectangle((6, ty + 4, 8, ty + 9), sk)
        d.rectangle((6, ty + 10, 8, ty + 11), sk)
    else:
        d.rectangle((6, ty + 1, 8, ty + 5), tc2 if not long_sleeve else tc)
        hands = Image.new('RGBA', im.size, (0, 0, 0, 0)); h = ImageDraw.Draw(hands)
        sl = tc if long_sleeve else sk
        sl1 = tc1 if long_sleeve else sk1
        h.polygon([(6, ty + 5), (9, ty + 5), (6, ty + 9), (3, ty + 9)], fill=sl)          # antebrazo izq.
        h.polygon([(21, ty + 6), (24, ty + 7), (16, ty + 12), (13, ty + 11)], fill=sl1)    # antebrazo der.
        h.rectangle((2, ty + 8, 5, ty + 9), sk); h.point((2, ty + 9), sk1)
        h.rectangle((11, ty + 11, 14, ty + 12), sk1); h.point((11, ty + 12), shade(sk1, .85))
        hands = outline_pass(hands)
    return outline_pass(im), hands

def hair_px(d, hs, x0, y0, hc, hc1, hc2, turn, look):
    R = lambda a, b, c, e, col, r=0: (d.rounded_rectangle((x0 + a, y0 + b, x0 + c, y0 + e), radius=r, fill=col) if r else d.rectangle((x0 + a, y0 + b, x0 + c, y0 + e), col))
    sym = turn == 0
    if hs == 'cap':
        cc, cc1, cc2 = tri(look.get('cap_c', '#2C4A8A'))
        R(0, -2, 15, 4, cc, 4); R(12, 0, 15, 4, cc1)
        if sym: R(3, 4, 12, 5, cc1)
        else: R(-4, 3, 5, 4, cc1)
        d.point((x0 + 7, y0 - 2), cc2); d.line((x0 + 2, y0 - 1, x0 + 5, y0 - 1), cc2)
        R(13, 4, 16, 8, hc1)
        return
    if hs == 'curly':
        pts = [(2, 0), (6, -2), (10, -2), (14, 0), (15, 4), (0, 3), (15, 8), (8, -1), (0, 7)]
        if sym: pts += [(-1, 8)]
        for (a, b) in pts:
            d.ellipse((x0 + a - 3, y0 + b - 3, x0 + a + 3, y0 + b + 3), fill=hc)
        for (a, b) in ((4, -1), (10, -3), (13, 1), (1, 3)):
            d.point((x0 + a, y0 + b), hc2)
        R(13, 2, 17, 10, hc1)
        return
    if hs == 'buzz':
        R(0, -1, 15, 3, hc1, 3); R(1, -1, 13, 1, hc)
        d.point((x0 + 4, y0), hc2)
        return
    if hs == 'spiky':
        R(0, -1, 15, 4, hc, 3)
        for a in range(0, 16, 3):
            d.polygon([(x0 + a, y0), (x0 + a + 1, y0 - 5), (x0 + a + 3, y0)], fill=hc)
        R(12, 0, 16, 7, hc1)
        d.point((x0 + 4, y0 - 2), hc2); d.point((x0 + 7, y0 - 3), hc2)
        return
    # base: casquete con flequillo y mechón al costado
    R(-1 if hs in ('long', 'bob') else 0, -2, 16 if hs in ('long', 'bob') else 15, 4, hc, 4)
    if sym:
        R(0, 3, 3, 5, hc); R(12, 3, 15, 5, hc)
    else:
        R(0, 3, 4, 5, hc); d.point((x0 + 5, y0 + 5), hc)
    R(12, 0, 16, 7, hc1)
    d.line((x0 + 2, y0 - 1, x0 + 7, y0 - 1), hc2); d.point((x0 + 9, y0), hc2)
    d.point((x0 + 6, y0 + 2), hc1); d.point((x0 + 10, y0 + 1), hc1)
    if hs == 'long':
        R(12, 0, 17, 20, hc); R(14, 2, 17, 20, hc1); R(-1, 1, 1, 13, hc)
        if sym: R(-2, 1, 1, 20, hc)
        d.line((x0 + 15, y0 + 4, x0 + 15, y0 + 18), hc2)
    elif hs == 'bob':
        R(-1, 1, 1, 13, hc); R(12, 0, 17, 14, hc1); d.line((x0 + 13, y0 + 2, x0 + 13, y0 + 12), hc)
        if sym: R(-2, 1, 1, 13, hc)
    elif hs == 'bun':
        d.ellipse((x0 + 5, y0 - 6, x0 + 12, y0), fill=hc); d.point((x0 + 7, y0 - 5), hc2)
        d.line((x0 + 5, y0 - 1, x0 + 12, y0 - 1), hc1)
    elif hs == 'pony':
        if not sym:
            R(15, 2, 18, 15, hc1); d.point((x0 + 16, y0 + 3), hc2)
        d.rectangle((x0 + 13, y0 + 1, x0 + 15, y0 + 2), rgb('#E0482B'))
G.person = person_px

# --- Personajes del centro (isla de Dirección): de noche los ilumina la lámpara de la mesa ---
CENTER = ('Director', 'Director creativo', 'Project manager', 'Jefe de Calidad')
CENTER_LOOKS = {id(t[5]) for t in G.TEAM if t[0] in CENTER}
CENTER_IMGS = set()

def _person_tag(look, pose, turn):
    body, hands = person_px(look, pose, turn)
    if id(look) in CENTER_LOOKS:
        CENTER_IMGS.add(id(body))
    return body, hands
G.person = _person_tag

_sprite = G.Canvas.sprite
def _sprite_tag(self, im, x, y):
    _sprite(self, im, x, y)
    if id(im) in CENTER_IMGS:
        if not hasattr(self, 'hl'):
            self.hl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        self.hl.alpha_composite(im, (int(round(x * K)), int(round(y * K))))
G.Canvas.sprite = _sprite_tag

# --- Mamparas de vidrio: casi transparentes, reflejo diagonal y marco gris ---
def glass_panel_px(cv, axis, a, b0, b1, h=92):
    P = G.P
    fr = G.three(G.rgb('#7C828C'))
    if axis == 'i':
        at = lambda b, z: P(a, b, z)
    else:
        at = lambda b, z: P(b, a, z)
    cv.glass([at(b0, 0), at(b1, 0), at(b1, h), at(b0, h)], (178, 214, 232, 40))
    L = b1 - b0
    for s0, s1, al in ((.18, .30, 150), (.36, .41, 110)):       # dos rayas de reflejo en diagonal
        for k in (0, .5) if L > 1.2 else (0,):
            u0, u1 = b0 + (s0 + k) * min(L, 1.6) * .6, b0 + (s1 + k) * min(L, 1.6) * .6
            sh = .28 * min(L, 1.6) * .6
            pts = [at(u0 + sh, h - 6), at(u1 + sh, h - 6), at(u1, 8), at(u0, 8)]
            if max(u1 + sh, u1) < b1 - .04:
                cv.glass(pts, (255, 255, 255, al))
    G.box(cv, *( (a - .03, b0, .06, L) if axis == 'i' else (b0, a - .03, L, .06) ), h - 2, 3, fr, edge=False)
    G.box(cv, *( (a - .03, b0, .06, L) if axis == 'i' else (b0, a - .03, L, .06) ), 0, 4, fr, edge=False)
    for b in (b0, b1):
        G.box(cv, *( (a - .03, b - .03, .06, .06) if axis == 'i' else (b - .03, a - .03, .06, .06) ), 0, h, fr, edge=False)
G.glass_panel = glass_panel_px

def _glass(self, pts, fill):
    """Vidrio de verdad: se mezcla con lo que hay detrás (ImageDraw sobre RGBA reemplaza, no mezcla)."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).polygon(self.q(pts), fill=fill)
    self.base.alpha_composite(lay)
G.Canvas.glass = _glass

# sol en una ventana de día (la luna de noche ya la dibuja gen_g)
_window = G.window
def window_px(cv, side, a0, a1, z0, z1, mode):
    _window(cv, side, a0, a1, z0, z1, mode)
    if mode == 'd' and side == 'R' and a0 > 8:
        x, y = G.on_wall(side, a0 + (a1 - a0) * .72, z1 - 20)
        cv.ell(x, y, 9, 9, rgb('#FFE9A0'))
        cv.ell(x, y, 6, 6, rgb('#FFD23F'))
        for k in range(8):
            an = math.radians(k * 45)
            cv.line([(x + 11 * math.cos(an), y + 11 * math.sin(an)), (x + 15 * math.cos(an), y + 15 * math.sin(an))], rgb('#FFD23F'))
G.window = window_px

# ------------------------------------------------------------------ escena (la planta de G, con sombras duras)
src = inspect.getsource(G.render)
src = src.replace("shb = sh.filter(ImageFilter.GaussianBlur(5 * SS))", "shb = sh.point(lambda v: 255 if v > 0 else 0)")
src = src.replace("arr[..., :3] *= (1 - .42 * s_)", "arr[..., :3] *= (1 - .22 * s_)")
assert 'GaussianBlur' not in src
exec(compile(src, 'gen_g.render', 'exec'), G.__dict__)

def finish_px(cv, lights, mode):
    base = np.asarray(cv.base).astype(np.float64)
    a = base[..., 3:4]
    rgbf = base[..., :3] / 255.0
    P = G.P
    wins = (('L', 4.9, 7.3), ('L', 9.6, 12.0), ('R', 4.6, 7.0), ('R', 9.4, 11.8))
    def patches(inset=0.0):
        im = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(im)
        for (side, a0, a1) in wins:
            k0, k1 = 140 * .012, 222 * .012
            a0_, a1_ = a0 + inset, a1 - inset
            if side == 'L':
                pts = [P(k0 + inset, a0_ + .3), P(k0 + inset, a1_ + .3), P(k1 - inset, a1_ + .9), P(k1 - inset, a0_ + .9)]
            else:
                pts = [P(a0_ + .3, k0 + inset), P(a1_ + .3, k0 + inset), P(a1_ + .9, k1 - inset), P(a0_ + .9, k1 - inset)]
            dd.polygon(G.Canvas.q(pts), fill=255)
        return np.asarray(im).astype(np.float64)[..., None] / 255
    if mode == 'd':
        outer, inner = patches(0), patches(.25)
        out = rgbf * (1 + outer * np.array([.08, .06, .02]) + inner * np.array([.08, .06, .02]))
        img = Image.fromarray(np.concatenate([np.clip(out * 255, 0, 255), a], -1).astype(np.uint8), 'RGBA')
    else:
        amb = np.array([.30, .33, .54])
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
        light = np.zeros((H, W, 3)) + amb
        for (x, y, r, col, k) in lights:
            X, Y, Rr = x * K, y * K, r * K
            d2 = ((xx - X) ** 2 + ((yy - Y) * 1.6) ** 2) / (Rr * Rr)
            f = np.clip(1 - d2, 0, 1)
            band = np.floor(f * 3.999) / 3.0           # halos en 4 bandas
            light += (band * k * .55)[..., None] * np.array(col)
        light += patches(0) * np.array([.08, .11, .2]) + patches(.25) * np.array([.05, .07, .12])
        hl = getattr(cv, 'hl', None)
        if hl is not None:                       # quién es se lee: colores casi de día, cálidos
            hla = np.asarray(hl).astype(np.float64)
            same = (hla[..., 3] > 0) & (np.abs(hla[..., :3] - base[..., :3]).sum(-1) < 6)
            light = np.where(same[..., None], np.maximum(light, np.array([1.0, .93, .80])), light)
        out = rgbf * np.minimum(light, 1.35)
        img = Image.fromarray(np.concatenate([np.clip(out * 255, 0, 255), a], -1).astype(np.uint8), 'RGBA')
        e = cv.emit
        ea = np.asarray(e.split()[3]) > 0
        ring = np.asarray(Image.fromarray((ea * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
        ring &= ~ea
        halo = np.asarray(e.filter(ImageFilter.MaxFilter(3))).copy()
        halo[..., 3] = np.where(ring, 110, 0)
        img.alpha_composite(Image.fromarray(halo, 'RGBA'))
        img.alpha_composite(e)
    return img

def head_icon(look):
    body, _ = person_px(look, 'stand', 0)
    return body.crop((8, 3, 24, 19))   # 16×16 nativo, se muestra a 32 px (2× exacto)

def png_uri(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

def save_palette(im, path):
    q = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    q.save(path, optimize=True)
    return path.stat().st_size

if __name__ == '__main__':
    import h_html
    sizes = {}
    for mode in ('d', 'n'):
        cv, lights = G.render(mode)
        if mode == 'n':                          # halo de la lámpara de la mesa sobre la isla de Dirección
            lights.append((436, 392, 175, (1.0, .78, .48), .75))
        img = finish_px(cv, lights, mode)
        sizes[mode] = save_palette(img, DEST / f'h-escena-{mode}.png')
        print(mode, 'colores:', len(img.getcolors(1 << 20) or []), 'bytes:', sizes[mode])
    heads = {t[0]: png_uri(head_icon(t[5])) for t in G.TEAM}
    meta = dict(people=G.PEOPLE, signs=G.SIGNS,
                team=[dict(name=t[0], zone=t[1], state=t[6], what=t[7], task=t[8], face=t[3]) for t in G.TEAM])
    h_html.write(heads=heads, meta=meta)
    print('ok')
