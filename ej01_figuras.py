"""
Ejercicio 1 — Figuras geométricas
=================================

Modelo UML implementado:

    Herencias:
        Figura      <|-- Poligono
        Figura      <|-- Elipse
        Poligono    <|-- Triangulo
        Poligono    <|-- Cuadrilatero
        Cuadrilatero<|-- Rectangulo
        Rectangulo  <|-- Cuadrado
        Elipse      <|-- Circulo

    Todo-parte:
        Figura   o-- 0..* Figura   (agregacion reflexiva: "compuesta por")
        Poligono *-- 3..* Lado     (composicion)
        Lado     *-- 2    Punto    (composicion)

    Atributos: Punto{ x, y }   Poligono{ /nroLados }

Decisiones de modelado relevantes:
- "número de lados" NO es atributo almacenado: es derivado del conteo de lados
  (propiedad `nro_lados`).
- Figura compuesta de figuras = AGREGACION (las partes sobreviven al todo):
  por eso `agregar_componente` solo guarda una referencia; no las "posee".
- Polígono compuesto de Lados y Lado de 2 Puntos = COMPOSICION: las partes se
  crean dentro del todo y dependen de él.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from math import pi, hypot


# ---------------------------------------------------------------- Punto / Lado
class Punto:
    """Atributos simples x, y. Es clase porque participa en la composición con Lado."""
    def __init__(self, x: float, y: float):
        self.x = float(x)
        self.y = float(y)

    def distancia(self, otro: "Punto") -> float:
        return hypot(self.x - otro.x, self.y - otro.y)

    def __repr__(self):
        return f"({self.x:g}, {self.y:g})"


class Lado:
    """Composición: un Lado se define por EXACTAMENTE 2 Puntos (multiplicidad fija)."""
    def __init__(self, p1: Punto, p2: Punto):
        # composición real: el lado posee sus dos puntos
        self.puntos: tuple[Punto, Punto] = (p1, p2)

    @property
    def longitud(self) -> float:
        return self.puntos[0].distancia(self.puntos[1])

    def __repr__(self):
        return f"Lado{self.puntos[0]}->{self.puntos[1]}"


# ----------------------------------------------------------------------- Figura
class Figura(ABC):
    """Raíz de la jerarquía. Agregación reflexiva: una figura puede estar
    compuesta por otras figuras básicas (0..*), que existen por sí solas."""
    def __init__(self):
        self._componentes: list[Figura] = []  # agregación (0..*)

    def agregar_componente(self, fig: "Figura") -> None:
        # AGREGACION: guardamos la referencia, no la "creamos" ni la destruimos.
        self._componentes.append(fig)

    @property
    def componentes(self) -> list["Figura"]:
        return list(self._componentes)

    @abstractmethod
    def dibujar(self) -> str: ...

    @abstractmethod
    def area(self) -> float: ...


# ----------------------------------------------------------------- Rama Elipse
class Elipse(Figura):
    def __init__(self, semieje_a: float, semieje_b: float):
        super().__init__()
        self.a = float(semieje_a)
        self.b = float(semieje_b)

    def area(self) -> float:
        return pi * self.a * self.b

    def dibujar(self) -> str:
        return f"Elipse(a={self.a:g}, b={self.b:g})"


class Circulo(Elipse):
    """Un círculo ES una elipse con a == b == radio."""
    def __init__(self, radio: float):
        super().__init__(radio, radio)
        self.radio = float(radio)

    def dibujar(self) -> str:
        return f"Circulo(r={self.radio:g})"


# ---------------------------------------------------------------- Rama Polígono
class Poligono(Figura):
    """Composición con 3..* Lados. `nro_lados` es DERIVADO (no se almacena)."""
    def __init__(self, vertices: list[Punto]):
        super().__init__()
        if len(vertices) < 3:
            raise ValueError("Un polígono requiere al menos 3 vértices (3..* lados)")
        # COMPOSICION: el polígono construye y posee sus lados.
        self.lados: list[Lado] = [
            Lado(vertices[i], vertices[(i + 1) % len(vertices)])
            for i in range(len(vertices))
        ]
        self._vertices = list(vertices)

    @property
    def nro_lados(self) -> int:
        """Atributo DERIVADO: /nroLados = cantidad de lados."""
        return len(self.lados)

    def perimetro(self) -> float:
        return sum(l.longitud for l in self.lados)

    def area(self) -> float:
        # Fórmula del área de Gauss (shoelace) sobre los vértices.
        v = self._vertices
        s = sum(v[i].x * v[(i + 1) % len(v)].y - v[(i + 1) % len(v)].x * v[i].y
                for i in range(len(v)))
        return abs(s) / 2

    def dibujar(self) -> str:
        return f"{type(self).__name__}({self.nro_lados} lados)"


class Triangulo(Poligono):
    def __init__(self, a: Punto, b: Punto, c: Punto):
        super().__init__([a, b, c])


class Cuadrilatero(Poligono):
    def __init__(self, a: Punto, b: Punto, c: Punto, d: Punto):
        super().__init__([a, b, c, d])


class Rectangulo(Cuadrilatero):
    """Un rectángulo ES un cuadrilátero. Lo construimos desde origen + base/altura."""
    def __init__(self, origen: Punto, base: float, altura: float):
        a = origen
        b = Punto(origen.x + base, origen.y)
        c = Punto(origen.x + base, origen.y + altura)
        d = Punto(origen.x, origen.y + altura)
        super().__init__(a, b, c, d)
        self.base = float(base)
        self.altura = float(altura)


class Cuadrado(Rectangulo):
    """Un cuadrado ES un rectángulo con base == altura == lado."""
    def __init__(self, origen: Punto, lado: float):
        super().__init__(origen, lado, lado)
        self.lado = float(lado)


# ----------------------------------------------------------------------- Demo
def demo() -> None:
    print("== Ejercicio 1: Figuras geométricas ==")

    cuadrado = Cuadrado(Punto(0, 0), 4)
    print(f"{cuadrado.dibujar()}  lados={cuadrado.nro_lados}  "
          f"area={cuadrado.area():g}  perimetro={cuadrado.perimetro():g}")
    # jerarquía: Cuadrado -> Rectangulo -> Cuadrilatero -> Poligono -> Figura
    assert isinstance(cuadrado, Rectangulo)
    assert isinstance(cuadrado, Cuadrilatero)
    assert isinstance(cuadrado, Poligono)
    assert isinstance(cuadrado, Figura)

    circulo = Circulo(2)
    print(f"{circulo.dibujar()}  area={circulo.area():.4f}")
    assert isinstance(circulo, Elipse)  # un círculo es una elipse

    triangulo = Triangulo(Punto(0, 0), Punto(4, 0), Punto(0, 3))
    print(f"{triangulo.dibujar()}  lados={triangulo.nro_lados}  area={triangulo.area():g}")

    # Agregación reflexiva: una figura compuesta por otras figuras.
    compuesta = Triangulo(Punto(0, 0), Punto(10, 0), Punto(5, 8))
    compuesta.agregar_componente(cuadrado)
    compuesta.agregar_componente(circulo)
    print(f"Figura compuesta por {len(compuesta.componentes)} sub-figuras: "
          f"{[c.dibujar() for c in compuesta.componentes]}")
    # las partes sobreviven sin el todo (agregación): cuadrado sigue existiendo
    assert cuadrado.area() == 16

    print("OK ✓\n")


if __name__ == "__main__":
    demo()
