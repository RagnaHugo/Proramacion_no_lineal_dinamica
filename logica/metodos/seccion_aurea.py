"""Método: búsqueda de la sección áurea (razón dorada).

Encuentra el mínimo o el máximo de f(x) dentro de un intervalo [a, b],
achicando el intervalo de a poco usando la razón áurea R = φ ≈ 0.618 hasta
que su ancho sea menor que el margen de error. En cada iteración:

    x1 = (1 - R)·(b - a) + a          x2 = R·(b - a) + a

    Minimizar:  f(x1) < f(x2) -> [a, x2]     f(x1) > f(x2) -> [x1, b]
    Maximizar:  f(x1) < f(x2) -> [x1, b]     f(x1) > f(x2) -> [a, x2]
"""

from dataclasses import dataclass, field

import sympy as sp

from logica.formula import renderizar_formula
from logica.graficador import graficar_funcion
from logica.parser import interpretar_funcion

MAXIMO_ITERACIONES_POR_DEFECTO = 100
RAZON_AUREA = (5 ** 0.5 - 1) / 2  # φ ≈ 0.618


def _tex(nombre):
    """Escapa un nombre de función/variable para insertarlo en LaTeX."""
    return nombre.replace("_", r"\_")


@dataclass
class IteracionAurea:
    """Una fila de la tabla de iteraciones: el intervalo con el que EMPIEZA
    la iteración y los dos puntos interiores que se compararon."""
    n: int                # número de la iteración (1, 2, 3, ...)
    a_str: str              # a al empezar la iteración (en la fila 1, el a ingresado)
    b_str: str              # b al empezar la iteración (en la fila 1, el b ingresado)
    x1_str: str               # primer punto interior (más cerca de a)
    x2_str: str               # segundo punto interior (más cerca de b)
    f_x1_str: str               # f(x1)
    f_x2_str: str               # f(x2)
    decision_str: str             # la comparación de f(x1) con f(x2) y el intervalo que se toma


@dataclass
class ResultadoSeccionAurea:
    """Cada campo es un paso del método, para que la interfaz lo pinte
    directamente sin tener que volver a calcular nada."""
    nombre: str                  # nombre de la función, ej. "f"
    variable: str                # variable usada, ej. "x"
    funcion_str: str             # texto: "f(x) = ..."
    tipo: str                    # "mínimo" o "máximo": qué se buscó
    a0_str: str                  # extremo izquierdo del intervalo inicial
    b0_str: str                  # extremo derecho del intervalo inicial
    tolerancia_str: str          # margen de error que ingresó el usuario
    iteraciones: list = field(default_factory=list)  # una IteracionAurea por cada repetición hecha
    x_optimo_str: str = ""       # punto donde se encontró el óptimo (centro del intervalo final)
    valor_optimo_str: str = ""   # f(x_optimo)
    convergio: bool = False      # True si el intervalo bajó de la tolerancia antes de agotar iteraciones
    x_min_grafica: float = 0.0   # ventana inicial de la gráfica (extremo izquierdo)
    x_max_grafica: float = 0.0   # ventana inicial de la gráfica (extremo derecho)
    redibujar: object = None     # función redibujar(x_min, x_max) -> imagen PNG base64 (para el zoom)
    funcion_img: str = ""        # "f(x) = ..." con tipografía matemática (ver logica/formula.py)


def _valor_numerico(f_lamb, x_valor):
    """Evalúa f_lamb(x_valor) y lo devuelve como float de Python."""
    return float(f_lamb(x_valor))


def resolver(funcion_txt, a, b, tolerancia=1e-4, buscar="min", max_iteraciones=MAXIMO_ITERACIONES_POR_DEFECTO):
    """
    Busca el mínimo (buscar="min") o el máximo (buscar="max") de f(x)
    dentro de [a, b] con el método de la sección áurea.

    Devuelve un ResultadoSeccionAurea con la tabla de iteraciones y el
    punto óptimo hallado.
    """
    if buscar not in ("min", "max"):
        raise ValueError('El parámetro "buscar" debe ser "min" o "max".')

    a, b = float(a), float(b)
    if not a < b:
        raise ValueError(f"El intervalo es inválido: a = {a} debe ser menor que b = {b}.")

    a0, b0 = a, b

    nombre, x, f = interpretar_funcion(funcion_txt)
    f_lamb = sp.lambdify(x, f, modules=["numpy"])

    def es_mejor(valor_1, valor_2):
        """True si el punto 1 es mejor candidato que el punto 2, según se
        esté buscando un mínimo o un máximo."""
        return valor_1 < valor_2 if buscar == "min" else valor_1 > valor_2

    iteraciones = []
    convergio = False

    for numero_iteracion in range(1, max_iteraciones + 1):
        # Paso 1: ubicar los dos puntos interiores con la razón áurea.
        x1 = (1 - RAZON_AUREA) * (b - a) + a
        x2 = RAZON_AUREA * (b - a) + a

        valor_x1 = _valor_numerico(f_lamb, x1)
        valor_x2 = _valor_numerico(f_lamb, x2)

        a_inicio, b_inicio = a, b

        if valor_x1 < valor_x2:
            comparacion = "<"
        elif valor_x1 > valor_x2:
            comparacion = ">"
        else:
            comparacion = "="

        # Paso 2: según cuál de los dos puntos es mejor, se toma [a, x2]
        # (se reemplaza b) o [x1, b] (se reemplaza a).
        if es_mejor(valor_x1, valor_x2):
            decision_str = f"f(x1) {comparacion} f(x2)  →  [a, x2] = [{a:.6f}, {x2:.6f}]"
            b = x2
        else:
            decision_str = f"f(x1) {comparacion} f(x2)  →  [x1, b] = [{x1:.6f}, {b:.6f}]"
            a = x1

        iteraciones.append(IteracionAurea(
            n=numero_iteracion,
            a_str=f"{a_inicio:.6f}",
            b_str=f"{b_inicio:.6f}",
            x1_str=f"{x1:.6f}",
            x2_str=f"{x2:.6f}",
            f_x1_str=f"{valor_x1:.6f}",
            f_x2_str=f"{valor_x2:.6f}",
            decision_str=decision_str,
        ))

        # Paso 3: repetir hasta que el intervalo sea más angosto que la
        # tolerancia (convergió), o hasta agotar el máximo de iteraciones.
        if (b - a) < tolerancia:
            convergio = True
            break

    x_optimo = (a + b) / 2
    valor_optimo = _valor_numerico(f_lamb, x_optimo)

    margen = (b0 - a0) * 0.05
    x_min, x_max = a0 - margen, b0 + margen
    etiqueta_optimo = f"({x_optimo:.2f}, {valor_optimo:.2f})"

    def redibujar(nuevo_x_min, nuevo_x_max):
        return graficar_funcion(
            f, x, nuevo_x_min, nuevo_x_max, [(x_optimo, valor_optimo)],
            etiquetas_puntos=[etiqueta_optimo],
        )

    nombre_tex = _tex(nombre)
    x_tex = sp.latex(x)

    return ResultadoSeccionAurea(
        nombre=nombre,
        variable=str(x),
        funcion_str=f"{nombre}({x}) = {f}",
        tipo="mínimo" if buscar == "min" else "máximo",
        a0_str=str(a0),
        b0_str=str(b0),
        tolerancia_str=str(tolerancia),
        iteraciones=iteraciones,
        x_optimo_str=f"{x_optimo:.6f}",
        valor_optimo_str=f"{valor_optimo:.6f}",
        convergio=convergio,
        x_min_grafica=x_min,
        x_max_grafica=x_max,
        redibujar=redibujar,
        funcion_img=renderizar_formula(f"{nombre_tex}({x_tex}) = {sp.latex(f)}"),
    )
