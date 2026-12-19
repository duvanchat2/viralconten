"""Arma f-oficina.html: la escena PNG (mañana, tarde, noche) y, encima, en HTML,
letreros, globos, «!», parpadeo de pantallas, zonas de toque y tarjetas."""
from pathlib import Path
from html import escape

AQUI = Path(__file__).resolve().parent
S = 2                      # la escena se muestra a 2x exactos
OX, OY = 214, 108          # mismo origen que gen_f.py

def P(i, j, z=0):
    return OX + (i - j) * 16, OY + (i + j) * 8 - z

# Globos al estilo juego: se apilan arriba de la sala, como en los juegos de este tipo,
# y una línea fina baja hasta la cabeza de cada uno. (persona, texto, left, top, x de salida de la línea)
BUBBLES = [
    ('Guionista',        '2 guiones para el lunes',        140, 64, 380),
    ('Gerente de redes', 'Programando 3 publicaciones',    500, 64, 770),
    ('Editor de video',  'Cortando «Brackets: 5 dudas»',    20, 104, 296),
    ('Viralidad',        'Revisando tendencias',           424, 104, 592),
]
WAIT = ('Jefe de Calidad', 'Te toca aprobar 3 videos')
FLOOR_LABELS = [  # (texto, x, y en px de pantalla, color)
    ('Dirección', 428, 262, '#E8792F'),     # sobre la etiqueta del Director
    ('Distribución', 688, 520, '#D9647F'),  # fuera del borde, frente a su zona
    ('Análisis', 150, 508, '#7F86C9'),
]
TIP_LEFT = {'Gerente de redes', 'Community manager', 'Actualizaciones', 'Estratega digital', 'Jefe de Calidad', 'Project manager'}

def write(imgs, heads, meta):
    team = {t['name']: t for t in meta['team']}
    ppl = {p[0]: p[1:] for p in meta['people']}
    o = []
    # imágenes de la sala
    for k, alt in (('m', 'mañana'), ('t', 'tarde'), ('n', 'noche')):
        o.append(f'<img class="room {k}" src="{imgs[k]}" width="856" height="712" alt="">')
    o.append('<p class="sr">Tu oficina vista desde arriba: el Director en la mesa del centro y 17 personas en sus zonas.</p>')
    # letreros de pared
    for (text, side, a0, a1, z0, z1, col) in meta['signs']:
        if side == 'L':
            x, y = P(0, a1, z1)
        else:
            x, y = P(a0, 0, z1)
        w = (a1 - a0) * 16 * S; h = (z1 - z0) * S
        o.append(f'<div class="wsign {side}" style="left:{x*S}px;top:{y*S}px;width:{w:.0f}px;height:{h}px" aria-hidden="true">{escape(text)}</div>')
    # letreros en el suelo
    for text, x, y, col in FLOOR_LABELS:
        o.append(f'<div class="flabel" style="left:{x}px;top:{y - 12}px" aria-hidden="true"><i style="background:{col}"></i>{escape(text)}</div>')
    # parpadeo de pantallas encendidas
    for poly, lit in meta['screens']:
        if not lit:
            continue
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        x0, y0 = min(xs), min(ys)
        w, h = (max(xs) - x0) * S, (max(ys) - y0) * S
        pts = ','.join(f'{(px - x0) * S}px {(py - y0) * S}px' for px, py in poly)
        o.append(f'<i class="scr" style="left:{x0*S}px;top:{y0*S}px;width:{w}px;height:{h}px;clip-path:polygon({pts})"></i>')
    # personas
    for name, (sx, sy, w, h) in ppl.items():
        t = team[name]
        L, T, Wd, Ht = sx * S, sy * S, w * S, h * S
        if t['state'] == 'boss':
            o.append(f'<button class="boss" type="button" aria-label="Hablar con el Director" style="left:{L}px;top:{T}px;width:{Wd}px;height:{Ht}px">'
                     f'<span class="boss-tag"><svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>Hablar con el Director</span></button>')
            continue
        st = {'work': ('st-work', 'Trabajando'), 'wait': ('st-wait', 'Te espera'), 'free': ('st-free', 'Libre')}[t['state']]
        side = ' tip-l' if name in TIP_LEFT else ''
        o.append(f'<div class="agent" style="left:{L}px;top:{T}px;width:{Wd}px;height:{Ht}px">'
                 f'<button class="hit" type="button" aria-label="{escape(name)}: {escape(t["task"])}"></button>'
                 f'<div class="tip{side}" role="tooltip"><b>{escape(name)}</b><span class="st {st[0]}">{st[1]} · {escape(t["zone"])}</span>'
                 f'<p>{escape(t["what"])}</p><p class="task">{escape(t["task"])}</p></div></div>')
    # globos y sus líneas
    lines = []
    for name, text, left, top, ax in BUBBLES:
        sx, sy, w, h = ppl[name]
        cx = (sx + w / 2) * S; hy = sy * S + 4
        lines.append((ax, top + 30, cx, hy))
        o.append(f'<div class="hb" style="left:{left}px;top:{top}px;--tx:{ax - left}px">'
                 f'<img src="{heads[name]}" alt=""><span><b>{escape(name)}:</b> {escape(text)}</span></div>')
    svg = ''.join(f'<line x1="{x1}" y1="{y1+6}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#1A1A1A" stroke-width="4" stroke-linecap="round" opacity=".55"/>'
                  f'<line x1="{x1}" y1="{y1+6}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-dasharray="4 4"/>'
                  for x1, y1, x2, y2 in lines)
    o.append(f'<svg class="lead" viewBox="0 0 856 712" aria-hidden="true">{svg}</svg>')
    # el que te espera: «!» sobre la cabeza y globo amarillo justo debajo
    name, text = WAIT
    sx, sy, w, h = ppl[name]
    cx = (sx + w / 2) * S
    o.append(f'<span class="excl" style="left:{cx:.0f}px;top:{sy*S - 30}px" aria-hidden="true"><i></i><b></b></span>')
    o.append(f'<div class="hb wait up" style="left:{cx - 150:.0f}px;top:{(sy + h) * S + 8}px;--tx:150px">'
             f'<img src="{heads[name]}" alt=""><span><b>{escape(name)}:</b> {escape(text)}</span></div>')

    tpl = (AQUI / 'f-template.html').read_text()
    html = tpl.replace('<!--SCENE-->', '\n'.join(o)).replace('<!--OVER-->', '')
    (AQUI.parent / 'f-oficina.html').write_text(html)
