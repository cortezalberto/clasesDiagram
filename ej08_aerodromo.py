"""
Ejercicio 8 — Aeródromo
=======================

Modelo UML implementado:

    Herencia: Persona <|-- Mecanico / Piloto  {disjoint}
    Asociaciones: Avion * -- 1 TipoAvion (es de)
                  Avion * -- 1 Hangar (se guarda en)
                  Piloto * -- * TipoAvion (autorizado a volar)
                  Mecanico * -- * TipoAvion (puede mantener)
    Clases asociación:
        Propiedad (Avion, Persona): fecha_adquisicion       [UNA por par]
        Servicio  (Mecanico, Avion): fecha, horas, tipo_trabajo  [VARIAS por par]
                  {único: (avion, fecha, tipo_trabajo)}

Decisiones de modelado relevantes:
- TipoAvion es CLASE (no atributo): peso/capacidad son del MODELO, compartidos
  por todos los ejemplares (patrón tipo/instancia).
- Dos clases asociación con cardinalidad distinta por par:
  Propiedad = una por (avión, dueño); Servicio = varias por (mecánico, avión),
  con regla de UNICIDAD (avión, fecha, tipo_trabajo).
- Autorizaciones van contra TipoAvion, no contra Avion.
- Herencia DISJUNTA por defecto (el enunciado no habilita ser piloto y mecánico).
"""

from __future__ import annotations
from datetime import date


class TipoAvion:
    """CLASE: el modelo. capacidad y peso son compartidos por todos los ejemplares."""
    def __init__(self, nro_modelo: str, capacidad: int, peso: float):
        self.nro_modelo = nro_modelo
        self.capacidad = capacidad
        self.peso = peso

    def __repr__(self):
        return f"TipoAvion({self.nro_modelo})"


class Hangar:
    def __init__(self, numero: int, capacidad: int, ubicacion: str):
        self.numero = numero
        self.capacidad = capacidad
        self.ubicacion = ubicacion

    def __repr__(self):
        return f"Hangar#{self.numero}"


class Persona:
    def __init__(self, nss: str, nombre: str, direccion: str, telefono: str):
        self.nss = nss
        self.nombre = nombre
        self.direccion = direccion
        self.telefono = telefono

    def __repr__(self):
        return f"{type(self).__name__}({self.nombre})"


class Mecanico(Persona):
    def __init__(self, nss, nombre, direccion, telefono, salario: float, turno: str):
        super().__init__(nss, nombre, direccion, telefono)
        self.salario = salario
        self.turno = turno
        self.puede_mantener: set[TipoAvion] = set()  # * -- * TipoAvion

    def autorizar_mantenimiento(self, tipo: TipoAvion) -> None:
        self.puede_mantener.add(tipo)


class Piloto(Persona):
    def __init__(self, nss, nombre, direccion, telefono, nro_licencia: str, restricciones: str):
        super().__init__(nss, nombre, direccion, telefono)
        self.nro_licencia = nro_licencia
        self.restricciones = restricciones
        self.autorizado_a_volar: set[TipoAvion] = set()  # * -- * TipoAvion

    def autorizar_vuelo(self, tipo: TipoAvion) -> None:
        self.autorizado_a_volar.add(tipo)


# --------------------------------------------------------- Clases asociación
class Propiedad:
    """Clase asociación (Avion, Persona): UNA por par. fecha_adquisicion."""
    def __init__(self, avion: "Avion", propietario: Persona, fecha_adquisicion: date):
        self.avion = avion
        self.propietario = propietario
        self.fecha_adquisicion = fecha_adquisicion

    def __repr__(self):
        return f"Propiedad({self.avion.matricula}<-{self.propietario.nombre})"


class Servicio:
    """Clase asociación (Mecanico, Avion): VARIAS por par."""
    def __init__(self, mecanico: Mecanico, avion: "Avion",
                 fecha: date, horas: int, tipo_trabajo: str):
        self.mecanico = mecanico
        self.avion = avion
        self.fecha = fecha
        self.horas = horas
        self.tipo_trabajo = tipo_trabajo

    @property
    def clave_unicidad(self):
        return (self.avion.matricula, self.fecha, self.tipo_trabajo)

    def __repr__(self):
        return f"Servicio({self.avion.matricula}, {self.fecha}, {self.tipo_trabajo})"


class Avion:
    def __init__(self, matricula: str, tipo: TipoAvion, hangar: Hangar):
        self.matricula = matricula
        self.tipo = tipo          # * -- 1
        self.hangar = hangar      # * -- 1
        self.propiedades: list[Propiedad] = []  # propietarios (con fecha)
        self.servicios: list[Servicio] = []

    # --- Propiedad: una por (avión, propietario) ---
    def registrar_propietario(self, persona: Persona, fecha: date) -> Propiedad:
        if any(p.propietario is persona for p in self.propiedades):
            raise ValueError("Ya existe una Propiedad para ese par avión-propietario")
        prop = Propiedad(self, persona, fecha)
        self.propiedades.append(prop)
        return prop

    @property
    def propietarios(self) -> list[Persona]:
        return [p.propietario for p in self.propiedades]

    # --- Servicio: varias por par, con UNICIDAD (avión, fecha, tipo_trabajo) ---
    def registrar_servicio(self, mecanico: Mecanico, fecha: date,
                           horas: int, tipo_trabajo: str) -> Servicio:
        if mecanico.puede_mantener and self.tipo not in mecanico.puede_mantener:
            raise ValueError(f"{mecanico.nombre} no está autorizado a mantener {self.tipo}")
        nuevo = Servicio(mecanico, self, fecha, horas, tipo_trabajo)
        if any(s.clave_unicidad == nuevo.clave_unicidad for s in self.servicios):
            raise ValueError("{único: (avión, fecha, tipo_trabajo)} servicio duplicado")
        self.servicios.append(nuevo)
        return nuevo

    def __repr__(self):
        return f"Avion({self.matricula})"


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 8: Aeródromo ==")

    b737 = TipoAvion("B737", 180, 41000)
    a320 = TipoAvion("A320", 170, 42000)
    h1 = Hangar(1, 5, "Norte")

    avion = Avion("LV-ABC", b737, h1)
    print(f"{avion} es de {avion.tipo} (peso del modelo: {avion.tipo.peso} kg)")

    # Propiedad: dos dueños, cada uno con su fecha
    juan = Piloto("p1", "Juan", "Calle 1", "555", "LIC-1", "ninguna")
    sa = Persona("e1", "AeroSA", "Av. 9", "556")
    avion.registrar_propietario(sa, date(2020, 1, 15))
    avion.registrar_propietario(juan, date(2024, 6, 1))
    print(f"Propietarios: {avion.propietarios}")
    print(f"Propiedades: {avion.propiedades}")

    # autorizaciones por TIPO, no por avión
    juan.autorizar_vuelo(b737)
    print(f"{juan.nombre} autorizado a volar: {juan.autorizado_a_volar}")

    # Servicio: varias por par mecánico-avión
    meca = Mecanico("m1", "Pedro", "Calle 2", "557", 3000, "mañana")
    meca.autorizar_mantenimiento(b737)
    avion.registrar_servicio(meca, date(2026, 3, 1), 4, "motor")
    avion.registrar_servicio(meca, date(2026, 6, 1), 2, "motor")  # otra fecha: OK
    avion.registrar_servicio(meca, date(2026, 3, 1), 1, "tren")   # mismo día, otro trabajo: OK
    print(f"Servicios del avión: {avion.servicios}")

    # UNICIDAD: mismo avión/fecha/tipo_trabajo -> error
    try:
        avion.registrar_servicio(meca, date(2026, 3, 1), 5, "motor")
        assert False
    except ValueError as e:
        print(f"Restricción de unicidad verificada: {e}")

    # mecánico no autorizado al tipo
    avion2 = Avion("LV-XYZ", a320, h1)
    try:
        avion2.registrar_servicio(meca, date(2026, 4, 1), 3, "motor")
        assert False
    except ValueError as e:
        print(f"Autorización por tipo verificada: {e}")

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
