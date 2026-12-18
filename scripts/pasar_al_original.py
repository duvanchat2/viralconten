"""Pasa herramientas o cambios de esta copia personal (viralconten) al proyecto original (partner-content).

Uso (desde la raiz del repo, con el arbol limpio):
  python scripts/pasar_al_original.py traer
      Trae lo nuevo del original y lo mezcla en esta copia (git merge upstream/main).
  python scripts/pasar_al_original.py pasar --rama mi-herramienta --rutas plugin/skills/mi-cosa app/mi_cosa.py
      Crea la rama desde upstream/main con SOLO esas rutas, tal como estan hoy aqui.
  python scripts/pasar_al_original.py pasar --rama mi-arreglo --commits abc1234 def5678
      Igual, pero llevando esos commits (cherry-pick).
  python scripts/pasar_al_original.py ver
      Lista lo que tiene esta copia y el original no (commits y archivos).

No publica nada: al final imprime los comandos para subir la rama y abrir el PR en borrador.
Nunca toca la rama main del original.
"""
from __future__ import annotations

import argparse
import subprocess
import sys

ORIGINAL = "upstream"
BASE = f"{ORIGINAL}/main"


def git(*args: str, check: bool = True) -> str:
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode != 0:
        sys.exit(f"git {' '.join(args)} fallo:\n{r.stderr.strip() or r.stdout.strip()}")
    return r.stdout.strip()


def exigir_limpio() -> None:
    if git("status", "--porcelain"):
        sys.exit("Hay cambios sin guardar. Haz commit o guardalos antes (git stash) y vuelve a correr.")


def exigir_original() -> None:
    if ORIGINAL not in git("remote").split():
        sys.exit(f"No existe el remoto '{ORIGINAL}'. Crea el enlace con: git remote add {ORIGINAL} <url del original>")


def cmd_traer(_: argparse.Namespace) -> None:
    exigir_original()
    exigir_limpio()
    git("fetch", ORIGINAL)
    print(git("merge", "--no-edit", BASE, check=False) or "Ya estaba al dia.")
    print("Si hubo conflictos, resuelvelos y haz commit; si no, ya quedo.")


def cmd_ver(_: argparse.Namespace) -> None:
    exigir_original()
    git("fetch", ORIGINAL)
    print("Commits que solo tiene esta copia:")
    print(git("log", "--oneline", f"{BASE}..HEAD") or "  (ninguno)")
    print("\nArchivos distintos frente al original:")
    print(git("diff", "--stat", BASE, "HEAD") or "  (ninguno)")


def cmd_pasar(a: argparse.Namespace) -> None:
    exigir_original()
    exigir_limpio()
    if bool(a.rutas) == bool(a.commits):
        sys.exit("Indica --rutas o --commits (uno de los dos).")
    if a.rama in ("main", "master"):
        sys.exit("La rama no puede llamarse main: el original no se toca directo.")
    actual = git("rev-parse", "--abbrev-ref", "HEAD")
    git("fetch", ORIGINAL)
    git("switch", "-c", a.rama, BASE)
    try:
        if a.rutas:
            git("checkout", actual, "--", *a.rutas)
            git("commit", "-m", a.mensaje or f"Pasar al original: {', '.join(a.rutas)}")
        else:
            git("cherry-pick", *a.commits)
    except SystemExit:
        git("cherry-pick", "--abort", check=False)
        git("switch", actual, check=False)
        git("branch", "-D", a.rama, check=False)
        raise
    git("switch", actual)
    print(f"Listo: la rama '{a.rama}' sale del original y lleva solo lo que pediste.")
    print("Revisala y, si esta bien, sube y abre el PR en borrador:")
    print(f"  git push {ORIGINAL} {a.rama}")
    print(f"  gh pr create --draft --repo duvanchat2/partner-content --base main --head {a.rama}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("traer").set_defaults(f=cmd_traer)
    sub.add_parser("ver").set_defaults(f=cmd_ver)
    s = sub.add_parser("pasar")
    s.add_argument("--rama", required=True)
    s.add_argument("--rutas", nargs="+")
    s.add_argument("--commits", nargs="+")
    s.add_argument("--mensaje")
    s.set_defaults(f=cmd_pasar)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
