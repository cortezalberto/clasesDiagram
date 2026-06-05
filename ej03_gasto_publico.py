"""
Ejercicio 3 — Control de gasto público
=======================================

Modelo UML implementado (reusa Ej. 2):

    Pais 1 *-- 1..* Provincia    Provincia 1 *-- 1..* Ciudad
    Ciudad 1 *-- 5 Impuesto

    Métodos (DERIVADOS, no se almacenan):
        Ciudad.total_recaudado()   Ciudad.controlada()   (>100000 hab.)
        Ciudad.en_deficit()        Provincia.mitad_ciudades_en_deficit()
        Pais.ciudades_deficitarias()   Pais.provincias_en_riesgo()

Decisiones de modelado relevantes:
- "ciudades con más de 100.000 habitantes" NO es una subclase CiudadGrande:
  es una CONDICIÓN derivada (método `controlada()`).
- "cinco tipos de impuestos" -> clase Impuesto con multiplicidad fija 5
  (no cinco atributos imp1..imp5).
- `total_recaudado`, `en_deficit` son DERIVADOS: se calculan, no se guardan.
- Ambigüedad documentada: "más de la mitad de las ciudades" se calcula sobre
  las ciudades CONTROLADAS (>100k). Es una decisión explícita (ver nota).
"""

from __future__ import annotations

UMBRAL_CONTROL = 100_000  # {regla: el control aplica a ciudades > 100.000 hab.}


class Impuesto:
    """Clase (tiene estructura: tipo + monto). Multiplicidad fija 5 por ciudad."""
    def __init__(self, tipo: str, monto_recaudado: float):
        self.tipo = tipo
        self.monto_recaudado = float(monto_recaudado)

    def __repr__(self):
        return f"Impuesto({self.tipo}=${self.monto_recaudado:,.0f})"


class Ciudad:
    def __init__(self, nombre: str, habitantes: int, gasto_mantenimiento: float):
        self.nombre = nombre
        self.habitantes = int(habitantes)
        self.gasto_mantenimiento = float(gasto_mantenimiento)
        self.impuestos: list[Impuesto] = []  # composición *-- 5

    def agregar_impuesto(self, tipo: str, monto: float) -> Impuesto:
        if len(self.impuestos) >= 5:
            raise ValueError("Una ciudad recauda por exactamente 5 tipos de impuestos")
        imp = Impuesto(tipo, monto)
        self.impuestos.append(imp)
        return imp

    # --- métodos derivados (no se almacenan) ---
    def total_recaudado(self) -> float:
        return sum(i.monto_recaudado for i in self.impuestos)

    def controlada(self) -> bool:
        return self.habitantes > UMBRAL_CONTROL

    def en_deficit(self) -> bool:
        return self.gasto_mantenimiento > self.total_recaudado()

    def __repr__(self):
        return f"Ciudad({self.nombre}, {self.habitantes:,} hab.)"


class Provincia:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.ciudades: list[Ciudad] = []

    def agregar_ciudad(self, ciudad: Ciudad) -> Ciudad:
        self.ciudades.append(ciudad)
        return ciudad

    def _controladas(self) -> list[Ciudad]:
        return [c for c in self.ciudades if c.controlada()]

    def mitad_ciudades_en_deficit(self) -> bool:
        """{decisión documentada}: el universo son las ciudades CONTROLADAS."""
        controladas = self._controladas()
        if not controladas:
            return False
        en_def = sum(1 for c in controladas if c.en_deficit())
        return en_def > len(controladas) / 2

    def __repr__(self):
        return f"Provincia({self.nombre})"


class Pais:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.provincias: list[Provincia] = []

    def agregar_provincia(self, prov: Provincia) -> Provincia:
        self.provincias.append(prov)
        return prov

    @property
    def ciudades(self) -> list[Ciudad]:
        return [c for p in self.provincias for c in p.ciudades]

    # --- consultas que pide "el sistema" (métodos, no estructura) ---
    def ciudades_deficitarias(self) -> list[Ciudad]:
        """Ciudades controladas que gastan más de lo que recaudan."""
        return [c for c in self.ciudades if c.controlada() and c.en_deficit()]

    def provincias_en_riesgo(self) -> list[Provincia]:
        return [p for p in self.provincias if p.mitad_ciudades_en_deficit()]


# ----------------------------------------------------------------------- Demo
def _ciudad(nombre, hab, gasto, recaudaciones):
    c = Ciudad(nombre, hab, gasto)
    for tipo, monto in recaudaciones:
        c.agregar_impuesto(tipo, monto)
    return c


def demo() -> None:
    print("== Ejercicio 3: Control de gasto público ==")

    impuestos5 = lambda base: [("imp1", base), ("imp2", base * .5), ("imp3", base * .3),
                               ("imp4", base * .1), ("imp5", base * .1)]

    pais = Pais("País X")
    prov = pais.agregar_provincia(Provincia("Provincia Norte"))

    # recauda 2M, gasta 3M -> déficit, y es controlada (>100k)
    prov.agregar_ciudad(_ciudad("Capital", 500_000, 3_000_000, impuestos5(1_000_000)))
    # recauda 1.9M, gasta 1.5M -> superávit, controlada
    prov.agregar_ciudad(_ciudad("Puerto", 200_000, 1_500_000, impuestos5(1_000_000)))
    # gasta más que recauda PERO tiene < 100k -> no controlada -> no cuenta
    prov.agregar_ciudad(_ciudad("Villa Chica", 50_000, 999_999, impuestos5(100_000)))
    # recauda poco, gasta mucho -> déficit, controlada
    prov.agregar_ciudad(_ciudad("Industrial", 300_000, 2_000_000, impuestos5(800_000)))

    for c in pais.ciudades:
        print(f"  {c}: recauda ${c.total_recaudado():,.0f}, gasta "
              f"${c.gasto_mantenimiento:,.0f} -> controlada={c.controlada()}, "
              f"déficit={c.en_deficit()}")

    print(f"Ciudades deficitarias (controladas): {pais.ciudades_deficitarias()}")
    print(f"Provincias en riesgo: {pais.provincias_en_riesgo()}")

    # Validación: máximo 5 impuestos
    try:
        pais.ciudades[0].agregar_impuesto("imp6", 1)
        assert False
    except ValueError as e:
        print(f"Restricción 5 impuestos verificada: {e}")

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
