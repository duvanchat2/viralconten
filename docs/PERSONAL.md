# viralconten · proyecto independiente

Nació como copia completa (con historial) de `duvanchat2/partner-content`, tomada el 18-12-2026 en el commit `6a99587`. Desde el 18-12-2026 es un proyecto aparte: no trae cambios del original ni le pasa los suyos. El único remoto es `origin` (`duvanchat2/viralconten`).

## Nombre del plugin
- Plugin `viral`, marketplace `viralconten`: se instala con `claude plugin install viral@viralconten` y los comandos son `/viral:instalar`, `/viral:ronda`, `/viral:actualizar`, `/viral:conectar`, `/viral:respaldo` y `/viral:frecuencia`.
- Los nombres internos siguen igual para no romper instalaciones: la meta `creator-os:cid`, `creator-os.env`, `creator-os.local.json` y la carpeta `docs/creator-os/`.

## Cómo trabajar
- Antes de empezar: `git pull`. Al terminar: `git push`.
- Un solo lugar a la vez: no edites el mismo archivo en local y en la web sin sincronizar.
- Cambios grandes: rama y PR dentro de `viralconten`, no directo a `main`.
