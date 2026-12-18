# Rediseño v4 · 3 direcciones para el Inicio

> 18-12-2026 · Solo propuestas: no se tocó `plataforma/v2/`. El dueño todavía no dio una referencia, así que las 3 se separan a propósito por estos ejes: claro u oscuro, sobrio o colorido, tipografía editorial o geométrica, y densidad.
> Cada maqueta es un solo HTML de 1440×900 con sus tokens en `:root` (color, tipografía, radios, sombras y espaciado), listos para pasar a la app. Las capturas están a 1440×900 con deviceScaleFactor 2.

| | A · Papel | B · Kiosco | C · Sobremesa |
|---|---|---|---|
| Archivo | `a-papel.html` / `.png` | `b-kiosco.html` / `.png` | `c-sobremesa.html` / `.png` |
| Claro u oscuro | Claro | Claro | Oscuro cálido |
| Color | Sobrio | Muy colorido | Medio |
| Letra | Editorial (serif + sans) | Geométrica, gruesa | Geométrica redonda |
| Densidad | Media (con columna «Lo último») | Alta (dos tarjetas más) | Baja |

Las 3 muestran lo mismo: un menú con Edificio, Bandeja (6), Por hacer, Calendario, Métricas y Más; los contadores 3 por aprobar, 3 por grabar, 2 en proceso y 9 esta semana; la campana con 2 avisos; Mi edificio como ilustración plana con el selector Mañana · Tarde · Noche (abre en Mañana); los 3 accesos rápidos y la barra del Director con micrófono y Enviar. En las 3, la barra del chat sale con el foco puesto para que se vea el anillo.

---

## A · Papel

**Idea.** Una revista de salud bien hecha: papel claro, títulos en serif y un solo color de acento, verde pino. Transmite el mismo cuidado que un consultorio ordenado, sin parecer un programa de oficina.

**Paleta**

| Rol | Hex |
|---|---|
| Fondo (papel) | `#F7F4EE` |
| Superficie (hoja) | `#FFFFFF` |
| Superficie hundida | `#EFEAE1` |
| Filete | `#E2DACD` |
| Texto | `#1E1C19` |
| Texto de apoyo | `#5C564D` |
| Texto pequeño | `#6E675D` |
| Acento: botón y foco (pino) | `#0F5C55` |
| Acento suave | `#DCEBE6` |
| Solo ilustración | `#EBC3B4` (rubor), `#F3E2C7` (arena) |
| Estados | ok `#2F7A4B` · espera `#8A5A00` · alerta `#B3261E` |

**Tipografías.** Fraunces (títulos, cifras y saludo) e Instrument Sans (todo lo demás).

**Por qué sirve.** Es la más tranquila y la que más «profesional de la salud» se ve: a una odontóloga no le da vergüenza mostrarla. Hay un solo color que significa «tócame». La columna «Lo último» cuenta en palabras qué hizo el equipo.

**Riesgos.** Crema y serif es una estética muy usada hoy y puede sentirse «de marca de café» o parecida a otras herramientas de IA. Además, se ve menos «viral» y algo menos divertida. Hay que vigilar que el verde pino no choque con el color de marca de cada cliente.

**Contraste (AA).** Texto sobre papel 15,5:1 · apoyo 6,6:1 · texto pequeño 5,1:1 · blanco sobre pino 7,8:1 · pino sobre papel 7,1:1. Foco: anillo de 3 px en pino con separación de 3 px.

---

## B · Kiosco

**Idea.** Bloques de color plano, borde de tinta y sombra dura, como una tienda de barrio pintada a mano. Cada cosa tiene su color y cada número se ve desde lejos: alegre, directo y nada corporativo.

**Paleta**

| Rol | Hex |
|---|---|
| Fondo (mantequilla) | `#FFF3D9` |
| Superficie | `#FFFFFF` |
| Tinta: texto, bordes y botón principal | `#17181C` |
| Texto de apoyo | `#4A4B52` |
| Sol (por aprobar y elemento activo) | `#FFC83D` |
| Chicle (por grabar) | `#FFA3C8` |
| Cielo (en proceso y fondo del edificio) | `#8CC4FF` |
| Menta (esta semana y acciones «Ver») | `#6FD6A8` |
| Cereza (avisos) | `#F04A60` |
| Foco (azul eléctrico) | `#2B59FF` |

**Tipografías.** Bricolage Grotesque en 800 (títulos y cifras) y DM Sans (texto).

**Por qué sirve.** Es la que más «redes sociales» y energía tiene; los contadores por color se aprenden enseguida (amarillo es «te toca aprobar»). Es la más densa: suma «Te toca a ti», «Tu semana» y los seguidores de Instagram sin salir del Inicio.

**Riesgos.** Es la más arriesgada. Con mucho contenido se puede volver ruidosa, y con tantos colores la marca del cliente compite. Además, a una profesional de la salud le puede parecer poco seria. Los emojis dependen del sistema y se ven distinto en Windows. Los colores nunca llevan texto blanco: siempre tinta.

**Contraste (AA).** Tinta sobre mantequilla 16,1:1 · apoyo sobre blanco 8,7:1 · tinta sobre sol 11,5:1, sobre chicle 9,6:1, sobre cielo 9,7:1, sobre menta 10,0:1 y sobre cereza 4,9:1 (la cereza se aclaró de `#E8384F`, que daba 4,3:1) · crema sobre tinta 16,1:1. Foco: anillo azul de 3 px (4,8:1 sobre el fondo), distinto de la tinta de los bordes para que no se confunda.

---

## C · Sobremesa

**Idea.** Oscura pero cálida: verde bosque profundo, crema y ámbar, con formas muy redondas y mucho aire. Mi edificio es una ventana luminosa al amanecer dentro de una sala en penumbra, como la hora tranquila después de comer.

**Paleta**

| Rol | Hex |
|---|---|
| Fondo (bosque) | `#10201A` |
| Panel | `#172B23` |
| Panel elevado | `#1F3A2F` |
| Filete | `#2C4A3D` |
| Texto (crema) | `#F5EDE0` |
| Texto de apoyo | `#BAC7BD` |
| Texto pequeño | `#93A598` |
| Acento: botón y foco (ámbar) | `#F4B54E` |
| Texto sobre ámbar | `#2A1A00` |
| Salvia (en proceso) | `#9FD3B2` |
| Rosa (por grabar) | `#F2A7A0` |
| Aviso | `#FF8A7A` |
| Cielo de la ilustración | `#BFE1D2` → `#F6DDB8` → `#F4C08E` |

**Tipografías.** Outfit (títulos y cifras) y Figtree (texto).

**Por qué sirve.** Es la transición más suave desde el negro actual: sigue siendo oscura, pero el verde y el ámbar la hacen acogedora en vez de cinematográfica. Es la menos densa: un solo mensaje claro («Tienes 3 videos para aprobar» con el botón Revisar) y accesos rápidos con una línea que explica cada uno.

**Riesgos.** Con poca luz, las capturas y miniaturas de los videos pueden verse apagadas. El ámbar está cerca del naranja: hay que usarlo solo en el botón principal y el foco, nunca en etiquetas (la ronda 6 lo prohíbe en etiquetas). Por último, el verde oscuro puede leerse como «finanzas» si la ilustración pierde calidez.

**Contraste (AA).** Crema sobre bosque 14,5:1 · apoyo 9,6:1 · texto pequeño sobre panel 5,7:1 · tinta sobre ámbar 9,3:1 · ámbar sobre bosque 9,3:1 · título oscuro sobre el cielo 10,6:1. Foco: anillo ámbar de 3 px con separación de 4 px.

---

## Notas para pasar a la app
- Los tokens están en `:root` de cada archivo, con nombres iguales en las 3 (`--color-*`, `--font-*`, `--text-*`, `--radius-*`, `--shadow-*`, `--space-*`), para que cambiar de dirección sea cambiar valores.
- La prop `accent` de la marca del cliente entraría en el letrero del edificio (el «Laura» de las 3), no en los botones.
- La ilustración de Mi edificio es SVG plano. Si se elige una dirección, la escena 3D actual se puede reiluminar con esa paleta o reemplazar por esta ilustración.
- Faltan por diseñar: el estado de foco con teclado en el menú, Tarde y Noche, y la versión móvil.
