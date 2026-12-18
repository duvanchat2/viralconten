# viralconten · copia personal de Creator OS

Esta carpeta es una copia completa (con historial) de `duvanchat2/partner-content`, tomada el 18-12-2026 en el commit `6a99587`. Aquí se trabaja la versión personal. El original sigue como remoto `upstream`; este repo es `origin` (privado).

## Cómo trabajar sin que se estorben
- **Lo propio, en archivos propios.** Una herramienta nueva va en carpetas o archivos nuevos (`plugin/skills/<nombre>`, `app/<nombre>.py`, `tests/test_<nombre>.py`). Tocar poco los archivos que ya existen hace que pasarla al original no choque.
- **Un tema por commit.** Así se puede llevar uno solo con `--commits`.
- **Lo personal no sale.** Marca, claves y datos propios se quedan en archivos que no se pasan (nunca los incluyas en `--rutas`).

## Comandos (desde la raíz, con el árbol limpio)
Ver qué tiene esta copia que el original no:
```
python scripts/pasar_al_original.py ver
```
Traer lo nuevo del original:
```
python scripts/pasar_al_original.py traer
```
Pasar una herramienta al original (rama nueva desde `upstream/main`, solo esas rutas):
```
python scripts/pasar_al_original.py pasar --rama mi-herramienta --rutas plugin/skills/mi-cosa app/mi_cosa.py
```
O pasar commits concretos:
```
python scripts/pasar_al_original.py pasar --rama mi-arreglo --commits abc1234
```
El script **no publica nada**: deja la rama lista y te muestra los dos comandos para subirla y abrir el PR en borrador. El original no se toca sin tu paso.

## Reglas
- Nunca se sube directo a `main` del original: siempre rama y PR en borrador.
- Si al traer lo nuevo hay conflictos, se resuelven aquí, no en el original.
