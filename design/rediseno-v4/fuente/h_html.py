"""Arma h-oficina.html sobre h-template.html. Las imágenes de la escena se cargan por ruta
relativa (h-escena-d.png y h-escena-n.png). Los globos se colocan solos: se prueba cada
posición sobre la cabeza y se queda la primera que no tapa a nadie ni a un letrero."""
from pathlib import Path
from html import escape
import json, math

AQUI = Path(__file__).resolve().parent
CX, CY, TW, TH = 428, 150, 32, 16

def P(i, j, z=0):
    return CX + (i - j) * TW, CY + (i + j) * TH - z

SIGN_TEXT = ['Guion', 'Edición', 'Inteligencia']
FLOOR_LABELS = [
    ('Dirección', 11.85, 9.3, '#F07A2A'),
    ('Distribución', 17.3, 6.9, '#E0607E'),
    ('Análisis', 6.9, 17.3, '#6F78D6'),
    ('Café y descanso', 16.7, 16.7, '#5BAA6A'),
]
BUBBLES = [('Guionista', '2 guiones para el lunes'), ('Gerente de redes', '3 publicaciones hoy')]
WAIT = ('Jefe de Calidad', 'Te toca aprobar 3 videos')
IDS = {'Director creativo': 'creativo', 'Project manager': 'pm', 'Director': 'director', 'Jefe de Calidad': 'calidad',
       'Banco de ideas': 'ideas', 'Referenciador': 'referentes', 'Viralidad': 'viralidad', 'Estratega digital': 'estratega',
       'Actualizaciones': 'actualizaciones', 'Guionista': 'guion', 'Experto en historias': 'historias', 'Editor de video': 'editor',
       'Director de edición': 'estilo', 'Diseño de carruseles': 'carruseles', 'Diseñador': 'disenador', 'Gerente de redes': 'redes',
       'Community manager': 'comunidad', 'Analizador': 'analista'}
TIP_LEFT = {'Gerente de redes', 'Community manager', 'Actualizaciones', 'Estratega digital', 'Project manager', 'Viralidad', 'Referenciador'}
BH = 36            # alto del globo (2 líneas)
PAD = 6            # aire mínimo alrededor de cada persona

def tw(name, text):
    return round(max(len(name) * 6.9, len(text) * 6.5) + 32 + 7 + 2 + 11 + 2)

def hit(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

def visible(ppl):
    """Caja visible de cada persona: al Director lo tapa la mesa de la cintura para abajo."""
    v = {}
    for n, (x, y, w, h, ax, ay) in ppl.items():
        if n == 'Director':
            h = 360 - y                       # de la cintura para abajo está bajo la mesa
        v[n] = (x, y, w, h)
    return v

def place(name, w, ppl, blocked, bhh=BH, step=1, pad=PAD, max_stem=46):
    """Busca el globo más cercano a la cabeza que no tape a nadie (ni letreros ni placas).
    Devuelve left, top y la cola: del pico del globo (tx) a la cabeza (ax, hy)."""
    bx, by, bw, bh, ax, ay = ppl[name]
    hy = by - 2
    vis = visible(ppl)
    others = [(x - pad, y - pad, x + ww + pad, y + hh + pad) for n, (x, y, ww, hh) in vis.items() if n != name]
    best = None
    for top in range(int(hy - 7 - bhh - max_stem), int(hy - 7 - bhh) + 1, 1):
        for left in range(int(ax - w - max_stem), int(ax + max_stem), step):
            r = (left, top, left + w, top + bhh)
            if left < 6 or left + w > 850 or top < 0:
                continue
            tx = min(max(ax, left + 14), left + w - 14)
            tipy = top + bhh + 7
            stem = math.hypot(ax - tx, hy - tipy)
            if stem > max_stem or (best and stem >= best[0]):
                continue
            if any(hit(r, o) for o in others) or any(hit(r, b) for b in blocked):
                continue
            best = (stem, left, top, tx, tipy)
    if not best:
        raise SystemExit(f'sin lugar para el globo de {name}')
    stem, left, top, tx, tipy = best
    return left, top, tx, tipy, ax, hy

def stem_html(tx, tipy, ax, hy):
    L = math.hypot(ax - tx, hy - tipy)
    if L < 3:
        return ''
    ang = math.degrees(math.atan2(hy - tipy, ax - tx))
    return (f'<i class="stem" style="left:{tx:.0f}px;top:{tipy:.0f}px;width:{L:.0f}px;transform:rotate({ang:.1f}deg)"></i>')

def write(heads, meta):
    team = {t['name']: t for t in meta['team']}
    ppl = {p[0]: p[1:] for p in meta['people']}
    o = []
    o.append('<img class="room d" src="h-escena-d.png" width="856" height="720" alt="">')
    o.append('<img class="room n" src="h-escena-n.png" width="856" height="720" alt="">')
    o.append('<p class="sr">Tu oficina vista desde arriba: el Director en la isla del centro y cada área en su espacio alrededor.</p>')
    signs_out = []
    blocked = [(12, 10, 300, 54), (0, 668, 300, 712), (580, 668, 856, 712)]   # placas de la oficina
    for text, (side, a0, a1, z0, z1) in zip(SIGN_TEXT, meta['signs']):
        x, y = P(0, a1, z1) if side == 'L' else P(a0, 0, z1)
        w = (a1 - a0) * TW; h = z1 - z0
        o.append(f'<div class="wsign {side}" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.0f}px;height:{h:.0f}px" aria-hidden="true">{escape(text)}</div>')
        y2 = y + (w / 2 if side == 'R' else -w / 2)
        blocked.append((x, min(y, y2), x + w, max(y, y2) + h))
        signs_out.append(dict(texto=text, tipo='pared', x=round(x, 1), y=round(min(y, y2), 1), w=round(w, 1), h=round(abs(y2 - y) + h, 1)))
    for text, i, j, col in FLOOR_LABELS:
        x, y = P(i, j)
        o.append(f'<div class="flabel" style="left:{x:.0f}px;top:{y:.0f}px" aria-hidden="true"><i style="background:{col}"></i>{escape(text)}</div>')
        blocked.append((x - len(text) * 4.5 - 20, y - 13, x + len(text) * 4.5 + 20, y + 13))
        signs_out.append(dict(texto=text, tipo='piso', x=round(x - len(text) * 4.5 - 20, 1), y=round(y - 13, 1), w=round(len(text) * 9 + 40, 1), h=26))
    # Director: su etiqueta también ocupa lugar
    bx, by, bw, bh, ax, ay = ppl['Director']
    blocked.append((ax - 90, by - 40, ax + 90, by - 6))
    # personas
    for name, (bx, by, bw, bh, ax, ay) in ppl.items():
        t = team[name]
        w = max(44, bw); h = max(44, bh)
        L, T = bx - (w - bw) / 2, by
        if t['state'] == 'boss':
            o.append(f'<button class="boss" type="button" aria-label="Hablar con el Director" style="left:{L:.0f}px;top:{T:.0f}px;width:{w:.0f}px;height:{h:.0f}px">'
                     '<span class="boss-tag" aria-hidden="true"><svg class="ico" viewBox="0 0 24 24"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>Hablar con el Director</span></button>')
            continue
        st = {'work': ('st-work', 'Trabajando'), 'wait': ('st-wait', 'Te espera'), 'free': ('st-free', 'Libre')}[t['state']]
        side = ' tip-l' if name in TIP_LEFT else ''
        o.append(f'<div class="agent" style="left:{L:.0f}px;top:{T:.0f}px;width:{w:.0f}px;height:{h:.0f}px">'
                 f'<button class="hit" type="button" aria-label="{escape(name)}: {escape(t["task"])}"></button>'
                 f'<div class="tip{side}" role="tooltip"><b>{escape(name)}</b><span class="st {st[0]}">{st[1]} · {escape(t["zone"])}</span>'
                 f'<p>{escape(t["what"])}</p><p class="task">{escape(t["task"])}</p></div></div>')
    # globos: el que te espera primero (tiene que ir sobre su cabeza)
    placed = []
    name, text = WAIT
    w = 186; bhh = 32
    left, top, tx, tipy, ax, hy = place(name, w, ppl, blocked, bhh=bhh, pad=3, max_stem=10)
    o.append(f'<div class="hb wait" role="status" aria-label="{escape(name)}: {escape(text)}" style="left:{left:.0f}px;top:{top:.0f}px;width:{w}px;height:{bhh}px;--tx:{tx - left:.0f}px">'
             f'<span class="bang" aria-hidden="true">!</span><span aria-hidden="true"><b>Te toca aprobar 3 videos</b></span></div>')
    o.append(stem_html(tx, tipy, ax, hy))
    blocked.append((left - 4, top - 4, left + w + 4, top + bhh + 4)); placed.append((name, left, top, w))
    for name, text in BUBBLES:
        w = tw(name, text)
        left, top, tx, tipy, ax, hy = place(name, w, ppl, blocked, max_stem=46 if name == 'Guionista' else 72)
        o.append(f'<div class="hb" style="left:{left:.0f}px;top:{top:.0f}px;width:{w}px;height:{BH}px;--tx:{tx - left:.0f}px">'
                 f'<img src="{heads[name]}" alt=""><span><b>{escape(name)}</b>{escape(text)}</span></div>')
        o.append(stem_html(tx, tipy, ax, hy))
        blocked.append((left - 4, top - 4, left + w + 4, top + BH + 4)); placed.append((name, left, top, w))
    print('globos:', json.dumps([(n, round(l), round(t), w) for n, l, t, w in placed], ensure_ascii=False))
    vis = visible(ppl)
    gente = []
    for name, (bx, by, bw, bh, ax, ay) in ppl.items():
        vx, vy, vw, vh = vis[name]
        gente.append(dict(id=IDS[name], nombre=name, x=round(vx, 1), y=round(vy, 1), w=round(vw, 1), h=round(vh, 1),
                          cabeza=[round(ax, 1), round(by, 1)], pie=[round(ax, 1), round(ay, 1)]))
    bx, by, bw, bh, ax, ay = ppl['Director']
    out = dict(
        nota='Coordenadas en px CSS sobre la escena de 856×720 (las imágenes h-escena-*.png son 428×360 y se muestran a 2×). '
             'x, y, w, h: caja visible de cada personaje. cabeza: punto de arriba de la cabeza; pie: donde pisa.',
        escena=dict(w=856, h=720, imagen_dia='h-escena-d.png', imagen_noche='h-escena-n.png', escala=2),
        personajes=gente,
        director=dict(id='director', zona_clic=dict(x=round(bx, 1), y=round(by, 1), w=round(bw, 1), h=round(360 - by, 1)), boton_hablar=dict(x=round(ax - 94, 1), y=round(by - 36, 1), w=188, h=30)),
        letreros=signs_out,
        globos=[dict(id=IDS[n], x=round(l), y=round(t), w=w) for n, l, t, w in placed])
    (AQUI / 'h-escena-meta.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
    tpl = (AQUI / 'h-template.html').read_text()
    html = tpl.replace('<!--SCENE-->', '\n'.join(o)).replace('<!--OVER-->', '')
    (AQUI.parent / 'h-oficina.html').write_text(html)
