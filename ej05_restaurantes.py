"""
Ejercicio 5 — Restaurantes / Platos / Personas
===============================================

Modelo UML implementado:

    Clase asociación: PlatoServido (entre Restaurante y Plato)
    Estructura: Restaurante 1 *-- * Sucursal   (composición)
                Restaurante 1 -- 0..20 Plato    (ofrece) -> reificada en PlatoServido
    Asociaciones: Persona * -- * Restaurante      (frecuenta)
                  Persona * -- 0..* PlatoServido   (le gusta) [cero ambos lados]

Decisiones de modelado relevantes:
- EL concepto del ejercicio: a la persona NO le gusta un Plato, sino
  "cómo lo sirven en un restaurante" -> CLASE ASOCIACIÓN `PlatoServido`
  (combinación Restaurante + Plato). "Le gusta" relaciona Persona con
  PlatoServido, no con Plato.
- "no más de 20" -> multiplicidad explícita 0..20 (validada en runtime).
- Una sucursal no existe sin su restaurante -> composición.
"""

from __future__ import annotations

MAX_PLATOS = 20


class Sucursal:
    def __init__(self, direccion: str):
        self.direccion = direccion

    def __repr__(self):
        return f"Sucursal({self.direccion})"


class Plato:
    def __init__(self, nombre: str):
        self.nombre = nombre

    def __repr__(self):
        return f"Plato({self.nombre})"


class PlatoServido:
    """CLASE ASOCIACIÓN: reifica 'un plato servido en un restaurante'.
    El gusto/valoración cuelga de esta combinación, no del plato suelto."""
    def __init__(self, restaurante: Restaurante, plato: Plato):
        self.restaurante = restaurante
        self.plato = plato

    def __repr__(self):
        return f"PlatoServido({self.plato.nombre}@{self.restaurante.nombre})"


class Restaurante:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.sucursales: list[Sucursal] = []                 # composición *
        self._platos_servidos: dict[Plato, PlatoServido] = {}  # 0..20

    def agregar_sucursal(self, direccion: str) -> Sucursal:
        s = Sucursal(direccion)
        self.sucursales.append(s)
        return s

    def ofrecer(self, plato: Plato) -> PlatoServido:
        if plato in self._platos_servidos:
            return self._platos_servidos[plato]
        if len(self._platos_servidos) >= MAX_PLATOS:
            raise ValueError(f"Un restaurante ofrece como máximo {MAX_PLATOS} platos")
        ps = PlatoServido(self, plato)
        self._platos_servidos[plato] = ps
        return ps

    @property
    def platos_servidos(self) -> list[PlatoServido]:
        return list(self._platos_servidos.values())

    def __repr__(self):
        return f"Restaurante({self.nombre})"


class Persona:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.frecuenta: set[Restaurante] = set()        # * -- *
        self.gustos: set[PlatoServido] = set()          # * -- 0..* (le gusta)

    def frecuentar(self, restaurante: Restaurante) -> None:
        self.frecuenta.add(restaurante)

    def le_gusta(self, plato_servido: PlatoServido) -> None:
        """A la persona le gusta CÓMO se sirve un plato en un restaurante."""
        self.gustos.add(plato_servido)

    def __repr__(self):
        return f"Persona({self.nombre})"


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 5: Restaurantes / Platos / Personas ==")

    don_pepe = Restaurante("Don Pepe")
    don_pepe.agregar_sucursal("Centro")
    don_pepe.agregar_sucursal("Norte")
    la_parrilla = Restaurante("La Parrilla")

    milanesa = Plato("Milanesa")
    ravioles = Plato("Ravioles")

    # la misma milanesa servida en dos restaurantes son DOS PlatoServido distintos
    mila_pepe = don_pepe.ofrecer(milanesa)
    mila_parrilla = la_parrilla.ofrecer(milanesa)
    ravioles_pepe = don_pepe.ofrecer(ravioles)

    ana = Persona("Ana")
    ana.frecuentar(don_pepe)
    ana.frecuentar(la_parrilla)
    # A Ana le gusta la milanesa EN Don Pepe, pero no en La Parrilla:
    ana.le_gusta(mila_pepe)

    print(f"A {ana.nombre} le gusta: {ana.gustos}")
    print(f"¿Le gusta la milanesa en Don Pepe? {mila_pepe in ana.gustos}")
    print(f"¿Le gusta la milanesa en La Parrilla? {mila_parrilla in ana.gustos}")
    # demuestra que el gusto depende del par (plato, restaurante):
    assert mila_pepe in ana.gustos and mila_parrilla not in ana.gustos

    print(f"{don_pepe} sirve: {don_pepe.platos_servidos}")

    # multiplicidad 0..20
    try:
        for i in range(25):
            don_pepe.ofrecer(Plato(f"Plato{i}"))
        assert False
    except ValueError as e:
        print(f"Restricción 0..20 verificada: {e}")

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
