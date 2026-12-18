"""Arma g-oficina.html: la escena (día y noche) y, encima, en HTML, letreros,
3 globos, el «!», zonas de toque con tarjeta y el botón del Director."""
from pathlib import Path
from html import escape

AQUI = Path(__file__).resolve().parent
CX, CY, TW, TH = 428, 150, 32, 16   # igual que gen_g.py

def P(i, j, z=0):
    return CX + (i - j) * TW, CY + (i + j) * TH - z

SIGN_TEXT = ['Guion', 'Edición', 'Inteligencia']
FLOOR_LABELS = [  # (texto, i, j, color)
    ('Dirección', 11.85, 9.3, '#F07A2A'),
    ('Distribución', 17.3, 6.9, '#E0607E'),
    ('Análisis', 6.9, 17.3, '#6F78D6'),
    ('Café y descanso', 16.7, 16.7, '#5BAA6A'),
]
# Solo 3 globos: dos que trabajan y el que te espera. (persona, texto, dónde)
BUBBLES = [
    ('Guionista', '2 guiones para el lunes', 'up', 88),
    ('Gerente de redes', '3 publicaciones para hoy', 'up', -40),
]
WAIT = ('Jefe de Calidad', 'Te toca aprobar 3 videos')
TIP_LEFT = {'Gerente de redes', 'Community manager', 'Actualizaciones', 'Estratega digital', 'Project manager', 'Viralidad', 'Referenciador'}

def text_w(name, text):
    return max(len(name) * 7.0, len(text) * 6.6) + 30 + 8 + 16

def write(imgs, heads, meta):
    team = {t['name']: t for t in meta['team']}
    ppl = {p[0]: p[1:] for p in meta['people']}
    o = []
    o.append(f'<img class="room d" src="{imgs["d"]}" width="856" height="720" alt="">')
    o.append(f'<img class="room n" src="{imgs["n"]}" width="856" height="720" alt="">')
    o.append('<p class="sr">Tu oficina vista desde arriba: el Director en la isla del centro y cada área en su espacio alrededor.</p>')
    for text, (side, a0, a1, z0, z1) in zip(SIGN_TEXT, meta['signs']):
        x, y = P(0, a1, z1) if side == 'L' else P(a0, 0, z1)
        w = (a1 - a0) * TW; h = z1 - z0
        o.append(f'<div class="wsign {side}" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.0f}px;height:{h:.0f}px" aria-hidden="true">{escape(text)}</div>')
    for text, i, j, col in FLOOR_LABELS:
        x, y = P(i, j)
        o.append(f'<div class="flabel" style="left:{x:.0f}px;top:{y:.0f}px" aria-hidden="true"><i style="background:{col}"></i>{escape(text)}</div>')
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
    # globos pegados a la cabeza
    for name, text, where, dx in BUBBLES:
        bx, by, bw, bh, ax, ay = ppl[name]
        w = text_w(name, text)
        left = ax - w / 2 + dx
        top = by - 8 - 42
        o.append(f'<div class="hb" style="left:{left:.0f}px;top:{top:.0f}px;--tx:{ax - left:.0f}px">'
                 f'<img src="{heads[name]}" alt=""><span><b>{escape(name)}</b>{escape(text)}</span></div>')
    name, text = WAIT
    bx, by, bw, bh, ax, ay = ppl[name]
    o.append(f'<span class="excl" style="left:{ax:.0f}px;top:{by - 34:.0f}px" aria-hidden="true">!</span>')
    w = text_w(name, text)
    o.append(f'<div class="hb wait to-r" style="left:{bx - w - 10:.0f}px;top:{by + 36:.0f}px">'
             f'<img src="{heads[name]}" alt=""><span><b>{escape(name)}</b>{escape(text)}</span></div>')

    tpl = (AQUI / 'g-template.html').read_text()
    html = tpl.replace('<!--SCENE-->', '\n'.join(o)).replace('<!--OVER-->', '')
    (AQUI.parent / 'g-oficina.html').write_text(html)
