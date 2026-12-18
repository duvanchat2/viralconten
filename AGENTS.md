# viralconten · instrucciones para agentes (Codex, Claude Code y otros)

Proyecto independiente desde el 18-12-2026. Nació como copia de Creator OS (`duvanchat2/partner-content`), pero ya no trae cambios de ese proyecto ni le manda los suyos. El único remoto es `origin` (`duvanchat2/viralconten`). Nunca agregues un remoto al original ni abras PRs allí.

## Qué hay
- `app/`: motor de video en Python (FastAPI y ffmpeg). Es determinista y no usa IA de pago.
- `meta_api/`: servicio aparte que publica en Instagram y Facebook por la API de Meta.
- `plataforma/v2/`: la plataforma (pantallas `*.dc.html` con su runtime `support.js`). Se publica como artifact de claude.ai.
- `plugin/`: plugin de Claude Code `viral` (marketplace `viralconten`). Comandos: `/viral:instalar`, `/viral:ronda`, `/viral:actualizar`, `/viral:conectar`, `/viral:respaldo` y `/viral:frecuencia`.
- `instalador/`: instaladores para Windows (`instalar.ps1`) y Mac.
- `templates/`: estilo de video de cada cliente (`*.yaml`).

## Ramas y Git
- Nunca trabajes directo en `main`. Usa una rama por tema: `codex/<tema>` en Codex y `claude/<tema>` en Claude Code. Sube la rama y abre un PR hacia `main`.
- Antes de empezar, `git pull` en `main`. Un commit por tema.
- No toques el mismo archivo `.dc.html` desde dos ramas a la vez: son archivos enormes y mezclarlos es difícil.
- Nunca subas `.env`, `creator-os.env`, claves ni datos de clientes.

## Reglas del código
- `plataforma/v2/support.js` no se toca.
- Si cambias el template de `plataforma/v2/Creator OS v2.dc.html`, regenera el Inicio con `node scripts/precompilar-inicio.cjs` (requiere `npm ci` en `tests/e2e`) y sube `inicio.precompiled.js` en el mismo commit.
- Estos nombres internos se quedan como están para no romper instalaciones: la meta `creator-os:cid`, `creator-os.env`, `creator-os.local.json` y la carpeta `docs/creator-os/`.
- Las plantillas de `templates/` no tienen valores por defecto: si falta un campo, es un error. No agregues valores de estilo al código.
- Si cambias el plugin, sube la `version` de `plugin/.claude-plugin/plugin.json` y anota el cambio en `CHANGELOG.md`.

## Pruebas
- Python: `python -m pytest -q`. Deben pasar antes de cada PR.
- Navegador (e2e): ver `tests/e2e/README.md` (`npm ci`, `npx playwright install chromium` y `node run-audit.cjs final`). No corras dos suites a la vez.
- Para ver la plataforma sin instalar nada: `python -m http.server 8765` dentro de `plataforma/v2/` y abrir `Creator OS v2.dc.html`.

## Diseño
El estado del diseño y sus reglas están en `design/creator-os/ESTADO.md`. Se va a hacer un rediseño completo: hasta que se apruebe la dirección nueva, no cambies estilos por tu cuenta. Todo cambio de diseño se anota en `design/creator-os/NOTAS-DISENO.md`.

## Idioma
Responde en español. Los textos de la plataforma son para clientes sin conocimientos técnicos: escríbelos cortos y sin tecnicismos.
