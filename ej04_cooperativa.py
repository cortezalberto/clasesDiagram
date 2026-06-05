"""
Ejercicio 4 — Cooperativa agrícola
==================================

Modelo UML implementado:

    Herencia (real): Cereal <|-- CosechaGruesa / CosechaFina / Pastura
    Clasificación de Lote (DERIVADA): es_especial() según minerales contenidos
    Asociaciones: Lote   * -- *    Mineral (contiene)
                  Cereal * -- 1..* Mineral (requiere)
    Atributos: Mineral{ nombre, tipo:{primario|secundario} }
               Lote{ historico_siembra: List[Cereal] }
    Método: Lote.satisface(c) = c.requiere ⊆ this.contiene
            Y (si c es Pastura: no hay Pastura en histórico)

Decisiones de modelado relevantes:
- "clasificados como especiales/comunes" -> NO es herencia: es CLASIFICACIÓN
  DERIVADA (`es_especial()` depende de los minerales, que pueden cambiar).
- "se clasifican en gruesa/fina/pastura" -> SÍ es herencia (tipo fijo).
  La MISMA palabra "clasificar", dos situaciones distintas.
- Regla pastura: combina historial (qué se sembró antes) con la decisión
  presente -> el Lote recuerda `historico_siembra`.
"""

from __future__ import annotations
from abc import ABC
from enum import Enum


class TipoMineral(Enum):
    PRIMARIO = "primario"
    SECUNDARIO = "secundario"


class Mineral:
    def __init__(self, nombre: str, tipo: TipoMineral):
        self.nombre = nombre
        self.tipo = tipo

    def __repr__(self):
        return f"{self.nombre}({self.tipo.value})"

    def __hash__(self):
        return hash(self.nombre)

    def __eq__(self, otro):
        return isinstance(otro, Mineral) and otro.nombre == self.nombre


# --------------------------------------------------- Jerarquía Cereal (herencia real)
class Cereal(ABC):
    def __init__(self, nombre: str, minerales_requeridos: list[Mineral]):
        self.nombre = nombre
        if not minerales_requeridos:
            raise ValueError("Un cereal requiere 1..* minerales")
        self.requiere: set[Mineral] = set(minerales_requeridos)  # * -- 1..*

    def __repr__(self):
        return f"{type(self).__name__}({self.nombre})"


class CosechaGruesa(Cereal): ...   # girasol, maíz...
class CosechaFina(Cereal): ...     # trigo, avena...
class Pastura(Cereal): ...         # alfalfa, trébol...


# ---------------------------------------------------------------------- Lote
class Lote:
    def __init__(self, codigo: str, minerales: list[Mineral] | None = None):
        self.codigo = codigo
        self.contiene: set[Mineral] = set(minerales or [])     # * -- *
        self.historico_siembra: list[Cereal] = []

    # --- clasificación DERIVADA (no es herencia) ---
    def es_especial(self) -> bool:
        """Especial si contiene algún mineral de interés primario."""
        return any(m.tipo is TipoMineral.PRIMARIO for m in self.contiene)

    def categoria(self) -> str:
        return "especial" if self.es_especial() else "común"

    # --- método central: ¿puede sembrarse este cereal? ---
    def satisface(self, cereal: Cereal) -> bool:
        """Contiene todos los minerales requeridos; y si es Pastura, no debe
        haberse sembrado otra Pastura antes (regla de historial)."""
        if not cereal.requiere.issubset(self.contiene):
            return False
        if isinstance(cereal, Pastura):
            if any(isinstance(c, Pastura) for c in self.historico_siembra):
                return False
        return True

    def sembrar(self, cereal: Cereal) -> None:
        if not self.satisface(cereal):
            raise ValueError(f"{self.codigo} no satisface los requerimientos de {cereal}")
        self.historico_siembra.append(cereal)

    def cereales_aconsejados(self, catalogo: list[Cereal]) -> list[Cereal]:
        """El 'sistema aconseja' qué cereales pueden sembrarse (método, no clase)."""
        return [c for c in catalogo if self.satisface(c)]

    def __repr__(self):
        return f"Lote({self.codigo}, {self.categoria()})"


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 4: Cooperativa agrícola ==")

    nitrogeno = Mineral("Nitrógeno", TipoMineral.PRIMARIO)
    fosforo = Mineral("Fósforo", TipoMineral.PRIMARIO)
    potasio = Mineral("Potasio", TipoMineral.SECUNDARIO)
    azufre = Mineral("Azufre", TipoMineral.SECUNDARIO)

    maiz = CosechaGruesa("Maíz", [nitrogeno, potasio])
    trigo = CosechaFina("Trigo", [nitrogeno])
    alfalfa = Pastura("Alfalfa", [fosforo, potasio])
    trebol = Pastura("Trébol", [potasio])
    catalogo = [maiz, trigo, alfalfa, trebol]

    lote_a = Lote("A1", [nitrogeno, fosforo, potasio])   # tiene primario -> especial
    lote_b = Lote("B2", [potasio, azufre])               # solo secundarios -> común

    print(f"{lote_a} (especial={lote_a.es_especial()})")
    print(f"{lote_b} (especial={lote_b.es_especial()})")

    print(f"Aconsejados para {lote_a.codigo}: {lote_a.cereales_aconsejados(catalogo)}")
    print(f"Aconsejados para {lote_b.codigo}: {lote_b.cereales_aconsejados(catalogo)}")

    # Regla pastura: sembrar alfalfa, luego trébol debería fallar
    lote_a.sembrar(alfalfa)
    print(f"Sembrado en {lote_a.codigo}: {lote_a.historico_siembra}")
    print(f"¿Puede sembrar Trébol (otra pastura) ahora? {lote_a.satisface(trebol)}")
    try:
        lote_a.sembrar(trebol)
        assert False
    except ValueError as e:
        print(f"Regla pastura verificada: {e}")

    # Clasificación derivada: si al lote B le agregamos un primario, pasa a especial
    lote_b.contiene.add(nitrogeno)
    print(f"Tras agregar primario, {lote_b.codigo} ahora es: {lote_b.categoria()}")

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
