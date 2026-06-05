"""
Ejercicio 9 — Museo
===================

Modelo UML implementado:

    GENERALIZACIÓN ORTOGONAL sobre ObjetoArte (dos ejes independientes):
        Eje tipo {disjoint}:        Pintura / Escultura / Otros
        Eje pertenencia {disjoint}: EnPrestamo / ColeccionPermanente
        -> cada objeto es UNA subclase de CADA eje a la vez.
    Asociaciones: ObjetoArte * -- 0..1 Artista (creado por)
                  ObjetoArte * -- 1 Origen
                  Exposicion * -- * ObjetoArte (exhibe)
                  EnPrestamo * -- 1 Coleccion (prestada por)
    Notas: {Artista.nombre único}  {Coleccion.nombre único}

Decisiones de modelado relevantes:
- Generalización ORTOGONAL: el error sería 5 subclases planas (sugeriría
  exclusión mutua). En Python lo resolvemos con COMPOSICIÓN de dos
  discriminadores (`tipo` y `pertenencia`), cada uno con su propia jerarquía,
  de modo que una Pintura PUEDA estar EnPrestamo o ser Permanente.
- "el nombre de la colección" del préstamo es una asociación a Coleccion,
  no un string.
- Los ejemplos (romano, egipcio, óleo...) son VALORES, no subclases.
"""

from __future__ import annotations
from abc import ABC
from datetime import date
from enum import Enum


# ------------------------------------------------- Eje 1: TIPO (disjunto)
class TipoObra(ABC):
    """Discriminador del eje 'tipo'. Subclases con atributos propios."""


class Pintura(TipoObra):
    def __init__(self, tipo_pintura: str, soporte: str, estilo: str):
        self.tipo_pintura = tipo_pintura   # óleo, acuarela... (valores)
        self.soporte = soporte
        self.estilo = estilo

    def __repr__(self):
        return f"Pintura({self.estilo})"


class Escultura(TipoObra):
    def __init__(self, material: str, altura: float, peso: float, estilo: str):
        self.material = material
        self.altura = altura
        self.peso = peso
        self.estilo = estilo

    def __repr__(self):
        return f"Escultura({self.material})"


class Otros(TipoObra):
    def __repr__(self):
        return "Otros"


# ----------------------------------------- Eje 2: PERTENENCIA (disjunto)
class Ubicacion(Enum):
    EXPOSICION = "exposición"
    ALMACEN = "almacén"


class Pertenencia(ABC):
    """Discriminador del eje 'pertenencia'."""


class EnPrestamo(Pertenencia):
    def __init__(self, coleccion: "Coleccion", fecha_recepcion: date, fecha_devolucion: date):
        self.coleccion = coleccion   # asociación * -- 1 (no es un string)
        self.fecha_recepcion = fecha_recepcion
        self.fecha_devolucion = fecha_devolucion

    def __repr__(self):
        return f"EnPrestamo(de {self.coleccion.nombre})"


class ColeccionPermanente(Pertenencia):
    def __init__(self, fecha_adquisicion: date, coste: float, ubicacion: Ubicacion):
        self.fecha_adquisicion = fecha_adquisicion
        self.coste = coste
        self.ubicacion = ubicacion   # enumerado, NO subclase

    def __repr__(self):
        return f"Permanente({self.ubicacion.value})"


# --------------------------------------------------------------- Soporte
class Origen:
    def __init__(self, pais: str, cultura: str, epoca: str):
        self.pais = pais
        self.cultura = cultura       # romano, egipcio... (valor)
        self.epoca = epoca

    def __repr__(self):
        return f"Origen({self.cultura}, {self.epoca})"


class Artista:
    _nombres: set[str] = set()  # {nombre único}

    def __init__(self, nombre: str, fecha_nac: date, pais: str, epoca: str,
                 estilo: str, fecha_defuncion: date | None = None):
        if nombre in Artista._nombres:
            raise ValueError("{Artista.nombre único}")
        Artista._nombres.add(nombre)
        self.nombre = nombre
        self.fecha_nac = fecha_nac
        self.fecha_defuncion = fecha_defuncion
        self.pais = pais
        self.epoca = epoca
        self.estilo = estilo

    def __repr__(self):
        return f"Artista({self.nombre})"


class Coleccion:
    _nombres: set[str] = set()  # {nombre único}

    def __init__(self, nombre: str, tipo: str, direccion: str, telefono: str, contacto: str):
        if nombre in Coleccion._nombres:
            raise ValueError("{Coleccion.nombre único}")
        Coleccion._nombres.add(nombre)
        self.nombre = nombre
        self.tipo = tipo   # museo, colección privada... (valor)
        self.direccion = direccion
        self.telefono = telefono
        self.contacto = contacto

    def __repr__(self):
        return f"Coleccion({self.nombre})"


# --------------------------------------------------------- ObjetoArte (ortogonal)
class ObjetoArte:
    """Clase central. Combina UN tipo y UNA pertenencia (ejes ortogonales)."""
    def __init__(self, nro_id: str, titulo: str, descripcion: str,
                 tipo: TipoObra, pertenencia: Pertenencia,
                 origen: Origen, artista: Artista | None = None,
                 anio_creacion: int | None = None):
        self.nro_id = nro_id
        self.titulo = titulo
        self.descripcion = descripcion
        self.tipo = tipo                  # eje 1 (Pintura/Escultura/Otros)
        self.pertenencia = pertenencia    # eje 2 (EnPrestamo/Permanente)
        self.origen = origen              # * -- 1
        self.artista = artista            # * -- 0..1 (si se conoce)
        self.anio_creacion = anio_creacion

    def es_pintura(self) -> bool:
        return isinstance(self.tipo, Pintura)

    def esta_en_prestamo(self) -> bool:
        return isinstance(self.pertenencia, EnPrestamo)

    def __repr__(self):
        return f"ObjetoArte({self.titulo}: {self.tipo} + {self.pertenencia})"


class Exposicion:
    def __init__(self, nombre: str, fecha_inicio: date, fecha_fin: date):
        self.nombre = nombre
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.objetos: set[ObjetoArte] = set()   # * -- *

    def exhibir(self, obj: ObjetoArte) -> None:
        self.objetos.add(obj)

    def __repr__(self):
        return f"Exposicion({self.nombre})"


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 9: Museo ==")

    velazquez = Artista("Velázquez", date(1599, 6, 6), "España", "Barroco", "realismo")
    prado = Coleccion("Museo del Prado", "museo", "Madrid", "555", "Dir. Prado")
    origen_esp = Origen("España", "europea", "Barroco")

    # Una PINTURA que además es PERMANENTE (combinación de ejes ortogonales)
    meninas = ObjetoArte(
        "001", "Las Meninas", "Óleo sobre lienzo",
        tipo=Pintura("óleo", "lienzo", "barroco"),
        pertenencia=ColeccionPermanente(date(1819, 1, 1), 0.0, Ubicacion.EXPOSICION),
        origen=origen_esp, artista=velazquez, anio_creacion=1656)

    # Una ESCULTURA que está EN PRÉSTAMO (otra combinación)
    venus = ObjetoArte(
        "002", "Venus de Milo", "Mármol",
        tipo=Escultura("mármol", 2.04, 900, "helenístico"),
        pertenencia=EnPrestamo(prado, date(2026, 1, 1), date(2026, 12, 31)),
        origen=Origen("Grecia", "griega", "Helenístico"))

    for obj in (meninas, venus):
        print(f"  {obj}")
        print(f"     ¿pintura? {obj.es_pintura()}  ¿en préstamo? {obj.esta_en_prestamo()}")

    # La clave de la ortogonalidad: una pintura PUEDE ser permanente o estar en
    # préstamo; los ejes se combinan, no se excluyen.
    assert meninas.es_pintura() and not meninas.esta_en_prestamo()
    assert (not venus.es_pintura()) and venus.esta_en_prestamo()

    expo = Exposicion("Maestros Clásicos", date(2026, 3, 1), date(2026, 9, 30))
    expo.exhibir(meninas)
    expo.exhibir(venus)
    print(f"{expo} exhibe {len(expo.objetos)} objetos")

    # nombre único de colección
    try:
        Coleccion("Museo del Prado", "museo", "x", "y", "z")
        assert False
    except ValueError as e:
        print(f"Restricción {{nombre único}} verificada: {e}")

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
