"""
Ejercicio 6 — Parques Nacionales
================================

Modelo UML implementado:

    Herencias: Especie <|-- EspecieVegetal / EspecieAnimal           {disjoint}
               EspecieAnimal <|-- Herbivora/Carnivora/Omnivora       {disjoint}
               Personal: roles Celador/Investigador/Guarda           {OVERLAPPING}
    Composiciones: Parque 1 *-- 1..* Area / Entrada / Alojamiento
    Asociaciones:  CA * -- * Parque (alberga)
                   Area 1 -- * Especie (reside)
                   EspecieAnimal * -- * Especie (se alimenta de)   [reflexiva trófica]
                   Celador * -- 1 Entrada    Guarda * -- 1 Area
                   Guarda 1 -- 1 Vehiculo (recorre)
    Clases asociación:
        IndividuosPorArea (Area, Especie): nro_individuos
        Estancia (Visitante, Alojamiento): habitacion, fecha_ini, fecha_fin
        Investigacion (Investigador, Proyecto, Especie)   [TERNARIA]

Decisiones de modelado relevantes:
- Personal con roles SOLAPABLES ("puede desempeñar varios cargos al mismo
  tiempo") -> NO herencia disjunta. Se modela con un Personal que agrega un
  conjunto de roles (composición de roles), permitiendo ser guarda E
  investigador a la vez.
- Tres clases asociación; `Investigacion` es ternaria
  (Investigador + Proyecto + Especie).
- "se alimenta de" = asociación reflexiva entre especies (cadena trófica).
"""

from __future__ import annotations
from abc import ABC
from datetime import date


# ----------------------------------------------------- Jerarquía Especie (disjoint)
class Especie(ABC):
    def __init__(self, nombre_cientifico: str, nombre_vulgar: str):
        self.nombre_cientifico = nombre_cientifico
        self.nombre_vulgar = nombre_vulgar

    def __repr__(self):
        return f"{type(self).__name__}({self.nombre_vulgar})"


class EspecieVegetal(Especie):
    def __init__(self, nc, nv, tiene_floracion: bool, periodo_floracion: str = ""):
        super().__init__(nc, nv)
        self.tiene_floracion = tiene_floracion
        self.periodo_floracion = periodo_floracion if tiene_floracion else ""


class EspecieAnimal(Especie):
    def __init__(self, nc, nv, periodo_celo: str):
        super().__init__(nc, nv)
        self.periodo_celo = periodo_celo
        self.se_alimenta_de: set[Especie] = set()  # reflexiva trófica

    def alimentarse_de(self, especie: Especie) -> None:
        self.se_alimenta_de.add(especie)


class Herbivora(EspecieAnimal): ...
class Carnivora(EspecieAnimal): ...
class Omnivora(EspecieAnimal): ...


# ----------------------------------------------------------- Personal (overlapping)
class Rol(ABC):
    """Rol que una persona puede desempeñar. Los roles son SOLAPABLES."""


class Celador(Rol):
    def __init__(self, entrada: "Entrada"):
        self.entrada = entrada          # destinado en 1 entrada
        self.visitas_registradas: list[tuple[str, date]] = []

    def registrar_visita(self, dni: str, fecha: date) -> None:
        self.visitas_registradas.append((dni, fecha))


class Guarda(Rol):
    def __init__(self, area: "Area", vehiculo: "Vehiculo"):
        self.area = area                # área asignada
        self.vehiculo = vehiculo        # recorre en 1 vehículo


class Investigador(Rol):
    def __init__(self, titulacion: str):
        self.titulacion = titulacion
        self.investigaciones: list["Investigacion"] = []


class Personal:
    """Una persona del parque. Puede tener VARIOS roles a la vez (overlapping)."""
    def __init__(self, dni, nombre, direccion, telefono, sueldo,
                 nro_seg_social, parque: "Parque"):
        self.dni = dni
        self.nombre = nombre
        self.direccion = direccion
        self.telefono = telefono
        self.sueldo = sueldo
        self.nro_seg_social = nro_seg_social
        self.parque = parque            # trabaja en 1 parque
        self.roles: list[Rol] = []      # 0..* roles SOLAPABLES

    def asumir_rol(self, rol: Rol) -> None:
        self.roles.append(rol)

    def es(self, tipo_rol: type) -> bool:
        return any(isinstance(r, tipo_rol) for r in self.roles)

    def rol(self, tipo_rol: type):
        return next((r for r in self.roles if isinstance(r, tipo_rol)), None)

    def __repr__(self):
        cargos = "+".join(type(r).__name__ for r in self.roles) or "sin rol"
        return f"Personal({self.nombre}: {cargos})"


# ------------------------------------------------------------ Estructura del parque
class Vehiculo:
    def __init__(self, tipo: str, matricula: str):
        self.tipo = tipo
        self.matricula = matricula

    def __repr__(self):
        return f"Vehiculo({self.tipo}, {self.matricula})"


class Entrada:
    def __init__(self, numero: int):
        self.numero = numero

    def __repr__(self):
        return f"Entrada#{self.numero}"


class Area:
    def __init__(self, nombre: str, km2: float):
        self.nombre = nombre
        self.km2 = km2
        self._residentes: dict[Especie, "IndividuosPorArea"] = {}

    def registrar_especie(self, especie: Especie, nro_individuos: int) -> "IndividuosPorArea":
        ipa = IndividuosPorArea(self, especie, nro_individuos)
        self._residentes[especie] = ipa
        return ipa

    @property
    def especies(self) -> list[Especie]:
        return list(self._residentes.keys())

    def individuos_de(self, especie: Especie) -> int:
        return self._residentes[especie].nro_individuos if especie in self._residentes else 0

    def __repr__(self):
        return f"Area({self.nombre})"


class Excursion:
    def __init__(self, codigo: str, dia: date, hora: str):
        self.codigo = codigo
        self.dia = dia
        self.hora = hora
        self.inscriptos: set["Visitante"] = set()

    def inscribir(self, visitante: "Visitante") -> None:
        self.inscriptos.add(visitante)

    def __repr__(self):
        return f"Excursion({self.codigo})"


class Alojamiento:
    def __init__(self, nombre: str, capacidad: int, categoria: str):
        self.nombre = nombre
        self.capacidad = capacidad
        self.categoria = categoria
        self.excursiones: list[Excursion] = []   # composición: organiza

    def organizar_excursion(self, codigo, dia, hora) -> Excursion:
        e = Excursion(codigo, dia, hora)
        self.excursiones.append(e)
        return e

    def __repr__(self):
        return f"Alojamiento({self.nombre})"


# ------------------------------------------------------- Clases asociación
class IndividuosPorArea:
    """Clase asociación (Area, Especie): el nº de individuos depende de ambas."""
    def __init__(self, area: Area, especie: Especie, nro_individuos: int):
        self.area = area
        self.especie = especie
        self.nro_individuos = nro_individuos


class Estancia:
    """Clase asociación (Visitante, Alojamiento): habitación y fechas."""
    def __init__(self, visitante: "Visitante", alojamiento: Alojamiento,
                 habitacion: str, fecha_ini: date, fecha_fin: date):
        self.visitante = visitante
        self.alojamiento = alojamiento
        self.habitacion = habitacion
        self.fecha_ini = fecha_ini
        self.fecha_fin = fecha_fin

    def __repr__(self):
        return f"Estancia({self.visitante.nombre}@{self.alojamiento.nombre}, hab {self.habitacion})"


class Proyecto:
    def __init__(self, nombre: str, presupuesto: float, ini: date, fin: date):
        self.nombre = nombre
        self.presupuesto = presupuesto
        self.fecha_ini = ini
        self.fecha_fin = fin

    def __repr__(self):
        return f"Proyecto({self.nombre})"


class Investigacion:
    """Clase asociación TERNARIA (Investigador, Proyecto, Especie)."""
    def __init__(self, investigador: Investigador, proyecto: Proyecto, especie: Especie):
        self.investigador = investigador
        self.proyecto = proyecto
        self.especie = especie
        investigador.investigaciones.append(self)

    def __repr__(self):
        return (f"Investigacion({self.investigador.titulacion} / "
                f"{self.proyecto.nombre} / {self.especie.nombre_vulgar})")


# ------------------------------------------------------------------ Visitante
class Visitante:
    def __init__(self, dni: str, nombre: str, direccion: str, profesion: str):
        self.dni = dni
        self.nombre = nombre
        self.direccion = direccion
        self.profesion = profesion
        self.estancias: list[Estancia] = []

    def hospedarse(self, aloj: Alojamiento, hab, ini, fin) -> Estancia:
        e = Estancia(self, aloj, hab, ini, fin)
        self.estancias.append(e)
        return e

    def __repr__(self):
        return f"Visitante({self.nombre})"


# ----------------------------------------------------------- ComunidadAutonoma / Parque
class ComunidadAutonoma:
    def __init__(self, nombre: str, organismo_responsable: str):
        self.nombre = nombre
        self.organismo_responsable = organismo_responsable
        self.parques: set["Parque"] = set()

    def albergar(self, parque: "Parque") -> None:
        self.parques.add(parque)
        parque.comunidades.add(self)

    def __repr__(self):
        return f"CA({self.nombre})"


class Parque:
    def __init__(self, nombre: str, fecha_declaracion: date):
        self.nombre = nombre
        self.fecha_declaracion = fecha_declaracion
        self.comunidades: set[ComunidadAutonoma] = set()  # * -- * (se extiende por varias)
        self.areas: list[Area] = []                        # composición
        self.entradas: list[Entrada] = []                  # composición
        self.alojamientos: list[Alojamiento] = []          # composición
        self.personal: list[Personal] = []

    def agregar_area(self, nombre, km2) -> Area:
        a = Area(nombre, km2); self.areas.append(a); return a

    def agregar_entrada(self) -> Entrada:
        e = Entrada(len(self.entradas) + 1); self.entradas.append(e); return e

    def agregar_alojamiento(self, nombre, cap, cat) -> Alojamiento:
        a = Alojamiento(nombre, cap, cat); self.alojamientos.append(a); return a

    def contratar(self, persona: Personal) -> None:
        self.personal.append(persona)

    def __repr__(self):
        return f"Parque({self.nombre})"


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 6: Parques Nacionales ==")

    ca = ComunidadAutonoma("Andalucía", "Consejería de Medio Ambiente")
    parque = Parque("Doñana", date(1969, 10, 14))
    ca.albergar(parque)

    area = parque.agregar_area("Marismas", 250.0)
    entrada = parque.agregar_entrada()
    aloj = parque.agregar_alojamiento("Hostal del Parque", 40, "3 estrellas")

    # Especies + clase asociación IndividuosPorArea
    lince = Carnivora("Lynx pardinus", "Lince ibérico", "invierno")
    conejo = Herbivora("Oryctolagus", "Conejo", "primavera")
    pino = EspecieVegetal("Pinus pinea", "Pino piñonero", True, "primavera")
    area.registrar_especie(lince, 80)
    area.registrar_especie(conejo, 5000)
    area.registrar_especie(pino, 1200)
    lince.alimentarse_de(conejo)  # cadena trófica (reflexiva)

    print(f"{area} alberga: {area.especies}")
    print(f"  Individuos de {conejo}: {area.individuos_de(conejo)}")
    print(f"  {lince} se alimenta de: {lince.se_alimenta_de}")

    # Personal con ROLES SOLAPABLES (overlapping)
    juan = Personal("111", "Juan", "Calle 1", "555-1", 2000, "SS-1", parque)
    veh = Vehiculo("4x4", "AB-123")
    juan.asumir_rol(Guarda(area, veh))
    juan.asumir_rol(Investigador("Dr. en Biología"))  # ¡guarda E investigador!
    parque.contratar(juan)
    print(f"{juan}  -> es guarda={juan.es(Guarda)}, es investigador={juan.es(Investigador)}")
    assert juan.es(Guarda) and juan.es(Investigador)

    # Investigación TERNARIA
    proyecto = Proyecto("Conservación del lince", 500_000, date(2024,1,1), date(2026,12,31))
    inv_rol = juan.rol(Investigador)
    Investigacion(inv_rol, proyecto, lince)
    Investigacion(inv_rol, proyecto, conejo)
    print(f"Investigaciones de {juan.nombre}: {inv_rol.investigaciones}")

    # Visitante + Estancia (clase asociación) + Excursión
    visitante = Visitante("999", "María", "Av. Sur", "Bióloga")
    visitante.hospedarse(aloj, "12", date(2026,7,1), date(2026,7,5))
    exc = aloj.organizar_excursion("EX-01", date(2026,7,2), "09:00")
    exc.inscribir(visitante)
    print(f"Estancia: {visitante.estancias[0]}")
    print(f"Inscriptos a {exc}: {exc.inscriptos}")

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
