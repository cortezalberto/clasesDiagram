"""
Ejercicio 10 — Juegos Olímpicos
===============================

Modelo UML implementado:

    Herencia: Complejo <|-- Monodeportivo / Polideportivo {disjoint}
    Composiciones: Sede 1 *-- 1..* Complejo (se divide en)
                   Complejo 1 *-- * Area (tiene)
                   Complejo 1 *-- * Evento (celebra)
    Asociaciones: Evento * -- * Comisario (involucra)
                  Evento * -- * Material (requiere)
    Atributos: Sede{ presupuesto, /nro_complejos }
               Evento{ fecha, duracion, nro_participantes, /nro_comisarios }

Decisiones de modelado relevantes:
- Misma raíz verbal "dividir": "se divide en complejos" = COMPOSICIÓN;
  "se subdivide en mono/poli" = HERENCIA (manejan distinta información).
- "número de complejos" y "número de comisarios" son DERIVADOS (aunque el
  enunciado diga "se almacena"): se cuentan de las relaciones.
- Complejo-Evento es composición; Evento-Comisario es asociación N:M (el
  comisario existe aparte y participa en varios eventos).
"""

from __future__ import annotations
from abc import ABC
from datetime import date


class Comisario:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.eventos: list["Evento"] = []   # lista de eventos (N:M)

    def __repr__(self):
        return f"Comisario({self.nombre})"


class Material:
    def __init__(self, nombre: str):
        self.nombre = nombre

    def __repr__(self):
        return f"Material({self.nombre})"


class Area:
    def __init__(self, deporte: str, situacion: str):
        self.deporte = deporte
        self.situacion = situacion   # centro, esquina N-E... (valor)

    def __repr__(self):
        return f"Area({self.deporte}, {self.situacion})"


class Evento:
    def __init__(self, nombre: str, fecha: date, duracion: int, nro_participantes: int):
        self.nombre = nombre
        self.fecha = fecha
        self.duracion = duracion
        self.nro_participantes = nro_participantes
        self.comisarios: list[Comisario] = []   # * -- * (involucra)
        self.materiales: list[Material] = []     # * -- * (requiere)

    def involucrar(self, comisario: Comisario) -> None:
        self.comisarios.append(comisario)
        comisario.eventos.append(self)

    def requerir(self, material: Material) -> None:
        self.materiales.append(material)

    @property
    def nro_comisarios(self) -> int:
        """DERIVADO: count de la relación, no se almacena."""
        return len(self.comisarios)

    def __repr__(self):
        return f"Evento({self.nombre})"


# ----------------------------------------------------- Jerarquía Complejo
class Complejo(ABC):
    def __init__(self, localizacion: str, jefe_organizacion: str, area_ocupada: float):
        self.localizacion = localizacion
        self.jefe_organizacion = jefe_organizacion
        self.area_ocupada = area_ocupada       # número (no la clase Area)
        self.areas: list[Area] = []            # composición
        self.eventos: list[Evento] = []        # composición (celebra)

    def agregar_area(self, deporte: str, situacion: str) -> Area:
        a = Area(deporte, situacion); self.areas.append(a); return a

    def celebrar(self, evento: Evento) -> Evento:
        self.eventos.append(evento); return evento

    def __repr__(self):
        return f"{type(self).__name__}({self.localizacion})"


class Monodeportivo(Complejo):
    """Un único deporte."""
    def __init__(self, localizacion, jefe, area_ocupada, deporte_unico: str):
        super().__init__(localizacion, jefe, area_ocupada)
        self.deporte_unico = deporte_unico


class Polideportivo(Complejo):
    """Varios deportes (maneja distinta información que el monodeportivo)."""
    def __init__(self, localizacion, jefe, area_ocupada, deportes: list[str]):
        super().__init__(localizacion, jefe, area_ocupada)
        self.deportes = deportes


class Sede:
    def __init__(self, nombre: str, presupuesto: float):
        self.nombre = nombre
        self.presupuesto = presupuesto
        self.complejos: list[Complejo] = []   # composición 1..*

    def agregar_complejo(self, complejo: Complejo) -> Complejo:
        self.complejos.append(complejo); return complejo

    @property
    def nro_complejos(self) -> int:
        """DERIVADO: aunque el enunciado diga 'se almacena', se cuenta."""
        return len(self.complejos)

    def __repr__(self):
        return f"Sede({self.nombre})"


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 10: Juegos Olímpicos ==")

    sede = Sede("Villa Olímpica", 50_000_000)
    estadio = sede.agregar_complejo(
        Monodeportivo("Sector A", "Ing. Ruiz", 12000, "atletismo"))
    poli = sede.agregar_complejo(
        Polideportivo("Sector B", "Lic. Gómez", 8000, ["básquet", "vóley"]))

    print(f"{sede} tiene {sede.nro_complejos} complejos (derivado)")
    assert isinstance(estadio, Complejo) and isinstance(poli, Complejo)

    estadio.agregar_area("atletismo", "centro")
    estadio.agregar_area("salto", "esquina N-E")

    carrera = estadio.celebrar(Evento("100m llanos", date(2026, 8, 1), 1, 8))
    salto = estadio.celebrar(Evento("Salto en alto", date(2026, 8, 2), 2, 12))

    c1, c2 = Comisario("Ana"), Comisario("Beto")
    carrera.involucrar(c1)
    carrera.involucrar(c2)
    salto.involucrar(c1)   # el mismo comisario en varios eventos (N:M)

    carrera.requerir(Material("tacos de salida"))
    salto.requerir(Material("colchoneta"))
    salto.requerir(Material("listón"))

    print(f"{carrera}: {carrera.nro_comisarios} comisarios (derivado), "
          f"materiales={carrera.materiales}")
    print(f"{c1.nombre} participa en {len(c1.eventos)} eventos: {c1.eventos}")
    assert len(c1.eventos) == 2  # N:M confirmado

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
