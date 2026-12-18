#!/usr/bin/env python3
"""Genera design/rediseno-v4/e-oficina.html (maqueta estática con escena pixel art en SVG)."""
import html
from pathlib import Path
AQUI = Path(__file__).resolve().parent

S = 4            # 1 unidad de pixel art = 4 px CSS
W, H = 208, 156  # tamaño de la escena en unidades

rects = []        # piezas estáticas
def r(x, y, w, h, fill, cls=None, op=None):
    a = f' class="{cls}"' if cls else ''
    o = f' opacity="{op}"' if op is not None else ''
    rects.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{a}{o}/>')

SKIN = ['#F1C7A5', '#D9A07F', '#A76C4C', '#6B3F2A']
HAIR = ['#2B1B14', '#5A3A22', '#C9A05A', '#1A1A1A', '#8A3B1E']
DESK, DESK_E = '#9A6B47', '#6E4A31'
CHAIR = '#3A3D45'
OUT = '#141414'

# ---------- suelo ----------
for ty in range(0, H, 8):
    for tx in range(0, W, 8):
        r(tx, ty, 8, 8, '#3A332D' if (tx // 8 + ty // 8) % 2 else '#433B34', op=.55)
# pared con ventanas (la luz cambia con Mañana / Tarde / Noche)
r(0, 0, W, 4, '#1B1B1B')
for wx in range(10, W, 34):
    r(wx, 1, 16, 2, '#9FD8FF', cls='win')
    r(wx + 7, 1, 1, 2, '#1B1B1B')

ZONES = {
    # nombre: (x, y, w, h, color)
    'Inteligencia': (4, 7, 106, 33, '#27464B'),
    'Guion':        (118, 7, 86, 33, '#BF834D'),
    'Análisis':     (4, 52, 42, 40, '#8F98D6'),
    'Dirección':    (52, 48, 104, 50, '#4560EF'),
    'Distribución': (160, 52, 44, 40, '#FE7295'),
    'Edición':      (4, 104, 104, 42, '#EF4512'),
}
for name, (x, y, w, h, c) in ZONES.items():
    r(x, y, w, h, c, op=.22)
    r(x, y, w, 1, c, op=.8); r(x, y + h - 1, w, 1, c, op=.8)
    r(x, y, 1, h, c, op=.8); r(x + w - 1, y, 1, h, c, op=.8)

def plant(x, y):
    r(x + 1, y + 5, 4, 3, '#8A5A3C'); r(x + 1, y + 5, 4, 1, '#6E4A31')
    r(x + 1, y, 4, 5, '#3E8E5A'); r(x, y + 1, 6, 3, '#3E8E5A')
    r(x + 2, y + 1, 1, 1, '#5FD39A'); r(x + 4, y + 2, 1, 1, '#5FD39A'); r(x + 1, y + 3, 1, 1, '#5FD39A')

def person(cx, oy, skin, hair, shirt, director=False):
    """Personaje 8 de ancho, mirando al frente, sentado detrás de la mesa."""
    r(cx + 1, oy + 1, 6, 1, hair); r(cx, oy + 2, 8, 1, hair)
    r(cx + 1, oy + 3, 6, 4, skin)
    r(cx, oy + 3, 1, 2, hair); r(cx + 7, oy + 3, 1, 2, hair)
    r(cx + 2, oy + 5, 1, 1, OUT); r(cx + 5, oy + 5, 1, 1, OUT)
    r(cx, oy + 7, 8, 5, shirt)
    r(cx + 3, oy + 7, 2, 1, skin)  # cuello
    if director:
        r(cx + 3, oy + 8, 2, 3, '#EF4512')  # corbata
        r(cx + 1, oy + 7, 1, 4, '#E9E1D3'); r(cx + 6, oy + 7, 1, 4, '#E9E1D3')

def station(ox, oy, skin, hair, shirt, state, desk=True, director=False, uid=''):
    # silla
    r(ox + 6, oy + 1, 10, 10, '#6E2A1A' if director else CHAIR)
    r(ox + 6, oy + 1, 10, 1, '#8A3B26' if director else '#4A4E58')
    person(ox + 7, oy, skin, hair, shirt, director)
    if desk:
        r(ox, oy + 11, 18, 4, DESK); r(ox, oy + 15, 18, 2, DESK_E)
        r(ox, oy + 11, 18, 1, '#B07E57')
    # monitor
    r(ox + 1, oy + 6, 6, 6, '#1C1D22')
    r(ox + 3, oy + 12, 2, 1, '#1C1D22')
    if state in ('work', 'wait'):
        r(ox + 2, oy + 7, 4, 4, '#8FE3FF')
        rects.append(f'<g class="blink"><rect x="{ox+2}" y="{oy+7}" width="4" height="4" fill="#C8F3FF"/></g>')
        r(ox + 2, oy + 8, 3, 1, '#2E6E8A'); r(ox + 2, oy + 10, 2, 1, '#2E6E8A')
    else:
        r(ox + 2, oy + 7, 4, 4, '#30343C')
    # teclado
    r(ox + 8, oy + 12, 7, 2, '#D8D8D8'); r(ox + 9, oy + 13, 1, 1, '#A8A8A8'); r(ox + 12, oy + 13, 1, 1, '#A8A8A8')
    # manos: 2 cuadros
    if state == 'work':
        rects.append(f'<g class="handA"><rect x="{ox+8}" y="{oy+12}" width="1" height="1" fill="{skin}"/><rect x="{ox+13}" y="{oy+13}" width="1" height="1" fill="{skin}"/></g>')
        rects.append(f'<g class="handB"><rect x="{ox+9}" y="{oy+13}" width="1" height="1" fill="{skin}"/><rect x="{ox+14}" y="{oy+12}" width="1" height="1" fill="{skin}"/></g>')
    else:
        r(ox + 8, oy + 12, 1, 1, skin); r(ox + 14, oy + 12, 1, 1, skin)
    # taza
    r(ox + 16, oy + 12, 1, 2, '#E9E1D3')
    if state == 'wait':  # "!" amarillo sobre la cabeza
        g = f'<g class="bob"><rect x="{ox+9}" y="{oy-8}" width="4" height="7" fill="{OUT}"/>' \
            f'<rect x="{ox+10}" y="{oy-7}" width="2" height="3" fill="#FFD23F"/>' \
            f'<rect x="{ox+10}" y="{oy-3}" width="2" height="1" fill="#FFD23F"/></g>'
        rects.append(g)

# ---------- equipo ----------
# (nombre, zona, ox, oy, piel, pelo, ropa, estado, qué hace, tarea)
TEAM = [
    ('Banco de ideas', 'Inteligencia', 8, 16, 0, 2, '#4560EF', 'free', 'Guarda tus ideas para que no se pierdan.', '24 ideas guardadas'),
    ('Referenciador', 'Inteligencia', 28, 16, 2, 0, '#BF834D', 'free', 'Busca videos de otros que te sirvan de ejemplo.', 'Sin tareas ahora'),
    ('Viralidad', 'Inteligencia', 48, 16, 1, 4, '#FE7295', 'work', 'Mira qué temas están creciendo hoy.', 'Revisando tendencias de salud dental'),
    ('Estratega digital', 'Inteligencia', 68, 16, 3, 3, '#5FD39A', 'free', 'Arma el plan de cada mes.', 'El plan de enero ya está listo'),
    ('Actualizaciones', 'Inteligencia', 88, 16, 0, 1, '#8F98D6', 'free', 'Te avisa de cambios en las redes.', 'Sin tareas ahora'),
    ('Guionista', 'Guion', 128, 16, 1, 0, '#EF4512', 'work', 'Escribe lo que vas a decir en cada video.', '2 guiones para el lunes'),
    ('Experto en historias', 'Guion', 152, 16, 2, 2, '#27464B', 'free', 'Hace que tus videos enganchen desde el inicio.', 'Sin tareas ahora'),
    ('Analizador', 'Análisis', 16, 62, 3, 1, '#F07A2A', 'free', 'Lee tus números y te dice qué funcionó.', 'El informe del lunes ya está listo'),
    ('Director creativo', 'Dirección', 60, 56, 0, 4, '#FE7295', 'work', 'Cuida que todo se vea como tu marca.', 'Revisando portadas de la semana'),
    ('Project manager', 'Dirección', 78, 56, 2, 3, '#BF834D', 'free', 'Ordena las tareas y las fechas.', 'Todo va a tiempo'),
    ('Director', 'Dirección', 96, 56, 1, 0, '#1F2430', 'director', 'Coordina al equipo y habla contigo.', 'Toca para hablar con él'),
    ('Jefe de Calidad', 'Dirección', 114, 56, 3, 2, '#5FD39A', 'wait', 'Revisa cada pieza antes de que salga.', 'Te toca aprobar 3 videos'),
    ('Gerente de redes', 'Distribución', 162, 62, 0, 0, '#4560EF', 'work', 'Publica en tus redes a la mejor hora.', 'Programando 3 publicaciones'),
    ('Community manager', 'Distribución', 182, 62, 1, 2, '#EF4512', 'free', 'Responde comentarios y mensajes.', 'No hay mensajes pendientes'),
    ('Editor de video', 'Edición', 10, 114, 2, 1, '#27464B', 'work', 'Corta y arma tus videos.', 'Cortando «Brackets: 5 dudas»'),
    ('Director de edición', 'Edición', 32, 114, 0, 3, '#F07A2A', 'free', 'Revisa el ritmo y el estilo de cada edición.', 'Sin tareas ahora'),
    ('Diseño de carruseles', 'Edición', 54, 114, 1, 4, '#8F98D6', 'free', 'Arma tus carruseles de Instagram.', 'Sin tareas ahora'),
    ('Diseñador', 'Edición', 76, 114, 3, 2, '#FE7295', 'free', 'Hace portadas y piezas gráficas.', 'Listo para tu próxima portada'),
]

# mesa grande de Dirección
r(56, 67, 96, 4, DESK); r(56, 71, 96, 2, DESK_E); r(56, 67, 96, 1, '#B07E57')
for p in TEAM:
    name, zone, ox, oy, sk, hr, shirt, st, *_ = p
    state = 'work' if st == 'director' else st
    station(ox, oy, SKIN[sk], HAIR[hr], shirt, state, desk=(zone != 'Dirección'), director=(st == 'director'))
# placa del Director sobre la mesa
r(101, 68, 8, 2, '#FFD23F'); r(102, 68, 6, 1, '#FFE680')

# decoración
for px, py in [(106, 30), (198, 30), (40, 82), (146, 52), (196, 82), (100, 136)]:
    plant(px, py)
# sala de descanso (abajo a la derecha)
r(124, 110, 76, 32, '#27464B', op=.22)
r(130, 114, 30, 8, '#27464B'); r(130, 114, 30, 2, '#3E6E72'); r(130, 122, 3, 2, '#1E3639'); r(157, 122, 3, 2, '#1E3639')  # sofá
r(138, 126, 14, 6, DESK); r(138, 131, 14, 1, DESK_E); r(141, 127, 2, 2, '#E9E1D3'); r(146, 128, 3, 2, '#EF4512')     # mesa de café
r(172, 112, 6, 12, '#D8E8F0'); r(172, 112, 6, 4, '#8FD0F0'); r(173, 124, 4, 2, '#8A8A8A')                       # dispensador de agua
r(184, 112, 14, 26, '#6E4A31'); [r(185, 114 + i * 6, 12, 4, c) for i, c in enumerate(['#EF4512', '#4560EF', '#5FD39A', '#BF834D'])]  # estante

SVG = (f'<svg class="px" viewBox="0 0 {W} {H}" width="{W*S}" height="{H*S}" shape-rendering="crispEdges" '
       f'aria-hidden="true">' + ''.join(rects) + '<rect class="sky" width="208" height="156" fill="transparent"/></svg>')

# ---------- capas HTML sobre la escena ----------
over = []
for name, (x, y, w, h, c) in ZONES.items():
    over.append(f'<span class="zone" style="left:{x*S+8}px;top:{y*S-11}px"><i style="background:{c}"></i>{name}</span>')

ROLE_STATE = {'work': 'Trabajando', 'wait': 'Te espera', 'free': 'Libre', 'director': 'Director'}
for i, (name, zone, ox, oy, sk, hr, shirt, st, what, task) in enumerate(TEAM):
    left, top = ox * S, (oy - 1) * S
    if st == 'director':
        continue
    tip_side = 'tip-r' if ox > 150 else ''
    demo = ' demo' if name == 'Diseñador' else ''
    over.append(
        f'<div class="desk{demo}" style="left:{left}px;top:{top}px">'
        f'<button class="hit" aria-describedby="t{i}" aria-label="{html.escape(name)}: {ROLE_STATE[st].lower()}"></button>'
        f'<div class="tip {tip_side}" role="tooltip" id="t{i}"><b>{html.escape(name)}</b>'
        f'<span class="st st-{st}">{ROLE_STATE[st]}</span><p>{html.escape(what)}</p><p class="task">{html.escape(task)}</p></div></div>')

BUBBLES = [  # (texto, x centro en unidades, y en unidades, abajo/arriba, clase)
    ('<b>Guionista</b> · 2 guiones para el lunes', 137, 34, 'down', ''),
    ('<b>Viralidad</b> · mirando tendencias', 57, 34, 'down', ''),
    ('<b>Editor</b> · cortando «Brackets: 5 dudas»', 10, 132, 'down', 'left'),
    ('<b>Gerente de redes</b> · programando 3 posts', 165, 80, 'down', ''),
    ('<b>Te toca aprobar</b>', 119.5, 51.5, 'side', 'wait'),
]
for text, cx, y, d, cls in BUBBLES:
    over.append(f'<span class="bubble {d} {cls}" style="left:{cx*S}px;top:{y*S}px">{text}</span>')

over.append(
    '<button class="boss" style="left:376px;top:220px" aria-label="Director: abrir el chat con el Director">'
    '<span class="boss-tag"><svg class="ico" viewBox="0 0 24 24"><path d="M4 5h16v11H9l-5 4z"/></svg>Director</span></button>')
OVER = '\n'.join(over)

TEMPLATE = open(AQUI / 'e-template.html', encoding='utf-8').read()
out = TEMPLATE.replace('<!--SCENE-->', SVG).replace('<!--OVER-->', OVER)
open(AQUI.parent / 'e-oficina.html', 'w', encoding='utf-8').write(out)
print('ok', len(rects), 'rects')
