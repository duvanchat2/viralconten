#!/usr/bin/env python3
"""Genera design/rediseno-v4/f-oficina.html: oficina isométrica en pixel art (inspirada en el estilo
de Habbo Hotel, sin usar sprites ni logos del juego).

La escena se dibuja con PIL a resolución nativa (428×356), en 3 luces (mañana, tarde y noche),
y se incrusta como PNG en data URI. En el HTML se escala a 2x exactos con image-rendering: pixelated.
Los textos (globos, letreros y tarjetas) van en HTML encima, con la fuente de la interfaz.

Uso: python3 gen_f.py   (requiere Pillow)
"""
import base64, html, io, json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops

AQUI = Path(__file__).resolve().parent
W, H = 428, 356           # lienzo nativo; en pantalla, 2x = 856×712
SCALE = 2
OX, OY = 214, 108         # esquina superior del suelo
N = 13                    # sala de 13×13 baldosas
WALL_H = 90               # alto de las paredes
TW, TH = 16, 8            # media baldosa: 32×16

OUT = (34, 22, 18, 255)   # contorno oscuro

def P(i, j, z=0):
    return (round(OX + (i - j) * TW), round(OY + (i + j) * TH - z))

def rgb(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def shade(c, f):
    return tuple(max(0, min(255, round(v * f))) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)

# ------------------------------------------------------------------ lienzo con capa emisiva
class Canvas:
    """Dibuja en la imagen base y, a la vez, en una capa «emisiva» (lo que brilla de noche).
    Todo lo que no brilla borra la capa emisiva en sus píxeles, así se respeta la oclusión."""
    def __init__(self):
        self.base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        self.emit = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        self.db = ImageDraw.Draw(self.base)
        self.de = ImageDraw.Draw(self.emit)

    def poly(self, pts, fill, outline=None, emissive=False):
        self.db.polygon(pts, fill=fill, outline=outline)
        self.de.polygon(pts, fill=fill if emissive else (0, 0, 0, 0), outline=(outline if emissive else None) if outline else None)
        if outline and not emissive:
            self.de.polygon(pts, outline=(0, 0, 0, 0))

    def rect(self, box, fill, emissive=False):
        self.db.rectangle(box, fill=fill)
        self.de.rectangle(box, fill=fill if emissive else (0, 0, 0, 0))

    def line(self, pts, fill, emissive=False):
        self.db.line(pts, fill=fill)
        self.de.line(pts, fill=fill if emissive else (0, 0, 0, 0))

    def px(self, x, y, c, emissive=False):
        if 0 <= x < W and 0 <= y < H:
            self.base.putpixel((x, y), c)
            self.emit.putpixel((x, y), c if emissive else (0, 0, 0, 0))

    def sprite(self, im, x, y, emissive=False):
        self.base.alpha_composite(im, (x, y))
        mask = im.split()[3]
        self.emit.paste((0, 0, 0, 0), (x, y), mask)
        if emissive:
            self.emit.alpha_composite(im, (x, y))

    def shadow(self, cx, cy, rx, ry, a=70):
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(40, 20, 10, a))
        self.base.alpha_composite(lay)

# ------------------------------------------------------------------ cajas isométricas
def box(cv, i0, j0, wi, wj, z0, h, top, left, right, outline=True, emissive=False, edge_hi=True):
    i1, j1, z1 = i0 + wi, j0 + wj, z0 + h
    T = [P(i0, j0, z1), P(i1, j0, z1), P(i1, j1, z1), P(i0, j1, z1)]
    L = [P(i0, j1, z0), P(i1, j1, z0), P(i1, j1, z1), P(i0, j1, z1)]
    R = [P(i1, j0, z0), P(i1, j1, z0), P(i1, j1, z1), P(i1, j0, z1)]
    if h > 0:
        cv.poly(L, left, emissive=emissive)
        cv.poly(R, right, emissive=emissive)
    cv.poly(T, top, emissive=emissive)
    if edge_hi and h > 0:  # borde delantero iluminado
        cv.line([P(i0, j1, z1), P(i1, j1, z1), P(i1, j0, z1)], shade(top, 1.12), emissive=emissive)
    if outline:
        sil = [P(i0, j0, z1), P(i1, j0, z1), P(i1, j0, z0), P(i1, j1, z0), P(i0, j1, z0), P(i0, j1, z1)] if h > 0 else T
        cv.poly(sil, None, outline=OUT, emissive=emissive)
    return T, L, R

def wood(c):
    c = rgb(c); return c, shade(c, .8), shade(c, .64)

# ------------------------------------------------------------------ personajes
SKINS = [  # base, sombra, luz
    ('#F6D2B5', '#E1AE8C', '#FFE6D2'), ('#E7B48A', '#C98E63', '#F5CBA5'), ('#C58A5E', '#A26B43', '#D9A276'),
    ('#8D5A3B', '#6E4229', '#A56E4B'), ('#5E3A26', '#472918', '#77492F')]

def three(h):
    c = rgb(h); return c, shade(c, .74), shade(c, 1.18)

def outline_pass(im, col=OUT):
    w, h = im.size
    src = im.load(); out = im.copy(); o = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0:
                        o[x, y] = col; break
    return out

def person(p, view='front'):
    """Figura de 26×44 px mirando abajo a la izquierda (front), de frente (south)
    o de espaldas mirando arriba a la izquierda (back). Cabeza grande, 3 tonos por color."""
    im = Image.new('RGBA', (26, 44), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sk, sk1, sk2 = [rgb(c) for c in SKINS[p['skin']]]
    hc, hc1, hc2 = three(p['hair_c'])
    tc, tc1, tc2 = three(p['top'])
    pc, pc1, pc2 = three(p['pants'])
    shoe, shoe1, _ = three(p.get('shoes', '#2A2A2E'))
    seated = p.get('seated', False)
    # piernas
    if seated:
        if view == 'back':
            d.rectangle((8, 31, 12, 35), pc); d.rectangle((13, 31, 17, 35), pc1)
        else:
            d.rectangle((4, 30, 13, 33), pc); d.rectangle((13, 30, 18, 33), pc1)
            d.rectangle((4, 33, 8, 38), pc1); d.rectangle((3, 38, 9, 40), shoe)
            d.rectangle((14, 33, 17, 37), pc1); d.rectangle((13, 37, 18, 39), shoe1)
    else:
        d.rectangle((8, 30, 12, 38), pc); d.rectangle((13, 30, 17, 38), pc1)
        d.line((12, 31, 12, 38), pc1); d.line((8, 31, 8, 36), pc2)
        d.rectangle((6, 39, 12, 41), shoe); d.rectangle((13, 39, 18, 41), shoe1)
        d.line((7, 39, 9, 39), shade(shoe, 1.6))
    # torso
    d.rectangle((7, 19, 18, 30), tc)
    d.rectangle((15, 19, 18, 30), tc1)
    d.line((8, 20, 8, 28), tc2)
    d.line((7, 30, 18, 30), tc1)
    style = p.get('style', 'tee')
    if view != 'back':
        if style == 'suit':
            d.polygon([(10, 19), (15, 19), (13, 25), (12, 25)], fill=rgb('#F4F1EA'))
            d.rectangle((12, 21, 13, 27), rgb('#E0482B')); d.point((12, 21), rgb('#FF7A5A'))
            d.line((10, 19, 12, 26), tc2); d.line((15, 19, 13, 26), tc1)
        elif style == 'hoodie':
            d.line((10, 20, 10, 24), shade(tc, 1.35)); d.line((14, 20, 14, 24), shade(tc, 1.35))
            d.rectangle((9, 25, 15, 28), tc1)
        elif style == 'collar':
            d.polygon([(10, 19), (12, 22), (14, 19)], fill=rgb('#F4F1EA'))
            for y in range(22, 29, 2): d.point((12, y), tc1)
        elif style == 'stripes':
            for y in range(21, 30, 3): d.line((7, y, 18, y), shade(tc, .82))
        elif style == 'vest':
            d.rectangle((10, 19, 14, 30), rgb('#F4F1EA')); d.line((12, 20, 12, 29), rgb('#C9C3B5'))
        else:  # tee
            d.rectangle((10, 19, 14, 20), sk1)
    # brazos
    if view == 'back':
        d.rectangle((4, 20, 6, 28), tc1); d.rectangle((19, 20, 21, 28), tc)
        d.rectangle((4, 29, 6, 30), sk1); d.rectangle((19, 29, 21, 30), sk)
    else:
        d.rectangle((4, 20, 6, 28), tc2 if style != 'suit' else tc); d.rectangle((19, 20, 21, 27), tc1)
        d.rectangle((4, 29, 6, 31), sk); d.rectangle((19, 28, 21, 30), sk1)
    # cuello
    d.rectangle((10, 17, 15, 18), sk1)
    # cabeza
    hx = 0 if view == 'south' else (-1 if view == 'front' else 1)
    d.rounded_rectangle((5 + hx, 3, 20 + hx, 18), radius=5, fill=sk)
    d.rectangle((16 + hx, 6, 20 + hx, 17), sk1)
    d.rounded_rectangle((16 + hx, 5, 20 + hx, 17), radius=3, fill=sk1)
    d.point((7 + hx, 13), sk2); d.point((8 + hx, 14), sk2)
    hs = p['hair']
    if view == 'back':
        # nuca: todo pelo, oreja derecha visible
        d.rounded_rectangle((5 + hx, 2, 20 + hx, 16 if hs not in ('long', 'pony') else 22), radius=5, fill=hc)
        d.rectangle((15 + hx, 3, 20 + hx, 16), hc1)
        d.line((8 + hx, 4, 12 + hx, 4), hc2)
        d.rectangle((4 + hx, 10, 5 + hx, 13), sk1)  # oreja
        if hs == 'pony': d.rectangle((11, 16, 14, 25), hc1)
        if hs == 'bun': d.ellipse((9 + hx, 0, 16 + hx, 6), fill=hc); d.point((11 + hx, 1), hc2)
        if hs == 'buzz': d.rounded_rectangle((5 + hx, 2, 20 + hx, 16), radius=5, fill=shade(sk, .9)); d.rounded_rectangle((5 + hx, 2, 20 + hx, 10), radius=5, fill=hc)
    else:
        # cara
        if view == 'south':
            ex = (8, 15); mx = 11
        else:
            ex = (7 + hx, 13 + hx); mx = 9 + hx
        for x in ex:
            d.rectangle((x, 10, x + 1, 12), rgb('#2A1A14')); d.point((x, 10), rgb('#FFFFFF'))
        d.line((mx, 15, mx + 2, 15), rgb('#9A4B3A'))
        if view == 'front':
            d.rectangle((18 + hx, 10, 19 + hx, 13), sk1)  # oreja
        # pelo
        if hs == 'short':
            d.rounded_rectangle((5 + hx, 1, 20 + hx, 7), radius=4, fill=hc)
            d.rectangle((16 + hx, 3, 21 + hx, 10), hc); d.rectangle((18 + hx, 3, 21 + hx, 9), hc1)
            d.line((7 + hx, 2, 12 + hx, 2), hc2)
        elif hs == 'long':
            d.rounded_rectangle((4 + hx, 1, 21 + hx, 8), radius=4, fill=hc)
            d.rectangle((16 + hx, 3, 22 + hx, 22), hc); d.rectangle((19 + hx, 4, 22 + hx, 22), hc1)
            d.rectangle((4 + hx, 4, 6 + hx, 14), hc)
            d.line((7 + hx, 2, 13 + hx, 2), hc2)
        elif hs == 'bob':
            d.rounded_rectangle((4 + hx, 1, 21 + hx, 8), radius=4, fill=hc)
            d.rectangle((4 + hx, 4, 6 + hx, 16), hc); d.rectangle((17 + hx, 3, 22 + hx, 17), hc1)
            d.line((7 + hx, 2, 13 + hx, 2), hc2)
        elif hs == 'curly':
            for (cx, cy) in [(7, 3), (11, 1), (15, 2), (19, 4), (20, 8), (5, 6), (19, 12), (13, 3)]:
                d.ellipse((cx - 3 + hx, cy - 3, cx + 3 + hx, cy + 3), fill=hc)
            for (cx, cy) in [(9, 2), (16, 3), (20, 9)]:
                d.point((cx + hx, cy), hc2)
            d.rectangle((18 + hx, 6, 22 + hx, 14), hc1)
        elif hs == 'bun':
            d.rounded_rectangle((5 + hx, 2, 20 + hx, 7), radius=4, fill=hc)
            d.ellipse((10 + hx, -1, 17 + hx, 5), fill=hc); d.point((12 + hx, 0), hc2)
            d.rectangle((17 + hx, 4, 21 + hx, 12), hc1)
        elif hs == 'pony':
            d.rounded_rectangle((5 + hx, 1, 20 + hx, 7), radius=4, fill=hc)
            d.rectangle((17 + hx, 3, 21 + hx, 10), hc1)
            d.rectangle((21 + hx, 6, 23 + hx, 18), hc1); d.point((22 + hx, 7), hc2)
            d.line((7 + hx, 2, 12 + hx, 2), hc2)
        elif hs == 'spiky':
            d.rounded_rectangle((5 + hx, 2, 20 + hx, 7), radius=3, fill=hc)
            for x in range(5, 21, 3):
                d.polygon([(x + hx, 3), (x + 1 + hx, -1), (x + 3 + hx, 3)], fill=hc)
            d.rectangle((17 + hx, 3, 21 + hx, 10), hc1)
        elif hs == 'buzz':
            d.rounded_rectangle((5 + hx, 2, 20 + hx, 6), radius=4, fill=hc)
            d.rectangle((18 + hx, 4, 20 + hx, 8), hc1)
        elif hs == 'cap':
            d.rounded_rectangle((5 + hx, 1, 20 + hx, 7), radius=4, fill=hc)
            d.rectangle((1 + hx, 6, 10 + hx, 7), hc1)  # visera
            d.rectangle((17 + hx, 3, 21 + hx, 11), rgb('#3A2418'))
            d.point((12 + hx, 3), hc2)
        if p.get('glasses'):
            g = rgb('#1C1C22')
            for x in ex:
                d.rectangle((x - 1, 9, x + 2, 12), outline=g)
            d.line((ex[0] + 3, 10, ex[1] - 2, 10), g)
        if p.get('beard'):
            d.rectangle((7 + hx, 15, 16 + hx, 17), hc1); d.line((mx, 15, mx + 2, 15), rgb('#9A4B3A'))
    if p.get('headset'):
        d.rectangle((5 + hx, 3, 20 + hx, 3), rgb('#2A2A2E'))
        d.rectangle((3 + hx, 9, 5 + hx, 13), rgb('#2A2A2E')); d.line((4 + hx, 13, 7 + hx, 16), rgb('#2A2A2E'))
    return outline_pass(im)

def head_icon(sprite):
    """Cabecita para el globo de diálogo (crop de la cabeza)."""
    return sprite.crop((2, 0, 24, 20))

# ------------------------------------------------------------------ equipo
#  nombre, zona, (i, j) de los pies, vista, espejo, aspecto, estado, qué hace, tarea
TEAM = [
    # Guion (pared izquierda, de espaldas a ti, mirando su pantalla)
    ('Guionista', 'Guion', (1.75, 1.45), 'back', True, dict(skin=1, hair='bob', hair_c='#6B3A1E', top='#E0482B', pants='#2F3A5A', seated=True, style='tee'), 'work', 'Escribe lo que vas a decir en cada video.', '2 guiones para el lunes'),
    ('Experto en historias', 'Guion', (1.75, 3.45), 'back', True, dict(skin=3, hair='curly', hair_c='#1E1410', top='#2E8F7E', pants='#3A3A40', seated=True, style='tee'), 'free', 'Hace que tus videos enganchen desde el inicio.', 'Sin tareas ahora'),
    # Edición (pared izquierda)
    ('Editor de video', 'Edición', (1.75, 5.85), 'back', True, dict(skin=0, hair='cap', hair_c='#2C4A8A', top='#3A3F4A', pants='#1F2330', seated=True, style='hoodie', headset=True), 'work', 'Corta y arma tus videos.', 'Cortando «Brackets: 5 dudas»'),
    ('Director de edición', 'Edición', (1.75, 7.85), 'back', True, dict(skin=2, hair='short', hair_c='#2A1A12', top='#F07A2A', pants='#2F3A5A', seated=True, style='collar'), 'free', 'Revisa el ritmo y el estilo de cada edición.', 'Sin tareas ahora'),
    ('Diseño de carruseles', 'Edición', (1.75, 9.85), 'back', True, dict(skin=1, hair='pony', hair_c='#C9902E', top='#8F98D6', pants='#2A2A30', seated=True, style='stripes'), 'free', 'Arma tus carruseles de Instagram.', 'Sin tareas ahora'),
    ('Diseñador', 'Edición', (1.75, 11.85), 'back', True, dict(skin=4, hair='buzz', hair_c='#141010', top='#FE7295', pants='#E9E1D3', seated=True, style='tee'), 'free', 'Hace portadas y piezas gráficas.', 'Listo para tu próxima portada'),
    # Inteligencia (pared derecha)
    ('Banco de ideas', 'Inteligencia', (2.85, 1.75), 'back', False, dict(skin=0, hair='bun', hair_c='#8A3B1E', top='#4560EF', pants='#2A2A30', seated=True, style='tee'), 'free', 'Guarda tus ideas para que no se pierdan.', '24 ideas guardadas'),
    ('Referenciador', 'Inteligencia', (4.85, 1.75), 'back', False, dict(skin=2, hair='spiky', hair_c='#1A1A1A', top='#BF834D', pants='#3A3A40', seated=True, style='hoodie'), 'free', 'Busca videos de otros que te sirvan de ejemplo.', 'Sin tareas ahora'),
    ('Viralidad', 'Inteligencia', (6.85, 1.75), 'back', False, dict(skin=1, hair='long', hair_c='#2A1A12', top='#E8457A', pants='#2F3A5A', seated=True, style='tee'), 'work', 'Mira qué temas están creciendo hoy.', 'Revisando tendencias de salud dental'),
    ('Estratega digital', 'Inteligencia', (8.85, 1.75), 'back', False, dict(skin=3, hair='short', hair_c='#141010', top='#5FD39A', pants='#24242A', seated=True, style='collar', glasses=True), 'free', 'Arma el plan de cada mes.', 'El plan de enero ya está listo'),
    ('Actualizaciones', 'Inteligencia', (10.85, 1.75), 'back', False, dict(skin=0, hair='short', hair_c='#D9B25A', top='#7A6FD0', pants='#3A3A40', seated=True, style='stripes'), 'free', 'Te avisa de cambios en las redes.', 'Sin tareas ahora'),
    # Dirección (centro, alfombra naranja)
    ('Director', 'Dirección', (5.55, 5.55), 'south', False, dict(skin=2, hair='short', hair_c='#1A1210', top='#23283A', pants='#23283A', style='suit', beard=True, seated=True), 'boss', 'Coordina al equipo y habla contigo.', 'Toca para hablar con él'),
    ('Director creativo', 'Dirección', (5.4, 8.1), 'front', True, dict(skin=0, hair='long', hair_c='#B0381E', top='#FE7295', pants='#2A2A30', style='vest', seated=True), 'free', 'Cuida que todo se vea como tu marca.', 'Las portadas de la semana ya están aprobadas'),
    ('Project manager', 'Dirección', (8.1, 5.4), 'front', False, dict(skin=4, hair='bob', hair_c='#141010', top='#BF834D', pants='#24242A', style='collar', glasses=True, seated=True), 'free', 'Ordena las tareas y las fechas.', 'Todo va a tiempo'),
    ('Jefe de Calidad', 'Dirección', (8.75, 8.75), 'back', False, dict(skin=1, hair='short', hair_c='#5A3A22', top='#2E8F7E', pants='#2F3A5A', style='collar', seated=True), 'wait', 'Revisa cada pieza antes de que salga.', 'Te toca aprobar 3 videos'),
    # Distribución (derecha, frente a la ventana)
    ('Gerente de redes', 'Distribución', (12.05, 4.25), 'back', True, dict(skin=2, hair='pony', hair_c='#1E1410', top='#4560EF', pants='#E9E1D3', seated=True, style='tee', headset=True), 'work', 'Publica en tus redes a la mejor hora.', 'Programando 3 publicaciones'),
    ('Community manager', 'Distribución', (12.05, 6.75), 'back', True, dict(skin=0, hair='curly', hair_c='#C9902E', top='#E0482B', pants='#2A2A30', seated=True, style='hoodie'), 'free', 'Responde comentarios y mensajes.', 'No hay mensajes pendientes'),
    # Análisis (abajo a la izquierda)
    ('Analizador', 'Análisis', (4.55, 12.05), 'back', False, dict(skin=3, hair='bun', hair_c='#141010', top='#7F86C9', pants='#24242A', seated=True, style='collar', glasses=True), 'free', 'Lee tus números y te dice qué funcionó.', 'El informe del lunes ya está listo'),
]

# ------------------------------------------------------------------ suelo y paredes
ZONE_RUGS = [  # (i0, j0, i1, j1, color, borde)
    (0.0, 0.0, 2.6, 4.9, '#B9773F', '#8E5527'),     # Guion
    (0.0, 5.0, 2.6, 13.0, '#C8452E', '#93301F'),    # Edición
    (2.7, 0.0, 13.0, 2.6, '#2F7F7A', '#1F5A56'),    # Inteligencia
    (4.2, 4.2, 9.8, 9.8, '#E8792F', '#B85418'),     # Dirección
    (10.2, 3.6, 13.0, 9.0, '#D9647F', '#A8435C'),   # Distribución
    (3.2, 10.2, 6.4, 13.0, '#7F86C9', '#5A61A3'),   # Análisis
]

def floor_and_walls(cv, mode):
    base = cv.base.load(); emit = cv.emit.load()
    rnd = random.Random(7)
    noise = {}
    for y in range(H):
        for x in range(W):
            u = (x - OX) / TW; v = (y - OY) / TH
            i = (u + v) / 2; j = (v - u) / 2
            if 0 <= i < N and 0 <= j < N:
                # baldosa cálida tipo parqué: tablas a lo largo de i, desfasadas
                plank = math.floor(j * 4)
                off = (plank * 0.37) % 1
                fi = (i + off) % 1
                c = rgb('#D7A56E') if plank % 2 else rgb('#CF9B63')
                if fi < 0.045: c = rgb('#A9733F')
                elif (j * 4) % 1 < 0.13: c = rgb('#B9814B')
                key = (math.floor(i + off), plank)
                if key not in noise: noise[key] = rnd.uniform(.94, 1.05)
                c = shade(c, noise[key] * (1.0 + 0.02 * ((x * 7 + y * 13) % 3 - 1)))
                # alfombras de zona
                for (a0, b0, a1, b1, col, brd) in ZONE_RUGS:
                    if a0 <= i < a1 and b0 <= j < b1:
                        di = min(i - a0, a1 - i); dj = min(j - b0, b1 - j)
                        d = min(di, dj)
                        if d < 0.09: c = rgb(brd)
                        elif d < 0.2: c = shade(rgb(col), 1.12)
                        elif 0.3 < d < 0.36: c = shade(rgb(col), .88)
                        else:
                            c = rgb(col)
                            if (math.floor(i * 4) + math.floor(j * 4)) % 2 == 0: c = shade(c, .95)
                        break
                base[x, y] = c; emit[x, y] = (0, 0, 0, 0)
    # canto del suelo (grosor)
    th = 7
    cv.poly([P(N, 0), P(N, N), P(N, N, -th), P(N, 0, -th)], rgb('#7A4A26'))
    cv.poly([P(0, N), P(N, N), P(N, N, -th), P(0, N, -th)], rgb('#94603A'))
    cv.line([P(0, N), P(N, N), P(N, 0)], rgb('#E2B47E'))
    # paredes
    wallpaper(cv, mode)

def wallpaper(cv, mode):
    base = cv.base.load(); emit = cv.emit.load()
    cream_l, cream_r = rgb('#F4E6BC'), rgb('#E6D3A0')
    band_l, band_r = rgb('#E99A4E'), rgb('#D98A42')
    for y in range(H):
        for x in range(W):
            # pared izquierda: puntos (0, j, z) — x = OX - 16 j
            j = (OX - x) / TW
            if 0 <= j <= N:
                yf = OY + TH * j; z = yf - y
                if 0 <= z <= WALL_H:
                    if z < 3: c = rgb('#5E211A')
                    elif z < 7: c = rgb('#7B2E24')
                    elif z < 8: c = rgb('#4A1A14')
                    elif z < 30: c = band_l if z > 9 else shade(band_l, .85)
                    elif z < 32: c = rgb('#B5602C')
                    else:
                        c = cream_l
                        if math.floor(j * 8) % 2 == 0: c = shade(c, .975)
                        if (x + round(z)) % 23 == 0: c = shade(c, .96)
                    base[x, y] = c; emit[x, y] = (0, 0, 0, 0)
            # pared derecha: puntos (i, 0, z) — x = OX + 16 i
            i = (x - OX) / TW
            if 0 <= i <= N:
                yf = OY + TH * i; z = yf - y
                if 0 <= z <= WALL_H:
                    if z < 3: c = rgb('#4E1B15')
                    elif z < 7: c = rgb('#6A271E')
                    elif z < 8: c = rgb('#3E1610')
                    elif z < 30: c = band_r if z > 9 else shade(band_r, .85)
                    elif z < 32: c = rgb('#A45526')
                    else:
                        c = cream_r
                        if math.floor(i * 8) % 2 == 0: c = shade(c, .975)
                    base[x, y] = c; emit[x, y] = (0, 0, 0, 0)
    # canto superior de las paredes y esquina
    t = 4
    cv.poly([P(0, N, WALL_H), P(0, 0, WALL_H), (P(0, 0, WALL_H)[0], P(0, 0, WALL_H)[1] - t), (P(0, N, WALL_H)[0] - 0, P(0, N, WALL_H)[1] - t)], rgb('#FFF3D0'))
    cv.poly([P(0, 0, WALL_H), P(N, 0, WALL_H), (P(N, 0, WALL_H)[0], P(N, 0, WALL_H)[1] - t), (P(0, 0, WALL_H)[0], P(0, 0, WALL_H)[1] - t)], rgb('#FFF3D0'))
    lx, ly = P(0, N, WALL_H); rx, ry = P(N, 0, WALL_H); cx, cy = P(0, 0, WALL_H)
    cv.line([(lx, ly - t), (cx, cy - t), (rx, ry - t)], OUT)
    cv.line([(lx, ly - t), (lx, P(0, N)[1])], OUT)
    cv.line([(rx, ry - t), (rx, P(N, 0)[1])], OUT)
    cv.line([(cx, cy), (cx, P(0, 0)[1])], shade(cream_r, .8))

# ------------------------------------------------------------------ elementos de pared
def on_left(j, z):  # punto en la pared izquierda
    return P(0, j, z)

def on_right(i, z):
    return P(i, 0, z)

SKY = {
    'm': ('#8FD3FF', '#CDEBFF', '#FFFFFF'),
    't': ('#F07A2A', '#FFB36B', '#FFE0A8'),
    'n': ('#0E1838', '#1C2B5C', '#F4F1D0'),
}

def window(cv, side, a0, a1, z0, z1, mode):
    on = on_left if side == 'L' else on_right
    sky, sky2, star = [rgb(c) for c in SKY[mode]]
    quad = lambda a, b, za, zb: [on(a, za), on(b, za), on(b, zb), on(a, zb)]
    cv.poly(quad(a0 - .12, a1 + .12, z0 - 4, z1 + 4), rgb('#6E3B1E'))           # marco
    cv.poly(quad(a0, a1, z0, z1), sky, emissive=(mode == 'n'))                   # cielo
    cv.poly(quad(a0, a1, z0, (z0 + z1) / 2), sky2, emissive=(mode == 'n'))
    if mode == 'n':
        for k, (fa, fz) in enumerate([(.2, .8), (.55, .62), (.8, .9), (.35, .35), (.7, .25)]):
            x, y = on(a0 + (a1 - a0) * fa, z0 + (z1 - z0) * fz); cv.px(x, y, star, emissive=True)
        x, y = on(a0 + (a1 - a0) * .7, z0 + (z1 - z0) * .72)
        cv.db.ellipse((x - 2, y - 2, x + 2, y + 2), fill=star); cv.de.ellipse((x - 2, y - 2, x + 2, y + 2), fill=star)
    elif mode == 'm':
        x, y = on(a0 + (a1 - a0) * .3, z0 + (z1 - z0) * .7)
        for dx, dy, r in [(0, 0, 3), (4, -1, 3), (-3, 1, 2)]:
            cv.db.ellipse((x + dx - r, y + dy - r // 2, x + dx + r, y + dy + r // 2), fill=rgb('#FFFFFF'))
    mid = (a0 + a1) / 2
    cv.line([on(mid, z0), on(mid, z1)], rgb('#6E3B1E'))
    cv.line([on(a0, (z0 + z1) / 2), on(a1, (z0 + z1) / 2)], rgb('#6E3B1E'))
    cv.poly(quad(a0 - .12, a1 + .12, z0 - 4, z0 - 6), rgb('#F8EBD0'))            # alféizar
    cv.poly(quad(a0 - .12, a1 + .12, z0 - 6, z1 + 4), None, outline=OUT)

def frame_pic(cv, side, a0, a1, z0, z1, art):
    on = on_left if side == 'L' else on_right
    quad = lambda a, b, za, zb: [on(a, za), on(b, za), on(b, zb), on(a, zb)]
    cv.poly(quad(a0, a1, z0, z1), rgb('#C9962E'), outline=OUT)
    cv.poly(quad(a0 + .08, a1 - .08, z0 + 2, z1 - 2), rgb(art[0]))
    cv.poly(quad(a0 + .08, a1 - .08, z0 + 2, (z0 + z1) / 2), rgb(art[1]))
    x, y = on((a0 + a1) / 2, z0 + (z1 - z0) * .62)
    cv.db.ellipse((x - 2, y - 2, x + 2, y + 2), fill=rgb(art[2]))

def sconce(cv, side, a, z, mode):
    on = on_left if side == 'L' else on_right
    x, y = on(a, z)
    cv.rect((x - 1, y, x + 1, y + 4), rgb('#8A6A2A'))
    glow = rgb('#FFE6A0') if mode == 'n' else rgb('#FFF4D6')
    WALL_LIGHTS.append((x, y - 2))
    cv.poly([(x - 3, y - 5), (x + 3, y - 5), (x + 2, y), (x - 2, y)], glow, outline=rgb('#B08A3A'), emissive=(mode == 'n'))

def clock(cv, side, a, z):
    on = on_left if side == 'L' else on_right
    x, y = on(a, z)
    cv.db.ellipse((x - 5, y - 5, x + 5, y + 5), fill=rgb('#FFFDF5'), outline=OUT)
    cv.de.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(0, 0, 0, 0))
    cv.line([(x, y), (x, y - 3)], OUT); cv.line([(x, y), (x + 3, y + 1)], rgb('#C8452E'))

WALL_LIGHTS = []
SIGNS = []  # (texto, lado, a0, a1, z0, z1, color) — el texto va en HTML

def sign(cv, side, a0, a1, z0, z1, col, text):
    on = on_left if side == 'L' else on_right
    quad = lambda a, b, za, zb: [on(a, za), on(b, za), on(b, zb), on(a, zb)]
    cv.poly(quad(a0, a1, z0, z1), rgb('#3A2418'), outline=OUT)
    cv.poly(quad(a0 + .06, a1 - .06, z0 + 2, z1 - 2), shade(rgb(col), .55))
    cv.line([on(a0 + .06, z1 - 2), on(a1 - .06, z1 - 2)], shade(rgb(col), .9))
    SIGNS.append((text, side, a0, a1, z0, z1, col))

# ------------------------------------------------------------------ muebles
def desk_wall(cv, side, a, mode, lit, base=0.0, half=0.8):
    """Escritorio contra una pared (o un muro bajo) con el monitor mirando a la sala."""
    if base:
        sub = Canvas.__new__(Canvas); sub.__dict__.update(cv.__dict__)
        global OX, OY
        if side == 'L':
            ox0, oy0 = OX, OY
            OX, OY = OX + round(base * TW), OY + round(base * TH)
            try: desk_wall(cv, side, a, mode, lit, 0.0, half)
            finally: OX, OY = ox0, oy0
        else:
            ox0, oy0 = OX, OY
            OX, OY = OX - round(base * TW), OY + round(base * TH)
            try: desk_wall(cv, side, a, mode, lit, 0.0, half)
            finally: OX, OY = ox0, oy0
        return
    t, l, r = wood('#B9773F')
    m = a + 0.3      # el monitor va corrido para que la persona no lo tape
    k = a - 0.15     # teclado delante de la persona
    if side == 'L':   # contra la pared izquierda: ocupa i 0.1..0.95
        box(cv, 0.1, a - half, 0.85, 2 * half, 0, 13, t, l, r)
        box(cv, 0.25, m - 0.55, 0.18, 0.85, 13, 12, rgb('#3A3D45'), rgb('#2A2C33'), rgb('#22242A'))
        scr = [P(0.43, m - 0.47, 15), P(0.43, m + 0.22, 15), P(0.43, m + 0.22, 23), P(0.43, m - 0.47, 23)]
        lines = [(P(0.43, m - 0.40, zz), P(0.43, m - 0.40 + w, zz)) for zz, w in ((21, .5), (19, .3), (17, .5))]
        box(cv, 0.55, k - 0.3, 0.25, 0.6, 13, 1, rgb('#E8E8E8'), rgb('#BDBDBD'), rgb('#A8A8A8'), outline=False)
        box(cv, 0.6, a - half + 0.15, 0.14, 0.14, 13, 3, rgb('#F4F1EA'), rgb('#D8D2C4'), rgb('#C4BDAE'))
    else:             # contra la pared derecha
        box(cv, a - half, 0.1, 2 * half, 0.85, 0, 13, t, l, r)
        box(cv, m - 0.55, 0.25, 0.85, 0.18, 13, 12, rgb('#3A3D45'), rgb('#2A2C33'), rgb('#22242A'))
        scr = [P(m - 0.47, 0.43, 15), P(m + 0.22, 0.43, 15), P(m + 0.22, 0.43, 23), P(m - 0.47, 0.43, 23)]
        lines = [(P(m - 0.40, 0.43, zz), P(m - 0.40 + w, 0.43, zz)) for zz, w in ((21, .5), (19, .3), (17, .5))]
        box(cv, k - 0.3, 0.55, 0.6, 0.25, 13, 1, rgb('#E8E8E8'), rgb('#BDBDBD'), rgb('#A8A8A8'), outline=False)
        box(cv, a - half + 0.15, 0.6, 0.14, 0.14, 13, 3, rgb('#F4F1EA'), rgb('#D8D2C4'), rgb('#C4BDAE'))
    cv.poly(scr, rgb('#8FE3FF') if lit else rgb('#30343C'), emissive=lit)
    if lit:
        for p0, p1 in lines:
            cv.line([p0, p1], rgb('#2E6E8A'), emissive=True)
        cv.px(scr[3][0] + 2, scr[3][1] + 2, rgb('#FFFFFF'), emissive=True)
    SCREENS.append((scr, lit))

def desk_free(cv, i0, j0, wi, wj, screen_side, lit):
    """Escritorio suelto con monitor mirando hacia la persona (de espaldas a ti)."""
    t, l, r = wood('#A86A3A')
    box(cv, i0, j0, wi, wj, 0, 13, t, l, r)
    if screen_side == 'j':  # persona en j mayor, pantalla en la cara izquierda (+j)
        a = i0 + wi / 2
        box(cv, a - 0.45, j0 + 0.2, 0.85, 0.18, 13, 12, rgb('#3A3D45'), rgb('#2A2C33'), rgb('#22242A'))
        scr = [P(a - 0.37, j0 + 0.38, 15), P(a + 0.32, j0 + 0.38, 15), P(a + 0.32, j0 + 0.38, 23), P(a - 0.37, j0 + 0.38, 23)]
        cv.poly(scr, rgb('#8FE3FF') if lit else rgb('#30343C'), emissive=lit)
        if lit:
            for k, zz in enumerate((21, 19, 17)):
                cv.line([P(a - 0.30, j0 + 0.38, zz), P(a - 0.30 + (0.5 if k != 1 else 0.3), j0 + 0.38, zz)], rgb('#2E6E8A'), emissive=True)
        SCREENS.append((scr, lit))
        box(cv, a - 0.3, j0 + 0.5, 0.6, 0.22, 13, 1, rgb('#E8E8E8'), rgb('#BDBDBD'), rgb('#A8A8A8'), outline=False)
    else:  # persona en i mayor, pantalla en la cara derecha (+i)
        a = j0 + wj / 2
        box(cv, i0 + 0.2, a - 0.45, 0.18, 0.85, 13, 12, rgb('#3A3D45'), rgb('#2A2C33'), rgb('#22242A'))
        scr = [P(i0 + 0.38, a - 0.37, 15), P(i0 + 0.38, a + 0.32, 15), P(i0 + 0.38, a + 0.32, 23), P(i0 + 0.38, a - 0.37, 23)]
        cv.poly(scr, rgb('#8FE3FF') if lit else rgb('#30343C'), emissive=lit)
        SCREENS.append((scr, lit))
        box(cv, i0 + 0.5, a - 0.3, 0.22, 0.6, 13, 1, rgb('#E8E8E8'), rgb('#BDBDBD'), rgb('#A8A8A8'), outline=False)

def chair(cv, i, j, back_dir, col='#3A3D45'):
    t, l, r = three(col)
    box(cv, i - 0.28, j - 0.28, 0.56, 0.56, 6, 3, t, l, r)
    box(cv, i - 0.05, j - 0.05, 0.1, 0.1, 0, 6, rgb('#2A2A2E'), rgb('#222226'), rgb('#1A1A1E'), outline=False)
    if back_dir == '+i':
        box(cv, i + 0.2, j - 0.28, 0.12, 0.56, 9, 13, t, l, r)
    elif back_dir == '+j':
        box(cv, i - 0.28, j + 0.2, 0.56, 0.12, 9, 13, t, l, r)
    elif back_dir == '-i':
        box(cv, i - 0.32, j - 0.28, 0.12, 0.56, 9, 15, t, l, r)
    elif back_dir == '-j':
        box(cv, i - 0.28, j - 0.32, 0.56, 0.12, 9, 15, t, l, r)

def plant(cv, i, j, big=False):
    box(cv, i - 0.22, j - 0.22, 0.44, 0.44, 0, 9, rgb('#C8643A'), rgb('#A84E2A'), rgb('#8C3F22'))
    x, y = P(i, j, 9)
    leaves = [(0, -10, 7), (-6, -6, 5), (6, -6, 5), (-3, -15, 5), (4, -14, 5), (0, -4, 5)]
    if big: leaves += [(-8, -14, 5), (8, -12, 5), (0, -21, 5)]
    for dx, dy, r in leaves:
        cv.db.ellipse((x + dx - r, y + dy - r, x + dx + r, y + dy + r), fill=rgb('#2E7A45'), outline=OUT)
        cv.de.ellipse((x + dx - r, y + dy - r, x + dx + r, y + dy + r), fill=(0, 0, 0, 0))
    for dx, dy, r in leaves:
        cv.db.ellipse((x + dx - r + 1, y + dy - r + 1, x + dx + r - 2, y + dy + r - 2), fill=rgb('#3E9A58'))
        cv.px(x + dx - 2, y + dy - 2, rgb('#7FD08A'))

def floor_lamp(cv, i, j, mode, lights):
    box(cv, i - 0.12, j - 0.12, 0.24, 0.24, 0, 2, rgb('#3A3A40'), rgb('#2A2A2E'), rgb('#222226'))
    x, y = P(i, j, 2)
    cv.rect((x, y - 30, x + 1, y), rgb('#2A2A2E'))
    on = mode == 'n'
    shade_c = rgb('#FFE2A0') if on else rgb('#F4E1B8')
    cv.poly([(x - 5, y - 30), (x + 6, y - 30), (x + 8, y - 38), (x - 7, y - 38)], shade_c, outline=OUT, emissive=on)
    cv.poly([(x - 5, y - 30), (x + 6, y - 30), (x + 6, y - 31), (x - 5, y - 31)], shade(shade_c, .85), emissive=on)
    lights.append((x, y, 48))

def sofa(cv, i0, j0, wi, wj, col, back):
    t, l, r = three(col)
    box(cv, i0, j0, wi, wj, 0, 7, t, l, r)
    if back == '-i':
        box(cv, i0, j0, 0.3, wj, 7, 9, shade(t, 1.05), l, r)
        box(cv, i0, j0 - 0.0, wi, 0.25, 7, 5, t, l, r); box(cv, i0, j0 + wj - 0.25, wi, 0.25, 7, 5, t, l, r)
    else:  # '-j'
        box(cv, i0, j0, wi, 0.3, 7, 9, shade(t, 1.05), l, r)
        box(cv, i0, j0, 0.25, wj, 7, 5, t, l, r); box(cv, i0 + wi - 0.25, j0, 0.25, wj, 7, 5, t, l, r)

def bookshelf(cv, side, a, mode):
    if side == 'R':
        t, l, r = wood('#7A4A26')
        box(cv, a, 0.05, 1.3, 0.45, 0, 40, t, l, r)
        cols = ['#E0482B', '#4560EF', '#5FD39A', '#F2C14E', '#FE7295', '#2E8F7E']
        for row, zz in enumerate((6, 18, 30)):
            k = 0; ii = a + 0.08
            while ii < a + 1.2:
                w = 0.12 + 0.04 * ((row + k) % 2)
                c = rgb(cols[(row * 2 + k) % len(cols)])
                cv.poly([P(ii, 0.5, zz), P(ii + w, 0.5, zz), P(ii + w, 0.5, zz + 8 + (k % 3)), P(ii, 0.5, zz + 8 + (k % 3))], c)
                ii += w + 0.02; k += 1
            cv.line([P(a, 0.5, zz - 1), P(a + 1.3, 0.5, zz - 1)], shade(t, .6))

def water(cv, i, j):
    box(cv, i - 0.25, j - 0.25, 0.5, 0.5, 0, 20, rgb('#F2F4F7'), rgb('#D5DAE2'), rgb('#BCC3CE'))
    box(cv, i - 0.18, j - 0.18, 0.36, 0.36, 20, 10, rgb('#BFE6FF'), rgb('#8FCFF5'), rgb('#6FB6E6'))
    x, y = P(i, j + 0.25, 12); cv.rect((x - 1, y, x + 1, y + 1), rgb('#4560EF'))

def rug_table(cv):
    """Mesa central del Director con portátil."""
    t, l, r = wood('#8A4A26')
    box(cv, 6.1, 6.1, 1.8, 1.8, 0, 14, t, l, r)
    box(cv, 6.25, 6.25, 1.5, 1.5, 14, 0, shade(t, 1.08), l, r, outline=False, edge_hi=False)
    # portátil con la tapa hacia el Director
    box(cv, 6.4, 6.55, 0.6, 0.45, 14, 1, rgb('#D8DAE0'), rgb('#B0B4BC'), rgb('#9A9EA6'))
    box(cv, 6.4, 6.55, 0.6, 0.06, 15, 9, rgb('#C8CBD2'), rgb('#A6AAB2'), rgb('#8E929A'))
    # papeles, taza y planta pequeña
    box(cv, 7.1, 6.5, 0.5, 0.35, 14, 1, rgb('#FFFFFF'), rgb('#E6E6E6'), rgb('#D0D0D0'), outline=False)
    box(cv, 7.35, 7.3, 0.16, 0.16, 14, 3, rgb('#E0482B'), rgb('#B8381F'), rgb('#962C18'))
    box(cv, 6.55, 7.35, 0.4, 0.3, 14, 2, rgb('#F2C14E'), rgb('#D19E2E'), rgb('#B0821E'))

def low_wall(cv, i0, j0, wi, wj, h=18):
    box(cv, i0, j0, wi, wj, 0, h, rgb('#F7EBC8'), rgb('#E6D3A0'), rgb('#D2BC82'))
    box(cv, i0 - 0.03, j0 - 0.03, wi + 0.06, wj + 0.06, h, 2, rgb('#9A5A2E'), rgb('#7A4422'), rgb('#62361A'))

# ------------------------------------------------------------------ escena completa
SCREENS = []
def render(mode):
    global SCREENS, SIGNS, WALL_LIGHTS
    SCREENS, SIGNS, WALL_LIGHTS = [], [], []
    cv = Canvas()
    floor_and_walls(cv, mode)
    lights = []
    # pared izquierda (Guion y Edición)
    window(cv, 'L', 6.2, 7.8, 46, 76, mode)
    window(cv, 'L', 10.4, 12.0, 46, 76, mode)
    sign(cv, 'L', 1.2, 3.6, 50, 64, '#B9773F', 'Guion')
    sign(cv, 'L', 8.0, 10.3, 50, 64, '#C8452E', 'Edición')
    frame_pic(cv, 'L', 4.2, 5.2, 44, 66, ('#2F7F7A', '#8FD3FF', '#F2C14E'))
    sconce(cv, 'L', 4.0, 72, mode); sconce(cv, 'L', 9.1, 72, mode)
    # pared derecha (Inteligencia)
    window(cv, 'R', 3.4, 5.0, 46, 76, mode)
    window(cv, 'R', 9.0, 10.6, 46, 76, mode)
    sign(cv, 'R', 5.3, 8.9, 58, 72, '#2F7F7A', 'Inteligencia')
    clock(cv, 'R', 7.0, 48)
    frame_pic(cv, 'R', 11.4, 12.4, 44, 66, ('#E8792F', '#FFE0A8', '#E0482B'))
    sconce(cv, 'R', 2.4, 72, mode); sconce(cv, 'R', 11.0, 40, mode)

    items = []  # (profundidad, función)
    def add(depth, fn): items.append((depth, len(items), fn))

    # escritorios de pared
    states = {t[0]: t[6] for t in TEAM}
    for (name, zone, (pi, pj), view, mir, look, st, *_r) in TEAM:
        lit = st in ('work',)
        if zone in ('Guion', 'Edición'):
            pj = pj + 0.15
            add(0.95 + pj + 0.8, lambda pj=pj, lit=lit: desk_wall(cv, 'L', pj, mode, lit))
            add(pi + 0.3 + pj + 0.3, lambda pi=pi, pj=pj: chair(cv, pi + 0.25, pj - 0.15, '+i'))
        elif zone == 'Inteligencia':
            pi = pi + 0.15
            add(pi + 0.8 + 0.95, lambda pi=pi, lit=lit: desk_wall(cv, 'R', pi, mode, lit))
            add(pi + 0.3 + pj + 0.3, lambda pi=pi, pj=pj: chair(cv, pi - 0.15, pj + 0.25, '+j'))
    # Distribución: muro bajo hacia Dirección y 2 escritorios contra él (pantallas hacia ti)
    add(10.2 + 3.3, lambda: low_wall(cv, 10.2, 3.3, 0.15, 5.0, 16))
    for pj_, lit in ((4.4, True), (6.9, False)):
        add(10.35 + 0.95 + pj_ + 0.8, lambda pj_=pj_, lit=lit: desk_wall(cv, 'L', pj_, mode, lit, base=10.35, half=0.75))
        add(12.05 + 0.3 + pj_ + 0.3, lambda pj_=pj_: chair(cv, 12.05 + 0.25, pj_ - 0.15, '+i'))
    # Análisis: muro bajo y escritorio contra él
    add(3.0 + 10.2, lambda: low_wall(cv, 3.0, 10.2, 3.4, 0.15, 16))
    add(4.7 + 0.8 + 10.35 + 0.95, lambda: desk_wall(cv, 'R', 4.7, mode, False, base=10.35, half=0.8))
    add(4.7 + 0.3 + 12.05 + 0.3, lambda: chair(cv, 4.55, 12.05 + 0.25, '+j'))
    # Dirección
    add(7.9 + 7.9, lambda: rug_table(cv))
    add(5.3 + 5.3, lambda: chair_boss(cv))
    add(5.1 + 8.1 + 0.3, lambda: chair(cv, 5.15, 8.1, '-i', '#6E2A1A'))
    add(8.1 + 5.1 + 0.3, lambda: chair(cv, 8.1, 5.15, '-j', '#6E2A1A'))
    add(9.0 + 9.0 + 0.3, lambda: chair(cv, 9.0, 9.0, '+i', '#6E2A1A'))
    # sala de descanso (esquina delantera derecha)
    add(13.0 + 12.6, lambda: sofa(cv, 12.15, 10.3, 0.8, 2.4, '#2F7F7A', '-i'))
    add(10.6 + 12.4, lambda: box(cv, 10.6, 10.9, 0.9, 1.2, 0, 7, *wood('#8A4A26')))
    add(11.0 + 11.4 + .1, lambda: box(cv, 10.85, 11.2, 0.3, 0.3, 7, 4, rgb('#F2F4F7'), rgb('#D5DAE2'), rgb('#BCC3CE')))
    add(12.0 + 9.7, lambda: plant(cv, 12.6, 9.6, True))
    add(9.4 + 12.6, lambda: water(cv, 9.4, 12.5))
    add(8.2 + 12.6, lambda: floor_lamp(cv, 8.0, 12.5, mode, lights))
    add(12.6 + 3.0, lambda: floor_lamp(cv, 12.6, 2.95, mode, lights))
    add(12.6 + 0.9, lambda: bookshelf(cv, 'R', 11.9, mode))
    add(2.9 + 2.9, lambda: plant(cv, 2.85, 2.85, True))
    add(2.95 + 9.7, lambda: floor_lamp(cv, 2.95, 9.7, mode, lights))
    add(2.6 + 12.7, lambda: plant(cv, 2.5, 12.6))
    add(10.0 + 2.9, lambda: plant(cv, 9.9, 3.0))
    add(3.0 + 7.6, lambda: plant(cv, 3.0, 7.4))

    # personajes
    global SPRITES, PEOPLE
    PEOPLE = []
    for t in TEAM:
        name, zone, (pi, pj), view, mir, look, st, what, task = t
        sp = SPRITES[name]
        x, y = P(pi, pj)
        sx = x - sp.width // 2; sy = y - sp.height + (6 if look.get('seated') else 1)
        PEOPLE.append((name, sx, sy, sp.width, sp.height))
        def draw(sp=sp, sx=sx, sy=sy, x=x, y=y):
            cv.shadow(x, y, 8, 3)
            cv.sprite(sp, sx, sy)
        add(pi + pj + 0.05, draw)

    for _, _, fn in sorted(items):
        fn()
    return cv, lights

def desk_free_r(cv, pj_, lit):
    """Escritorio suelto de Distribución: la persona mira hacia +i (ventana derecha), pantalla en la cara izquierda."""
    t, l, r = wood('#A86A3A')
    i0, j0 = 12.35, pj_ - 0.8
    box(cv, i0, j0, 0.6, 1.6, 0, 13, t, l, r)
    # monitor con pantalla en la cara izquierda (+j) — gira hacia la sala
    box(cv, i0 + 0.05, pj_ - 0.65, 0.5, 0.16, 13, 12, rgb('#3A3D45'), rgb('#2A2C33'), rgb('#22242A'))
    scr = [P(i0 + 0.09, pj_ - 0.49, 15), P(i0 + 0.51, pj_ - 0.49, 15), P(i0 + 0.51, pj_ - 0.49, 23), P(i0 + 0.09, pj_ - 0.49, 23)]
    cv.poly(scr, rgb('#8FE3FF') if lit else rgb('#30343C'), emissive=lit)
    if lit:
        for k, zz in enumerate((21, 19, 17)):
            cv.line([P(i0 + 0.13, pj_ - 0.49, zz), P(i0 + 0.13 + (0.3 if k != 1 else 0.18), pj_ - 0.49, zz)], rgb('#2E6E8A'), emissive=True)
    SCREENS.append((scr, lit))
    box(cv, i0 + 0.1, pj_ - 0.2, 0.25, 0.6, 13, 1, rgb('#E8E8E8'), rgb('#BDBDBD'), rgb('#A8A8A8'), outline=False)

def chair_boss(cv):
    t, l, r = three('#7A2418')
    box(cv, 5.0, 5.0, 0.62, 0.62, 6, 4, t, l, r)
    box(cv, 4.88, 4.95, 0.16, 0.72, 10, 22, shade(t, 1.05), l, r)
    box(cv, 4.95, 4.88, 0.72, 0.16, 10, 22, shade(t, 1.05), l, r)

# ------------------------------------------------------------------ luz según la hora
def floor_mask():
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon([P(0, 0), P(N, 0), P(N, N), P(0, N)], fill=255)
    return m

def clip(beam):
    a = ImageChops.multiply(beam.split()[3], floor_mask())
    beam.putalpha(a); return beam

def finish(cv, lights, mode):
    img = cv.base.copy()
    if mode == 'm':
        # haz de luz suave de las ventanas
        beam = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(beam)
        for a0, a1 in ((6.2, 7.8), (10.4, 12.0)):
            d.polygon([P(0, a0), P(0, a1), P(3.2, a1 + 1.0), P(3.2, a0 + 1.0)], fill=(255, 250, 220, 34))
        for a0, a1 in ((3.4, 5.0), (9.0, 10.6)):
            d.polygon([P(a0, 0), P(a1, 0), P(a1 + 1.0, 3.2), P(a0 + 1.0, 3.2)], fill=(255, 250, 220, 34))
        img.alpha_composite(clip(beam))
        return img
    if mode == 't':
        tint = (255, 214, 170)
        lay = Image.new('RGBA', (W, H), tint + (255,))
        rgbimg = ImageChops.multiply(img.convert('RGB'), lay.convert('RGB'))
        out = Image.merge('RGBA', (*rgbimg.split(), img.split()[3]))
        beam = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(beam)
        for a0, a1 in ((6.2, 7.8), (10.4, 12.0)):
            d.polygon([P(0, a0), P(0, a1), P(4.5, a1 + 2.2), P(4.5, a0 + 2.2)], fill=(255, 150, 60, 46))
        for a0, a1 in ((3.4, 5.0), (9.0, 10.6)):
            d.polygon([P(a0, 0), P(a1, 0), P(a1 + 2.2, 4.5), P(a0 + 2.2, 4.5)], fill=(255, 150, 60, 46))
        out.alpha_composite(clip(beam))
        out.alpha_composite(cv.emit)
        return out
    # noche
    tint = (70, 78, 128)
    lay = Image.new('RGB', (W, H), tint)
    rgbimg = ImageChops.multiply(img.convert('RGB'), lay)
    out = Image.merge('RGBA', (*rgbimg.split(), img.split()[3]))
    # charcos de luz cálida de las lámparas y luz fría de las pantallas
    glow = Image.new('RGB', (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)
    for (x, y, r) in lights:
        for k in range(10, 0, -1):
            rr = r * k / 10
            c = int(120 * (1 - k / 10) ** 1.2) + 10
            g.ellipse((x - rr, y - rr / 2, x + rr, y + rr / 2), fill=(c, int(c * .78), int(c * .45)))
        g.ellipse((x - 10, y - 44, x + 10, y - 24), fill=(140, 110, 60))
    for (x, y) in WALL_LIGHTS:
        g.ellipse((x - 26, y - 22, x + 26, y + 30), fill=(120, 96, 52))
    tx, ty = P(7.0, 7.0, 14)
    g.ellipse((tx - 40, ty - 18, tx + 40, ty + 22), fill=(90, 70, 40))
    for scr, lit in SCREENS:
        if lit:
            cx = sum(p[0] for p in scr) / 4; cy = sum(p[1] for p in scr) / 4
            g.ellipse((cx - 22, cy - 14, cx + 22, cy + 18), fill=(40, 80, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(7))
    mask = img.split()[3]
    lit_rgb = ImageChops.add(out.convert('RGB'), ImageChops.multiply(glow, img.convert('RGB').point(lambda v: min(255, v + 60))))
    out = Image.merge('RGBA', (*lit_rgb.split(), mask))
    # lo que brilla (pantallas, pantallas de lámpara, ventanas) se pega sin oscurecer, con halo
    halo = cv.emit.filter(ImageFilter.GaussianBlur(3))
    hal = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hal.alpha_composite(halo)
    hal.putalpha(hal.split()[3].point(lambda a: int(a * .55)))
    out.alpha_composite(hal)
    out.alpha_composite(cv.emit)
    return out

# ------------------------------------------------------------------ salida
def data_uri(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

def build():
    global SPRITES
    SPRITES = {}
    for t in TEAM:
        name, zone, pos, view, mir, look, *_ = t
        sp = person(look, view)
        if mir: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
        SPRITES[name] = sp
    imgs = {}
    for mode in ('m', 't', 'n'):
        cv, lights = render(mode)
        imgs[mode] = finish(cv, lights, mode)
        imgs[mode].save(AQUI / f'f-escena-{mode}.png')
    # cabecitas para los globos (de frente, aunque en la sala estén de espaldas)
    heads = {}
    for t in TEAM:
        name, zone, pos, view, mir, look, *_ = t
        heads[name] = data_uri(head_icon(person(look, 'front')))
    return imgs, heads

if __name__ == '__main__':
    imgs, heads = build()
    meta = dict(people=PEOPLE, signs=SIGNS, screens=[(s, l) for s, l in SCREENS],
                team=[dict(name=t[0], zone=t[1], state=t[6], what=t[7], task=t[8]) for t in TEAM])
    (AQUI / 'f-meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    import f_html
    f_html.write(imgs={k: data_uri(v) for k, v in imgs.items()}, heads=heads, meta=meta)
    print('ok')
