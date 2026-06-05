"""
Ejercicio 11 — Cosmética Natural
================================

Modelo UML implementado:

    Herencia: Representante <|-- Vendedor / Lider
        Lider agrega: fecha_promocion
        Representante (común): nombre, dirección, teléfono, fecha_nac,
                               cuit_cuil, fecha_incorporacion
    Relación dentro de la jerarquía: Lider 1 *-- 1..* Vendedor (coordina)
    Asociación: Representante 1 -- * Cliente (cartera; en la superclase)
    Clase asociación TERNARIA:
        Ticket (Representante, Producto, Cliente): fecha, precio
               cliente 0..1 (se completa en la venta final)
    Contexto temporal: Reunion{ fecha_ultima, fecha_proxima, porcentaje }
    Métodos DERIVADOS (POLIMÓRFICOS):
        Vendedor.calcular_comision() = % sobre sus ventas (desde fecha_ultima)
        Lider.calcular_comision()    = lo propio + % ventas de su equipo

Decisiones de modelado relevantes:
- "la misma información excepto la fecha de promoción" -> herencia.
- `calcular_comision()` es DERIVADO y POLIMÓRFICO: el Líder hace override y
  llama a super() para sumar lo propio + lo del equipo.
- `Ticket` es clase asociación ternaria; el Cliente entra DIFERIDO (0..1).
- Regla temporal: solo cuentan ventas posteriores a `Reunion.fecha_ultima`.
- El porcentaje es ÚNICO para toda la fuerza (vive en Reunion/empresa).
"""

from __future__ import annotations
from abc import ABC
from datetime import date


class Producto:
    def __init__(self, nombre: str, precio_venta_publico: float):
        self.nombre = nombre
        self.precio_venta_publico = precio_venta_publico

    def __repr__(self):
        return f"Producto({self.nombre})"


class Cliente:
    def __init__(self, nombre, direccion, telefono, fecha_nac, fecha_ingreso: date):
        self.nombre = nombre
        self.direccion = direccion
        self.telefono = telefono
        self.fecha_nac = fecha_nac
        self.fecha_ingreso = fecha_ingreso

    def __repr__(self):
        return f"Cliente({self.nombre})"


class Reunion:
    """Contexto temporal. Guarda la fecha de corte y el % único de la fuerza."""
    def __init__(self, fecha_ultima: date, fecha_proxima: date, porcentaje_comision: float):
        self.fecha_ultima = fecha_ultima
        self.fecha_proxima = fecha_proxima
        self.porcentaje_comision = porcentaje_comision   # fijo para toda la fuerza

    def __repr__(self):
        return f"Reunion(desde {self.fecha_ultima}, {self.porcentaje_comision:.0%})"


class Ticket:
    """Clase asociación TERNARIA (Representante, Producto, Cliente).
    El cliente entra DIFERIDO (0..1) en la venta final."""
    def __init__(self, representante: "Representante", producto: Producto,
                 fecha: date, precio: float):
        self.representante = representante
        self.producto = producto
        self.fecha = fecha
        self.precio = precio
        self.cliente: Cliente | None = None   # 0..1, se completa luego

    def completar_venta_final(self, cliente: Cliente) -> None:
        self.cliente = cliente

    def __repr__(self):
        c = self.cliente.nombre if self.cliente else "sin cliente"
        return f"Ticket({self.producto.nombre}, ${self.precio:g}, {self.fecha}, {c})"


# ---------------------------------------------------- Jerarquía Representante
class Representante(ABC):
    def __init__(self, nombre, direccion, telefono, fecha_nac, cuit_cuil,
                 fecha_incorporacion: date):
        self.nombre = nombre
        self.direccion = direccion
        self.telefono = telefono
        self.fecha_nac = fecha_nac
        self.cuit_cuil = cuit_cuil
        self.fecha_incorporacion = fecha_incorporacion
        self.cartera: list[Cliente] = []     # asociación en la superclase
        self.tickets: list[Ticket] = []      # ventas del representante

    def agregar_cliente(self, cliente: Cliente) -> None:
        self.cartera.append(cliente)

    def vender(self, producto: Producto, fecha: date) -> Ticket:
        t = Ticket(self, producto, fecha, producto.precio_venta_publico)
        self.tickets.append(t)
        return t

    def ventas_desde(self, fecha_corte: date) -> float:
        """Monto total de ventas propias posteriores a la fecha de corte."""
        return sum(t.precio for t in self.tickets if t.fecha >= fecha_corte)

    def calcular_comision(self, reunion: Reunion) -> float:
        """DERIVADO: % sobre las ventas propias desde la última reunión."""
        return reunion.porcentaje_comision * self.ventas_desde(reunion.fecha_ultima)

    def __repr__(self):
        return f"{type(self).__name__}({self.nombre})"


class Vendedor(Representante):
    """Comparte toda la info de Representante. No tiene fecha de promoción."""
    def __init__(self, *args, lider: "Lider | None" = None, **kwargs):
        super().__init__(*args, **kwargs)
        self.lider = lider


class Lider(Representante):
    """'La misma información excepto la fecha de promoción' -> agrega ese atributo.
    Coordina un equipo de vendedores (relación dentro de la jerarquía)."""
    def __init__(self, *args, fecha_promocion: date, **kwargs):
        super().__init__(*args, **kwargs)
        self.fecha_promocion = fecha_promocion
        self.equipo: list[Vendedor] = []     # 1..* coordinados

    def coordinar(self, vendedor: Vendedor) -> None:
        vendedor.lider = self
        self.equipo.append(vendedor)

    def calcular_comision(self, reunion: Reunion) -> float:
        """POLIMÓRFICO: lo propio (super) + % sobre las ventas de su equipo."""
        propia = super().calcular_comision(reunion)   # llama al comportamiento base
        equipo = reunion.porcentaje_comision * sum(
            v.ventas_desde(reunion.fecha_ultima) for v in self.equipo)
        return propia + equipo


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 11: Cosmética Natural ==")

    crema = Producto("Crema Hidratante", 1000)
    serum = Producto("Sérum Facial", 2000)

    reunion = Reunion(date(2026, 5, 1), date(2026, 6, 1), porcentaje_comision=0.10)

    lider = Lider("Laura", "Calle 1", "555", date(1985, 1, 1), "27-1",
                  date(2018, 3, 1), fecha_promocion=date(2020, 6, 1))
    vendedor = Vendedor("Vito", "Calle 2", "556", date(1995, 2, 2), "20-2",
                        date(2022, 9, 1))
    lider.coordinar(vendedor)
    print(f"{lider} coordina a {[v.nombre for v in lider.equipo]} (relación en la jerarquía)")

    # Ventas posteriores a la última reunión (1-may)
    t1 = vendedor.vender(crema, date(2026, 5, 10))   # cuenta
    t2 = vendedor.vender(serum, date(2026, 5, 15))   # cuenta
    vendedor.vender(crema, date(2026, 4, 20))        # NO cuenta (antes del corte)
    lider.vender(serum, date(2026, 5, 20))           # venta propia del líder

    # Ticket: completar el cliente en la "venta final" (diferido)
    cliente = Cliente("Mónica", "Av. Sur", "557", date(1990, 7, 7), date(2026, 1, 1))
    t1.completar_venta_final(cliente)
    print(f"Ticket completado: {t1}")
    print(f"Ticket sin cliente todavía: {t2}")

    # Comisión POLIMÓRFICA
    com_vendedor = vendedor.calcular_comision(reunion)
    com_lider = lider.calcular_comision(reunion)
    print(f"Ventas del vendedor desde {reunion.fecha_ultima}: "
          f"${vendedor.ventas_desde(reunion.fecha_ultima):g}")
    print(f"Comisión del vendedor (10% de sus ventas): ${com_vendedor:g}")
    print(f"Comisión del líder (lo propio + 10% del equipo): ${com_lider:g}")

    # Verificación: vendedor vendió 1000+2000=3000 desde el corte -> 300
    assert com_vendedor == 300
    # líder: propio 2000 -> 200, más equipo 3000 -> 300, total 500
    assert com_lider == 500
    print("Polimorfismo verificado: el líder suma su comisión y la de su equipo ✓")

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
