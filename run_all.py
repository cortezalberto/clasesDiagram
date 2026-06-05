"""
run_all.py — Ejecuta las demos de los 11 ejercicios en orden.

Uso:
    python3 run_all.py
"""

import importlib
import sys

MODULOS = [
    "ej01_figuras",
    "ej02_paises",
    "ej03_gasto_publico",
    "ej04_cooperativa",
    "ej05_restaurantes",
    "ej06_parques",
    "ej07_esqui",
    "ej08_aerodromo",
    "ej09_museo",
    "ej10_olimpiadas",
    "ej11_cosmetica",
]


def main() -> int:
    fallos = 0
    for nombre in MODULOS:
        try:
            mod = importlib.import_module(nombre)
            mod.demo()
        except AssertionError as e:
            fallos += 1
            print(f"*** ASSERTION FALLIDA en {nombre}: {e} ***\n")
        except Exception as e:  # noqa: BLE001
            fallos += 1
            print(f"*** ERROR en {nombre}: {type(e).__name__}: {e} ***\n")

    total = len(MODULOS)
    print("=" * 60)
    if fallos == 0:
        print(f"TODOS OK ✓  ({total}/{total} ejercicios)")
    else:
        print(f"{total - fallos}/{total} OK, {fallos} con fallos")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
