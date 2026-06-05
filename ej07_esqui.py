"""
Ejercicio 7 — Campeonato de esquí
=================================

Modelo UML implementado:

    Herencias: Prueba <|-- PruebaIndividual / PruebaEquipo
               Participante <|-- Esquiador / Equipo   (superclase deducida)
    Composiciones/agregaciones:
        Campeonato 1 *-- 1..* Prueba     Estacion 1 *-- 1..* Pista
        Equipo 1 *-- 1..* Esquiador      Pista 1 o-- * Pista (subpistas)
    Asociaciones:
        Esquiador * -- 1 Federacion (obligatoria)
        Federacion 1..* -- * Estacion (administra)
        Prueba * -- 1 Estacion        Prueba * -- * Pista {misma estacion}
        Prueba --> 0..1 Participante (rol: vencedor)
    Restricción: {Esquiador SIEMPRE individual O SIEMPRE en equipo} (XOR)
    Clase asociación: Inscripcion (Participante, Prueba): dorsal, fechas, tiempo, posicion
    Derivados: Esquiador./edad   Equipo./cantidad

Decisiones de modelado relevantes:
- {XOR}: un esquiador o compite SIEMPRE individual o SIEMPRE en equipo. Se
  valida en runtime al inscribir.
- `Participante` es una superclase DEDUCIDA (esquiador y equipo se inscriben
  igual). `Inscripcion` es la clase asociación con el dorsal/código.
- `edad` (de fecha_nac) y `cantidad` (count de esquiadores) son DERIVADOS.
- "el vencedor" es un Participante (asociación con rol), no un string.
"""

from __future__ import annotations
from abc import ABC
from datetime import date


# ----------------------------------------------------------------- Federación
class Federacion:
    def __init__(self, nombre: str, nro_federados: int):
        self.nombre = nombre
        self.nro_federados = nro_federados
        self.estaciones: set["Estacion"] = set()   # administra (1..* -- *)

    def administrar(self, estacion: "Estacion") -> None:
        self.estaciones.add(estacion)
        estacion.administradores.add(self)

    def __repr__(self):
        return f"Federacion({self.nombre})"


class Estacion:
    def __init__(self, codigo: str, nombre: str):
        self.codigo = codigo
        self.nombre = nombre
        self.pistas: list["Pista"] = []           # composición 1..*
        self.administradores: set[Federacion] = set()

    def agregar_pista(self, numero: int, longitud_km: float, dificultad: str) -> "Pista":
        p = Pista(self, numero, longitud_km, dificultad)
        self.pistas.append(p)
        return p

    def __repr__(self):
        return f"Estacion({self.nombre})"


class Pista:
    def __init__(self, estacion: Estacion, numero: int, longitud_km: float, dificultad: str):
        self.estacion = estacion
        self.numero = numero
        self.longitud_km = longitud_km
        self.dificultad = dificultad
        self.subpistas: list[Pista] = []   # agregación recursiva o-- *

    def agregar_subpista(self, pista: "Pista") -> None:
        self.subpistas.append(pista)

    def __repr__(self):
        return f"Pista({self.estacion.codigo}-{self.numero})"


# ------------------------------------------------- Jerarquía Participante (deducida)
class Participante(ABC):
    def __init__(self, codigo: str):
        self.codigo = codigo

    def __repr__(self):
        return f"{type(self).__name__}({self.codigo})"


class Esquiador(Participante):
    def __init__(self, dni: str, nombre: str, fecha_nac: date, federacion: Federacion):
        super().__init__(codigo=dni)
        self.dni = dni
        self.nombre = nombre
        self.fecha_nac = fecha_nac
        self.federacion = federacion        # obligatoria (* -- 1)
        self.equipo: Equipo | None = None   # si juega en equipo
        # marca de modalidad para validar el XOR: None / 'individual' / 'equipo'
        self._modalidad: str | None = None

    @property
    def edad(self) -> int:
        """DERIVADO: de la fecha de nacimiento."""
        hoy = date.today()
        return hoy.year - self.fecha_nac.year - (
            (hoy.month, hoy.day) < (self.fecha_nac.month, self.fecha_nac.day))

    def fijar_modalidad(self, modalidad: str) -> None:
        """{XOR} un esquiador no puede alternar individual/equipo."""
        if self._modalidad is not None and self._modalidad != modalidad:
            raise ValueError(
                f"{{XOR}} {self.nombre} ya compite '{self._modalidad}', no puede '{modalidad}'")
        self._modalidad = modalidad


class Equipo(Participante):
    def __init__(self, codigo: str, entrenador: str):
        super().__init__(codigo)
        self.entrenador = entrenador
        self.esquiadores: list[Esquiador] = []   # composición 1..*

    def agregar_esquiador(self, esq: Esquiador) -> None:
        esq.fijar_modalidad("equipo")   # XOR
        esq.equipo = self
        self.esquiadores.append(esq)

    @property
    def cantidad(self) -> int:
        """DERIVADO: cuántos son."""
        return len(self.esquiadores)


# ---------------------------------------------------- Jerarquía Prueba
class Prueba(ABC):
    def __init__(self, nombre: str, tipo: str, estacion: Estacion):
        self.nombre = nombre
        self.tipo = tipo
        self.estacion = estacion              # se realiza en 1 estación
        self.pistas: list[Pista] = []         # usa * {misma estación}
        self.fechas_previstas: list[date] = []
        self._inscripciones: list[Inscripcion] = []
        self._vencedor: Participante | None = None  # rol vencedor (0..1)
        self.tiempo_vencedor: float | None = None

    def usar_pista(self, pista: Pista) -> None:
        if pista.estacion is not self.estacion:
            raise ValueError("{las pistas de una prueba deben ser de su misma estación}")
        self.pistas.append(pista)

    def inscribir(self, participante: Participante, dorsal: int) -> "Inscripcion":
        self._validar_participante(participante)
        insc = Inscripcion(participante, self, dorsal)
        self._inscripciones.append(insc)
        return insc

    def _validar_participante(self, participante: Participante) -> None:
        raise NotImplementedError

    @property
    def vencedor(self) -> Participante | None:
        return self._vencedor

    def registrar_vencedor(self, p: Participante, tiempo: float) -> None:
        if p not in [i.participante for i in self._inscripciones]:
            raise ValueError("El vencedor debe estar inscripto en la prueba")
        self._vencedor = p
        self.tiempo_vencedor = tiempo

    @property
    def inscripciones(self) -> list["Inscripcion"]:
        return list(self._inscripciones)

    def __repr__(self):
        return f"{type(self).__name__}({self.nombre})"


class PruebaIndividual(Prueba):
    def _validar_participante(self, participante: Participante) -> None:
        if not isinstance(participante, Esquiador):
            raise ValueError("Una prueba individual solo admite Esquiadores")
        participante.fijar_modalidad("individual")  # XOR


class PruebaEquipo(Prueba):
    def _validar_participante(self, participante: Participante) -> None:
        if not isinstance(participante, Equipo):
            raise ValueError("Una prueba por equipos solo admite Equipos")


# ------------------------------------------------------------ Clase asociación
class Inscripcion:
    """Clase asociación (Participante, Prueba). Código = nombre prueba + dorsal."""
    def __init__(self, participante: Participante, prueba: Prueba, dorsal: int):
        self.participante = participante
        self.prueba = prueba
        self.dorsal = dorsal
        self.fechas: list[date] = []
        self.tiempo: float | None = None
        self.posicion: int | None = None

    @property
    def codigo(self) -> str:
        """DERIVADO: nombre de la prueba + dorsal."""
        return f"{self.prueba.nombre}-{self.dorsal}"

    def registrar_resultado(self, tiempo: float, posicion: int, fechas: list[date]):
        self.tiempo = tiempo
        self.posicion = posicion
        self.fechas = fechas

    def __repr__(self):
        return f"Inscripcion({self.codigo})"


class Campeonato:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.pruebas: list[Prueba] = []   # composición 1..*

    def agregar_prueba(self, prueba: Prueba) -> Prueba:
        self.pruebas.append(prueba)
        return prueba


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 7: Campeonato de esquí ==")

    fed = Federacion("FASKI", 1200)
    est = Estacion("EST1", "Las Leñas")
    fed.administrar(est)
    p1 = est.agregar_pista(1, 3.5, "negra")
    p2 = est.agregar_pista(2, 1.2, "roja")

    camp = Campeonato("Mundial 2026")
    slalom = camp.agregar_prueba(PruebaIndividual("Slalom", "slalom", est))
    relevo = camp.agregar_prueba(PruebaEquipo("Relevo", "fondo", est))
    slalom.usar_pista(p1)

    ana = Esquiador("1", "Ana", date(2000, 5, 10), fed)
    luis = Esquiador("2", "Luis", date(1998, 3, 2), fed)
    print(f"Edad de Ana (derivada): {ana.edad}")

    # Ana compite individual
    insc = slalom.inscribir(ana, dorsal=7)
    insc.registrar_resultado(tiempo=58.3, posicion=1, fechas=[date(2026,8,1)])
    print(f"Código de inscripción (derivado): {insc.codigo}")
    slalom.registrar_vencedor(ana, 58.3)
    print(f"Vencedor de {slalom}: {slalom.vencedor} (es un Participante, no string)")

    # Luis en equipo
    equipo = Equipo("EQ1", "Coach Pérez")
    equipo.agregar_esquiador(luis)
    relevo.inscribir(equipo, dorsal=3)
    print(f"Equipo {equipo.codigo} tiene {equipo.cantidad} esquiadores (derivado)")

    # {XOR}: Luis ya está en equipo; intentar inscribirlo individual debe fallar
    try:
        slalom.inscribir(luis, dorsal=9)
        assert False
    except ValueError as e:
        print(f"Restricción {{XOR}} verificada: {e}")

    # {misma estación}: usar una pista de otra estación debe fallar
    est2 = Estacion("EST2", "Chapelco")
    p_otra = est2.agregar_pista(1, 2.0, "azul")
    try:
        slalom.usar_pista(p_otra)
        assert False
    except ValueError as e:
        print(f"Restricción {{misma estación}} verificada: {e}")

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
