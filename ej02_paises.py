"""
Ejercicio 2 — País / Provincias
===============================

Modelo UML implementado:

    Composiciones:        Pais 1 *-- 1..* Provincia
                          Provincia 1 *-- 1..* Ciudad
    Asociaciones capital: Pais 1 --> 1 Ciudad        (rol: capital)
                          Provincia 1 --> 1 Ciudad   (rol: capital)
    Asociaciones limite:  Pais * -- * Pais           (limita con)
                          Provincia * -- * Provincia (limita con){mismo pais}
                          Provincia * -- 0..* Pais   (limita con)
    Localizacion:         Pais * --> 1 Continente

Decisiones de modelado relevantes:
- La "capital" NO es un string: es una asociación con rol hacia un objeto Ciudad
  (que además debe pertenecer al país/provincia).
- "limita con" es el MISMO verbo con tres relaciones distintas (país-país,
  prov-prov, prov-país); las modelamos por separado y, donde corresponde,
  hacemos la relación simétrica.
- Entre Provincia y Ciudad hay DOS relaciones: composición ("tiene ciudades")
  y asociación ("una de ellas es la capital").
- {mismo país}: dos provincias solo pueden limitar si pertenecen al mismo país
  (restricción validada en runtime).
"""

from __future__ import annotations


class Continente:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.paises: list[Pais] = []  # navegabilidad inversa (opcional)

    def __repr__(self):
        return f"Continente({self.nombre})"


class Ciudad:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.provincia: Provincia | None = None  # la composición la fija Provincia

    def __repr__(self):
        return f"Ciudad({self.nombre})"


class Provincia:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.pais: Pais | None = None
        self.ciudades: list[Ciudad] = []           # composición 1..*
        self._capital: Ciudad | None = None        # asociación rol capital
        self.limita_provincias: set[Provincia] = set()
        self.limita_paises: set[Pais] = set()

    # --- composición tiene-ciudades ---
    def agregar_ciudad(self, nombre: str) -> Ciudad:
        c = Ciudad(nombre)
        c.provincia = self
        self.ciudades.append(c)
        return c

    # --- asociación capital ---
    @property
    def capital(self) -> Ciudad | None:
        return self._capital

    @capital.setter
    def capital(self, ciudad: Ciudad) -> None:
        if ciudad not in self.ciudades:
            raise ValueError("La capital debe ser una ciudad de la provincia")
        self._capital = ciudad

    # --- asociación reflexiva limita-con (simétrica) {mismo país} ---
    def limita_con_provincia(self, otra: Provincia) -> None:
        if self.pais is not otra.pais:
            raise ValueError("{restricción} dos provincias solo limitan si son del mismo país")
        self.limita_provincias.add(otra)
        otra.limita_provincias.add(self)  # simétrica

    def limita_con_pais(self, pais: Pais) -> None:
        self.limita_paises.add(pais)

    def __repr__(self):
        return f"Provincia({self.nombre})"


class Pais:
    def __init__(self, nombre: str, continente: Continente):
        self.nombre = nombre
        self.continente = continente              # asociación * --> 1
        continente.paises.append(self)
        self.provincias: list[Provincia] = []      # composición 1..*
        self._capital: Ciudad | None = None        # asociación rol capital
        self.limita_paises: set[Pais] = set()

    # --- composición tiene-provincias ---
    def agregar_provincia(self, nombre: str) -> Provincia:
        p = Provincia(nombre)
        p.pais = self
        self.provincias.append(p)
        return p

    @property
    def ciudades(self) -> list[Ciudad]:
        return [c for p in self.provincias for c in p.ciudades]

    # --- asociación capital (una ciudad del país) ---
    @property
    def capital(self) -> Ciudad | None:
        return self._capital

    @capital.setter
    def capital(self, ciudad: Ciudad) -> None:
        if ciudad not in self.ciudades:
            raise ValueError("La capital del país debe ser una ciudad del país")
        self._capital = ciudad

    # --- asociación reflexiva limita-con (simétrica) ---
    def limita_con(self, otro: Pais) -> None:
        self.limita_paises.add(otro)
        otro.limita_paises.add(self)  # simétrica

    def __repr__(self):
        return f"Pais({self.nombre})"


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 2: País / Provincias ==")

    america = Continente("América")
    europa = Continente("Europa")

    argentina = Pais("Argentina", america)
    chile = Pais("Chile", america)

    mendoza = argentina.agregar_provincia("Mendoza")
    sanjuan = argentina.agregar_provincia("San Juan")

    cdmza = mendoza.agregar_ciudad("Ciudad de Mendoza")
    mendoza.agregar_ciudad("San Rafael")
    cdsj = sanjuan.agregar_ciudad("San Juan Capital")

    # capitales (asociaciones, no strings)
    mendoza.capital = cdmza
    sanjuan.capital = cdsj
    argentina.capital = cdmza  # supongamos para la demo

    print(f"{argentina} se localiza en {argentina.continente}")
    print(f"Capital de {mendoza}: {mendoza.capital}")
    print(f"Ciudades del país: {argentina.ciudades}")

    # límites
    argentina.limita_con(chile)
    mendoza.limita_con_provincia(sanjuan)   # mismo país: OK
    mendoza.limita_con_pais(chile)          # provincia limita con país

    print(f"{argentina} limita con: {argentina.limita_paises}")
    print(f"{mendoza} limita con provincias: {mendoza.limita_provincias}")
    print(f"{mendoza} limita con países: {mendoza.limita_paises}")

    # validación {mismo país}
    mza_chile = chile.agregar_provincia("Valparaíso")
    try:
        mendoza.limita_con_provincia(mza_chile)
        assert False
    except ValueError as e:
        print(f"Restricción {{mismo país}} verificada: {e}")

    # validación capital debe pertenecer
    try:
        mendoza.capital = cdsj  # cdsj es de San Juan
        assert False
    except ValueError as e:
        print(f"Restricción capital verificada: {e}")

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
