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

---

## D · Estudio (B + referencia Glorify)

> 18-12-2026 · Encargo nuevo: el dueño eligió B, pero con el estilo de una referencia que mandó (capturas del editor de anuncios Glorify). Archivos: `d-estudio.html` / `d-estudio.png`.

**Idea.** Toma la estructura y la energía de Kiosco, pero el marco es oscuro y neutro, como un editor profesional. El color vivo pasa al contenido: Mi edificio es un póster con degradado y grano, y cada ficha tiene su propio degradado.

**Qué se tomó de B (Kiosco)**
- La estructura: saludo con nombre, los 4 contadores como fichas de color y Mi edificio grande al centro.
- La columna derecha: «Te toca a ti», «Tu semana» con los días y la tarjeta de Instagram (18.420 seguidores, +312 este mes).
- Los 3 accesos rápidos, cada uno con su color, en la misma fila que la barra del Director.
- La energía: cada bloque tiene color y nada se ve gris de oficina.

**Qué se tomó de la referencia (Glorify)**
- **Marco:** fondo `#212121`, paneles `#2A2A2A` a `#323232`, campos `#2D2D2D` y divisores `#454545`. El texto principal es blanco y el secundario gris claro.
- **Azul solo para la acción:**
  - botón principal `#4560EF` («Ver», «Enviar»);
  - subrayado de la pestaña activa `#687FF3` (Mañana · Tarde · Noche, en mayúsculas como EDIT · LAYERS · PAGES);
  - enlaces `#8F98D6`;
  - botón secundario con borde fino y texto azul claro («Nueva idea», como «Invite member»).
- **Formas:** paneles de 12 a 16 px. El riel del menú es una tarjeta flotante con icono y etiqueta debajo. Arriba hay 3 píldoras flotantes separadas (saludo, contadores y acciones), como la barra del editor. En el póster hay una píldora de zoom, como la del lienzo.
- **Contenido con grano:**
  - degradados rojo `#EF4512`, naranja `#F07A2A`, cobre `#BF834D` y verde azulado `#27464B`/`#234449` sobre casi negro `#101112`;
  - ruido `feTurbulence` dentro del archivo, como imagen SVG en CSS para las tarjetas y como filtro SVG en el póster;
  - un sello circular con doble anillo blanco y letra condensada en negrita («5 EN MARCHA», en Oswald), como el «50% OFF»;
  - una leyenda en letra monoespaciada («estudio laura DR.18420.»), como «new collection SS76.».
- **Avatar** rosa `#FE7295` con la inicial en oscuro.
- **Se quitó de B:** el borde negro grueso, la sombra dura y los emojis. Todos los íconos son de línea, en SVG.

**Tokens** (en `:root` de `d-estudio.html`)

| Grupo | Valores |
|---|---|
| Marco | bg `#212121` · panel `#2A2A2A` · panel-2 `#323232` · campo `#2D2D2D` · línea `#454545` |
| Texto | `#FFFFFF` · apoyo `#B5B5B5` · pequeño `#A8A8A8` |
| Acción | `#4560EF` (texto blanco) · pestaña `#687FF3` · enlace `#8F98D6` · secundario `#A9B6FF` · foco `#8EA0FF` |
| Contenido | brasa `#EF4512` · naranja `#F07A2A` · cobre `#BF834D` · verde azulado `#27464B` / `#234449` · noche `#101112` · rosa `#FE7295` |
| Estados | ok `#5FD39A` · aviso `#FF5A4E` |
| Degradados | `--grad-ember`, `--grad-copper`, `--grad-teal` y `--grad-rose` (radiales) + `--grain` (feTurbulence, opacidad .75, `mix-blend-mode: overlay`) |
| Capa bajo el texto | `--scrim: rgba(10,10,10,.45)` en tarjetas y accesos. En las fichas de contadores es un degradado horizontal de .62 a .1, porque el texto queda a la izquierda |
| Tipografía | Manrope (interfaz) · Oswald 600/700 (cifras y sello) · Space Mono (texto pequeño de póster y fecha) |
| Radios | 8 · 12 · 16 · píldora |
| Sombras | flotante `0 8px 24px rgba(0,0,0,.35)` · tarjeta con brillo interior de 1 px. Sin sombra dura |
| Espaciado | base 4 (4 · 8 · 12 · 16 · 20 · 24) |

**Contraste (AA).**
- Valores teóricos:
  - blanco sobre panel 14,4:1;
  - apoyo sobre panel 7,0:1;
  - blanco sobre el azul de acción 5,0:1;
  - enlace sobre el fondo 5,9:1. El `#7B85C0` medido en la referencia da 4,6:1, así que se aclaró un poco;
  - texto oscuro sobre el rosa 6,7:1.
- Sobre los degradados con grano, medido en la captura con el fondo detrás del texto (percentil 75, el pixel más claro probable):
  - «Tu semana» 5,3:1;
  - accesos rápidos de 6,1:1 a 11,8:1;
  - contadores de 7,9:1 a 9,9:1;
  - leyenda mono 13,9:1;
  - Instagram 16,1:1.
- Sin la capa oscura, el blanco sobre `#EF4512` da 3,8:1 y sobre `#BF834D` 3,2:1. Por eso la capa no es opcional.
- Foco: anillo de 2 px en `#8EA0FF` con separación de 3 px. En la maqueta está puesto en el campo del Director.

**Riesgos.**
- Al cambiar los bloques planos por degradados oscuros, se pierde parte de la alegría de B; se ve más «estudio creativo» que «tienda de barrio».
- El grano y los degradados pesan más al dibujarse. En la app conviene usar una textura de ruido pregenerada (PNG pequeño) en vez de `feTurbulence` en cada tarjeta.
- El rojo y el naranja del contenido quedan cerca de los avisos. Por eso el aviso usa `#FF5A4E` solo en el punto de la campana y nunca como fondo de tarjeta.
- La regla de la ronda 6 de no usar naranja en etiquetas se cumple: el naranja solo está en los degradados del contenido y en el letrero del póster, nunca en una etiqueta de estado.

---

## E · Oficina (D en modo «Operar»)

> 18-12-2026 · El dueño sigue con D, con 3 cambios: que sea fácil de usar, que el menú esté completo y que el edificio pase a ser una oficina en pixel art, con el Director en el centro. Archivos: `e-oficina.html`, `e-oficina.png` (1440×900 a 2x) y `e-oficina-zoom.png` (solo la oficina, a 2x).

**Idea.** Es una app que se abre con prisa entre pacientes: lo primero que se ve es qué te toca a ti y dónde hablarle al Director. La oficina muestra de un vistazo quién trabaja, quién te espera y quién está libre.

### Qué cambió respecto a D
- **Se quitó:**
  - el sello «5 EN MARCHA»;
  - la leyenda monoespaciada y la letra monoespaciada en general;
  - el control de zoom;
  - el botón «Nueva idea», que repetía «Quiero ideas»;
  - los títulos en mayúsculas con letra espaciada, que ahora van como oraciones («Te toca a ti», «Tu semana»).
- **Menú completo, todo a la vista, sin «Más»:** barra de 220 px con ícono de línea y texto en cada entrada, en grupos con título corto en minúscula y gris:
  - hoy: Oficina (activa, fondo azul y barrita `#687FF3`), Bandeja (6) y Por hacer;
  - contenido: Calendario, Estudio de video y Ganadores;
  - resultados: Métricas;
  - tu marca: Mi cerebro y Mis redes;
  - abajo: Ayuda y la ficha de la cuenta (Dra. Laura, 18.420 seguidores).

  Las filas miden 44 px y todo cabe en 900 px sin desplazar. Los avisos siguen en la campana.
- **Mi edificio → Tu oficina:**
  - vista desde arriba en pixel art, con el título «Tu oficina · 5 personas trabajando» y el selector Mañana · Tarde · Noche, que cambia la luz de las ventanas y de la sala;
  - 1 pixel de la escena son 4 px de pantalla, con SVG en `shape-rendering="crispEdges"` y escala entera, así que los sprites se ven nítidos;
  - el fondo es el degradado con grano de D, con una capa oscura (`--scrim-scene`) para que todo se lea.
- **Más fácil:**
  - «Te toca a ti» tiene botones con verbo y objeto: «Ver video», «Aprobar video» y «Ver guion»;
  - la barra del Director dice «Enviar mensaje» y el micrófono se llama «Dictar mensaje»;
  - todo lo que se toca mide al menos 44 px: entradas del menú, botones, campana, Mañana/Tarde/Noche y cada mesa;
  - el foco es un anillo `#8EA0FF` de 2 px; en la maqueta está puesto en el campo del Director.
- **Se mantiene de D:** los tokens del marco y de acción, los degradados con grano solo en el contenido, los 4 contadores, «Te toca a ti», «Tu semana», Instagram, los 3 accesos rápidos y la barra del Director.
- **Letras:** Manrope en la interfaz y Oswald solo en las cifras grandes. Dentro de la escena se usa VT323, una fuente pixel de Google Fonts. Primero se probó Pixelify Sans, pero su «G», su «c» y su «B» se confundían («Quionista», «Direooión») a tamaño de etiqueta, y VT323 se lee bien a 18–20 px.

### Interacción (anotada en el HTML)
- Las pantallas encendidas parpadean y las manos teclean en 2 cuadros (`steps(1)`). El «!» sube y baja 1 pixel.
- Con `prefers-reduced-motion` todo queda quieto.
- Cada mesa es un `<button>` de 72×72 px. Al pasar el mouse o con el teclado muestra su tarjeta: nombre, estado, qué hace y su tarea. En la captura se ve la de Diseñador como ejemplo.
- El Director es un `<button aria-label="Director: abrir el chat con el Director">` con su placa azul «Director».
- El selector de luz son radios de verdad (`fieldset` + `legend`) y cambia la escena solo con CSS (`:has()`), sin JS.

### Estados de cada mesa

| Zona | Puesto | Estado | Qué se ve |
|---|---|---|---|
| Dirección (centro) | Director | Te escucha | Pantalla encendida, corbata y placa dorada. Botón «Director» para abrir el chat |
| Dirección | Director creativo | Trabajando | Pantalla encendida, sin globo. Tarea: revisando portadas de la semana |
| Dirección | Project manager | Libre | Pantalla apagada |
| Dirección | Jefe de Calidad | **Te espera** | «!» amarillo y globo amarillo «Te toca aprobar» (3 videos) |
| Inteligencia | Banco de ideas | Libre | — |
| Inteligencia | Referenciador | Libre | — |
| Inteligencia | Viralidad | Trabajando | Globo «Viralidad · mirando tendencias» |
| Inteligencia | Estratega digital | Libre | — |
| Inteligencia | Actualizaciones | Libre | — |
| Guion | Guionista | Trabajando | Globo «Guionista · 2 guiones para el lunes» |
| Guion | Experto en historias | Libre | — |
| Edición | Editor de video | Trabajando | Globo «Editor · cortando «Brackets: 5 dudas»» |
| Edición | Director de edición | Libre | — |
| Edición | Diseño de carruseles | Libre | — |
| Edición | Diseñador | Libre | Tarjeta de ejemplo abierta |
| Distribución | Gerente de redes | Trabajando | Globo «Gerente de redes · programando 3 posts» |
| Distribución | Community manager | Libre | — |
| Análisis | Analizador | Libre | — |

En total trabajan 5 personas (Director creativo, Viralidad, Guionista, Editor de video y Gerente de redes), 1 te espera, el Director te escucha y 11 están libres. Abajo a la derecha hay una sala de descanso solo de decoración.

### Tokens nuevos (además de los de D)
| Token | Valor | Uso |
|---|---|---|
| `--scrim-scene` | `rgba(12,12,12,.55)` | capa oscura sobre el degradado de la oficina |
| `--scene-bubble` / `--scene-ink` | `#F4EFE4` / `#1A1A1A` | globos de diálogo (15,2:1) |
| `--scene-plaque` | `rgba(20,20,20,.92)` | placas de zona (blanco 17:1) |
| `--color-wait` | `#FFD23F` | «!» y globo «Te toca aprobar» (tinta encima 12,1:1) |
| `--color-action-bg` | `rgba(69,96,239,.22)` | entrada activa del menú (blanco encima más de 10:1) |
| `--color-text-3` | `#A3A3A3` | títulos de grupo del menú (5,7:1 sobre panel) |
| `--px` | `4px` | tamaño de 1 pixel de la escena |
| `--hit` | `44px` | tamaño mínimo de toque |
| `--font-pixel` | VT323 | solo dentro de la escena |

**Contraste (AA).**
- Todo el texto de la escena va sobre placa oscura o globo claro, nunca directo sobre el degradado.
- La placa «Director» es blanco sobre `#4560EF` (5,0:1) a 20 px.
- Las tarjetas de color mantienen la capa de D (de 5,3:1 en adelante).

**Riesgos.**
- 18 puestos son muchos para una pantalla chica. En móvil la oficina tendría que pasar a una lista por zonas.
- El pixel art pide sprites consistentes. Si se aprueba, conviene dibujar una hoja de sprites de verdad (con poses y caras distintas) en vez de generarla con rectángulos.
- La luz de Noche hoy solo oscurece la sala y las ventanas: las pantallas deberían brillar más de noche.

## F · Oficina Habbo (E con la sala isométrica)
Archivos:
- `f-oficina.html`;
- `f-oficina.png` (1440×900, DSF 2);
- `f-oficina-zoom.png` (la oficina a 2x);
- `f-oficina-noche-zoom.png`.

Fuente:
- `fuente/gen_f.py` dibuja la sala con PIL;
- `fuente/f_html.py` arma el HTML sobre `fuente/f-template.html`;
- se corre con `python3 fuente/gen_f.py`.

**Qué cambia respecto de E.** Fuera de la escena todo sigue igual:
- menú, contadores, «Te toca a ti», acciones rápidas, barra del Director y tokens de D;
- las únicas excepciones son las tarjetas de la derecha y la leyenda, que se describen más abajo.

**La escena.**
- Sala isométrica 2:1 (baldosas de 32×16) dibujada a 428×356 y mostrada a 2x exactos con `image-rendering: pixelated`.
- Vista desde la esquina:
  - dos paredes crema con franja naranja y zócalo vino;
  - en las paredes hay ventanas, cuadros, apliques, un reloj y letreros de zona;
  - el suelo es de parqué y cada zona tiene su alfombra; muros bajos separan Distribución y Análisis.
- Muebles con 3 tonos y contorno oscuro de 1 px.
- Personajes de cuerpo entero con cabeza grande, contorno, 2 o 3 tonos por color, peinados y tonos de piel distintos. Ninguno se repite.
- Los que trabajan en escritorio están de espaldas a ti, para que se vea su pantalla.
- Los sprites y el logo de Habbo no se copiaron: todo está dibujado por código.

**Mañana, Tarde y Noche.** Son 3 PNG.
- Mañana: haces de sol.
- Tarde: tono cálido y ventanas naranjas.
- Noche: sala azul oscura con charcos de luz de lámparas, apliques y mesa del Director; las pantallas y las ventanas estrelladas brillan.

**Encima, en HTML** (con la fuente de la interfaz, sin subrayados):
- Letreros de zona:
  - en la pared, inclinados como ella: Guion, Edición e Inteligencia;
  - en el suelo: Dirección, Distribución y Análisis.
- Globos blancos al estilo juego, con la cabecita de la persona a la izquierda:
  - se apilan arriba de la sala;
  - una línea punteada baja hasta la cabeza;
  - así no tapan a nadie.
- Las pantallas encendidas parpadean y el «!» amarillo rebota (2 cuadros con `steps`). Las dos animaciones se apagan con `prefers-reduced-motion`.
- Cada persona es un botón de 52×88 px. Al pasar el mouse o con el foco aparece su tarjeta: nombre, estado y zona, qué hace y su tarea.
- El Director es `<button aria-label="Hablar con el Director">` con la etiqueta azul sobre la cabeza.

| Zona | Persona | Estado | En pantalla |
|---|---|---|---|
| Dirección | Director | Te escucha | Etiqueta «Hablar con el Director» |
| Dirección | Director creativo, Project manager | Libres | — |
| Dirección | Jefe de Calidad | Te espera | «!» y globo amarillo «Te toca aprobar 3 videos» |
| Guion | Guionista | Trabajando | «2 guiones para el lunes» |
| Guion | Experto en historias | Libre | — |
| Edición | Editor de video | Trabajando | «Cortando «Brackets: 5 dudas»» |
| Edición | Director de edición, Diseño de carruseles, Diseñador | Libres | — |
| Inteligencia | Viralidad | Trabajando | «Revisando tendencias» |
| Inteligencia | Banco de ideas, Referenciador, Estratega digital, Actualizaciones | Libres | — |
| Distribución | Gerente de redes | Trabajando | «Programando 3 publicaciones» |
| Distribución | Community manager | Libre | — |
| Análisis | Analizador | Libre | — |

Resumen: 4 trabajan, 1 te espera y el Director te escucha. Los que trabajan tienen la pantalla encendida.

**Arreglos pedidos sobre E.**
- «Tu semana» e Instagram van uno debajo del otro, sin hueco arriba, con los días en botones de 28 px a 12,5 px.
- Instagram usa el alto que sobra para la curva de seguidores.
- Bajo la sala hay una leyenda (Trabajando, Te espera, Libre) y una pista de uso.

### Tokens que cambian respecto de E
| Token | Valor | Uso |
|---|---|---|
| `--scene-bubble` | `#FFFFFF` | globos (texto `#1A1A1A`, 17,4:1) |
| `--scene-sign-ink` | `#FFF6DC` | texto de los letreros de pared (de 8:1 en adelante sobre el tablero) |
| `--px` | `2px` | 1 pixel de la escena |
| `--font-pixel` | (se quita) | ya no hay texto en fuente pixel |

**Contraste (AA).**
- Globo amarillo: `#1A1A1A` sobre `#FFD23F`, 12,1:1.
- Placas del suelo: blanco sobre `rgba(20,20,20,.9)`, 17:1.
- La leyenda y la pista van en `--color-text-2` sobre el degradado oscuro, como en E.

**Riesgos.**
- Las líneas de los globos cruzan la pared. Se leen bien, pero si hay más de 4 personas trabajando habrá que limitar los globos visibles (por ejemplo, 4 y un «+2»).
- La escena tiene un tamaño fijo de 856×712 px. En pantallas chicas habría que escalarla en pasos enteros (1x) o pasar a la lista por zonas.
- El «!» queda sobre la mesa del Director y se confunde un poco con un objeto. Con la animación se nota más.
- Las posiciones de los globos están fijadas a mano para esta escena: en la app real hay que calcularlas.
- Generar las 3 imágenes tarda unos segundos y suma unos 270 KB al HTML.

## G · Oficina HD (modo día y noche)
Archivos:
- `g-oficina.html`, una sola página con los dos temas;
- `g-dia.png` y `g-noche.png` (1440×900, DSF 2);
- `g-dia-zoom.png` y `g-noche-zoom.png`, recortes de la oficina.

Fuente:
- `fuente/gen_g.py` dibuja la escena;
- `fuente/g_html.py` arma la página sobre `fuente/g-template.html`;
- se corre con `python3 fuente/gen_g.py`.

**1. Modo día y modo noche en toda la plataforma.**
- Ya no está el selector Mañana/Tarde/Noche.
- En la barra de arriba, junto a la campana, hay un interruptor con sol y luna: `<button id="tema" aria-label="Modo noche" aria-pressed>`.
- El tema va en `<html data-theme="dark|light">`:
  - por defecto sigue `prefers-color-scheme`;
  - al tocar el interruptor se guarda en `localStorage` (`vc-tema`);
  - un script mínimo en el `<head>` lo aplica antes de pintar, para que no parpadee.
- Los colores cambian en 200 ms; con `prefers-reduced-motion` no hay transición.
- La escena cambia de imagen según el tema, con un fundido de 200 ms.

**2. Personajes en alta definición.**
- La escena se dibuja con PIL a 4x del tamaño CSS (polígonos, elipses y trazos) y se reduce con LANCZOS a 2x (retina, 1712×1440). Se muestra sin `image-rendering: pixelated`, así que no hay bloques de píxel.
- Va como WebP incrustado, unos 300 KB por tema.
- Los personajes mantienen el estilo del juego:
  - cabeza grande, cuerpo entero y contorno suave;
  - ojos con brillo, cejas, nariz, boca y rubor;
  - pelo con mechones y reflejo, en 9 peinados;
  - ropa con sombra y pliegues: camiseta, traje, sudadera, camisa, rayas y chaleco;
  - accesorios: lentes, barba, gorra y auriculares;
  - los que están en escritorio tienen las manos sobre el teclado.
- Los muebles tienen bordes limpios y todo proyecta una sombra suave en el suelo.

**3. Oficina más grande, por áreas.**
- Es una sola planta abierta, vista más de cerca, que llena todo el panel: el suelo sigue hasta el borde de abajo.
- Cada área tiene su alfombra de color, su cartel y sus límites:
  - **Guion** (2 puestos): rincón del fondo, con un tablero de notas;
  - **Edición** (4 puestos): pared izquierda;
  - **Inteligencia** (5 puestos): pared derecha;
  - **Dirección**: isla central con alfombra naranja, mesa grande, el Director y los otros 3;
  - **Distribución** (2 puestos) y **Análisis** (1 puesto, con una pantalla de métricas): cada una con su tabique de vidrio;
  - **Café y descanso**: abajo, con barra de café, sofás, plantas y libreros.
- Los puestos están separados por:
  - mamparas de tela entre puesto y puesto;
  - tabiques de vidrio entre áreas;
  - jardineras bajas hacia los pasillos.
- Todo cabe sin arrastrar.

**4. Arreglos de la F.**
- **Globos:** son 3 y van pegados a la cabeza, sin líneas largas:
  - Guionista: «2 guiones para el lunes»;
  - Gerente de redes: «3 publicaciones para hoy»;
  - Jefe de Calidad, en amarillo y al costado: «Te toca aprobar 3 videos».
- Los otros 2 que trabajan (Editor de video y Viralidad) solo muestran su tarea en la tarjeta al pasar el mouse.
- **Caras:** todos miran hacia ti. En los escritorios, el monitor queda a un costado y la persona detrás de la mesa.
- **«Dirección»:** placa en el suelo, junto a la isla.
- **«!»:** va sobre la cabeza del Jefe de Calidad, con un rebote suave de 4 px (se apaga con `prefers-reduced-motion`).
- **Escena:** llena el panel. La leyenda y la pista de uso van en placas sobre la escena.

**Se mantiene:** el menú completo, «Te toca a ti», el `<button aria-label="Hablar con el Director">`, la tarjeta al pasar el mouse (nombre, estado, zona, qué hace y tarea) y las zonas de toque de 44 px o más.

### Tokens del modo día
| Token | Valor | Contraste |
|---|---|---|
| `--color-bg` | `#F6F6F7` | fondo |
| `--color-panel` / `--color-panel-2` / `--color-field` | `#FFFFFF` / `#F1F1F3` / `#F1F1F3` | superficies |
| `--color-line` | `#E4E4E7` | bordes |
| `--color-text` | `#18181B` | 17,7:1 sobre blanco |
| `--color-text-2` | `#52525B` | 7,7:1 sobre blanco y 6,9:1 sobre `#F1F1F3` |
| `--color-text-3` | `#5E5E66` | 6,4:1 |
| `--color-action` | `#4560EF` | blanco encima 5,0:1 |
| `--color-action-soft` | `#3F55D9` | botones de borde, 6,0:1 |
| `--color-link` | `#3A4CC0` | 7,1:1 |
| `--color-ok` | `#1E9A60` | puntos de estado |
| `--grad-ember` / `--grad-rose` / `--grad-copper` / `--grad-teal` | tintes suaves (`#FFCDB6→#FFF3EC`, `#FFC9D7→#FFF3F6`, `#F9D3B0→#FDF5EE`, `#BFE4DD→#F1F8F7`) | texto `#18181B` de 12:1 en adelante |
| `--cc-ink` / `--cc-ink-2` | `#18181B` / `#3F3F46` | 7,3:1 en el tinte más oscuro |
| `--week-on-bg` / `--week-off-bg` | `#18181B` / `rgba(24,24,27,.07)` | días con publicación / sin ella |
| `--plate-bg` / `--plate-ink` | `rgba(255,255,255,.94)` / `#18181B` | placas sobre la escena |

En el modo noche los tokens son los de D. Lo que antes estaba fijo ahora sale de tokens:
- el texto de las tarjetas de color;
- los días de la semana;
- la capa oscura de los contadores;
- las placas de la escena.

**Riesgos.**
- Las posiciones de globos, placas y zonas de toque están calculadas para esta escena. En la app real hay que calcularlas desde la planta.
- La escena mide fijo 856×720. En pantallas más chicas conviene escalarla o pasar a una lista por áreas.
- El globo amarillo del Jefe de Calidad tapa parte del escritorio de Análisis (no a la persona).
- El globo del Gerente de redes queda muy cerca del brazo de Actualizaciones.
- La página pesa unos 780 KB por las dos imágenes incrustadas.
- `gen_g.py` tarda unos 20 s y deja `g-escena-d.png`, `g-escena-n.png` y `g-meta.json` en `fuente/`.

## H · Oficina Habbo con la planta de G (aprobada)

`h-oficina.html` (41 KB) + `h-escena-d.png` (29 KB) y `h-escena-n.png` (31 KB), PNG con paleta, cargadas por ruta relativa. Capturas: `h-dia.png`, `h-noche.png`, `h-dia-zoom.png`, `h-noche-zoom.png`. Generador: `fuente/gen_h.py` (reusa la planta de `gen_g.py`) + `fuente/h_html.py` + `fuente/h-template.html`. Coordenadas para la app: `fuente/h-escena-meta.json`.

**Igual que G:** planta, cubículos, vidrios, jardineras, isla del Director, Café y descanso, letreros, estantes; modo día/noche con el botón, tokens claros/oscuros, menú, columna derecha y barra de abajo.

**Cambia el dibujo:** pixel art tipo Habbo como F. Escena nativa 428×360 mostrada a 2× exacto con `image-rendering: pixelated`; borde oscuro de 1 px, 2–3 tonos por color, escalones isométricos 2:1, parquet con juntas de 1 px. Personas de cuerpo entero, cabeza grande, de frente, peinados y tonos de piel variados.
- Día: sol en las ventanas y manchas de sol duras en el piso.
- Noche: ciudad con luces y luna; lámparas y pantallas iluminan en bandas de color (4 niveles), sin degradados suaves.

**Arreglos:**
1. El «!» (con rebote suave, se apaga con movimiento reducido) va dentro del globo amarillo «Te toca aprobar 3 videos», justo sobre la cabeza del Jefe de Calidad; no tapa Análisis ni a nadie.
2. Los globos se colocan solos: buscan el sitio más cercano a la cabeza sin tapar personas, letreros ni placas, con un palito corto hasta la cabeza. El del Gerente de redes ya no toca ningún brazo.
3. Escena en archivos aparte (antes ~780 KB incrustados).
- La placa de ayuda se acortó a «Toca a alguien para ver qué hace» para no tapar «Café y descanso».

**Ajustes finales (tras la aprobación):**
1. Noche: la lámpara de la mesa de Dirección da un halo grande en bandas de pixel sobre la isla, y el Director, el Director creativo, el Project manager y el Jefe de Calidad se pintan con colores casi de día (cálidos), más claros que el resto.
2. Día: las mamparas eran blanquecinas porque el vidrio reemplazaba el fondo en vez de mezclarse. Ahora son casi transparentes (se ven el suelo y la gente detrás), con dos rayas de reflejo en diagonal y marco gris.
3. La cara de los globos se dibuja a 16×16 px y se muestra a 32 px (2× exacto, `pixelated`). Los globos miden 36 px de alto.

**`fuente/h-escena-meta.json`** (px CSS sobre la escena de 856×720):
- `personajes`: id de `equipo.json`, nombre, caja visible x, y, w, h, `cabeza` y `pie`;
- `director`: zona de clic y botón «Hablar con el Director»;
- `letreros`: los 3 de pared y las 4 etiquetas de piso;
- `globos`: posición actual de los 3 globos.

**Riesgos:**
- El palito del Gerente es diagonal y algo largo (~50 px) porque no hay espacio libre justo encima.
- Los reflejos del vidrio quedan casi verticales en los tramos cortos.
- Si cambian los nombres o el texto de los globos, hay que regenerar; si no hay lugar, `gen_h.py` se detiene con «sin lugar para el globo de …».
