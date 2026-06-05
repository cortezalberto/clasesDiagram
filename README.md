# Soluciones en Python — Práctica Integradora de Diagramas de Clases

Implementación de los **11 ejercicios** del documento *Casos resueltos: del texto al
diagrama*. Cada archivo traduce el modelo UML del caso a Python, respetando las
decisiones de modelado del tutorial (herencia, composición vs. agregación, clases
asociación, restricciones {XOR}/unicidad, generalización ortogonal, atributos
derivados y métodos polimórficos).

## Cómo ejecutar

```bash
python3 run_all.py          # corre las 11 demos en orden
python3 ej05_restaurantes.py  # corre un ejercicio puntual
```

Cada archivo tiene una función `demo()` con casos de prueba y `assert` que verifican
las reglas del modelo (incluidas las restricciones). Si todo está bien, imprime `OK ✓`.

Requisitos: Python 3.10+ (usa `X | None` y `match`-style typing). Sin dependencias externas.

## Archivos

| Ejercicio | Archivo | Concepto destacado |
|-----------|---------|--------------------|
| 1  | `ej01_figuras.py`      | Herencia profunda + agregación reflexiva + composición; atributo derivado `/nroLados` |
| 2  | `ej02_paises.py`       | Asociación con rol (capital ≠ string); verbo con 3 relaciones; restricción {mismo país} |
| 3  | `ej03_gasto_publico.py`| Condición vs. subclase; multiplicidad fija (5 impuestos); métodos derivados |
| 4  | `ej04_cooperativa.py`  | Herencia real vs. clasificación derivada; regla de historial |
| 5  | `ej05_restaurantes.py` | **Clase asociación** `PlatoServido` (gusto depende del par plato+restaurante) |
| 6  | `ej06_parques.py`      | Herencia **overlapping** (roles solapables) + clase asociación **ternaria** |
| 7  | `ej07_esqui.py`        | Restricción **{XOR}** + superclase deducida + clase asociación + derivados |
| 8  | `ej08_aerodromo.py`    | Dos clases asociación (una/varias por par) + regla de **unicidad** + tipo/instancia |
| 9  | `ej09_museo.py`        | **Generalización ortogonal** (dos ejes que se combinan, no 5 subclases planas) |
| 10 | `ej10_olimpiadas.py`   | Composición vs. herencia (misma raíz verbal); derivados `/nroComplejos`, `/nroComisarios` |
| 11 | `ej11_cosmetica.py`    | Herencia "misma info excepto"; clase asociación ternaria; **comisión polimórfica**; regla temporal |

## Cómo se mapea cada construcción UML a Python

Estas son las convenciones usadas de forma consistente en todos los archivos.

- **Herencia / generalización** → subclases de Python. Los atributos comunes viven en
  la superclase; los específicos, en cada subclase. Ej.: `Cuadrado(Rectangulo)` (Ej. 1),
  `Lider(Representante)` (Ej. 11).

- **Composición** (la parte no existe sin el todo) → el todo *crea y posee* las partes en
  una lista interna. Ej.: `Poligono` construye sus `Lado` (Ej. 1); `Sede` crea sus
  `Complejo` (Ej. 10).

- **Agregación** (la parte sobrevive al todo) → el todo guarda solo *referencias* a
  objetos que existen por su cuenta. Ej.: `Figura.agregar_componente` (Ej. 1).

- **Asociación con rol** → un atributo que apunta a un objeto de otra clase, no un string.
  Ej.: `Provincia.capital` es una `Ciudad` (Ej. 2); `Prueba.vencedor` es un `Participante`
  (Ej. 7); el préstamo apunta a una `Coleccion` (Ej. 9).

- **Clase asociación** → una clase propia que referencia a las entidades que vincula y
  guarda los atributos que dependen de esa combinación. Ej.: `PlatoServido` (Ej. 5),
  `Propiedad`/`Servicio` (Ej. 8), `Inscripcion` (Ej. 7), `Ticket` (Ej. 11),
  `IndividuosPorArea`/`Estancia`/`Investigacion` (Ej. 6).

- **Multiplicidad** → se valida en runtime cuando es relevante (máx. 20 platos en Ej. 5;
  exactamente 5 impuestos en Ej. 3; obligatoriedad de federación en Ej. 7).

- **Restricciones** ({XOR}, unicidad, {mismo país}) → validaciones que lanzan
  `ValueError`. Ej.: el {XOR} de modalidad del esquiador (Ej. 7); la clave única
  `(avión, fecha, trabajo)` (Ej. 8).

- **Atributo / método derivado** → `@property` o método que *calcula* el valor, nunca lo
  almacena. Ej.: `Poligono.nro_lados` (Ej. 1), `Esquiador.edad` (Ej. 7),
  `Sede.nro_complejos` (Ej. 10), `Ciudad.total_recaudado` (Ej. 3).

- **Polimorfismo** → override que llama a `super()` y amplía. Ej.:
  `Lider.calcular_comision` suma su comisión más la de su equipo (Ej. 11).

- **Generalización ortogonal** (Ej. 9) → en vez de cinco subclases planas (que sugerirían
  exclusión mutua), se modela con **composición de dos discriminadores** (`tipo` y
  `pertenencia`), cada uno con su jerarquía, de modo que un objeto sea de una subclase de
  cada eje a la vez (p. ej. una Pintura que está EnPrestamo).

## Nota sobre alcance

El objetivo es reflejar fielmente la **estructura del modelo conceptual** y sus
**reglas**, no construir una aplicación completa con persistencia o interfaz. Por eso cada
ejercicio incluye una demo ejecutable que ejercita las relaciones y comprueba las
restricciones; eso es lo que permite "ver" el modelo en funcionamiento.
