"""Método: Newton-Raphson para hallar una raíz de f(x) = 0.

Dado un punto inicial x0 y un margen de error, se repite:

    x_siguiente = x_actual - f(x_actual) / f'(x_actual)

hasta que la diferencia entre dos puntos consecutivos sea menor que el
margen de error (ya convergió; es el criterio de parada principal), o hasta
agotar el número máximo de iteraciones, 100 (no convergió).
"""

from dataclasses import dataclass, field

import sympy as sp

from logica.formula import renderizar_formula
from logica.graficador import graficar_funcion, rango_visible
from logica.parser import interpretar_funcion

MAXIMO_ITERACIONES_POR_DEFECTO = 100


def _tex(nombre):
    """Escapa un nombre de función/variable para insertarlo en LaTeX."""
    return nombre.replace("_", r"\_")


@dataclass
class IteracionNewton:
    """Una fila de la tabla de iteraciones (una repetición de la fórmula)."""
    n: int               # número de la iteración (1, 2, 3, ...)
    x_str: str            # x_n: punto de partida de esta iteración
    fx_str: str            # f(x_n): valor de la función en ese punto
    fpx_str: str            # f'(x_n): valor de la derivada en ese punto
    x_siguiente_str: str      # x_(n+1) = x_n - f(x_n) / f'(x_n)
    error_str: str            # |x_(n+1) - x_n|: qué tanto cambió respecto a la anterior


@dataclass
class ResultadoNewtonRaphson:
    """Cada campo es un paso del método, para que la interfaz lo pinte
    directamente sin tener que volver a calcular nada."""
    nombre: str                   # nombre de la función, ej. "f"
    variable: str                 # variable usada, ej. "x"
    funcion_str: str              # texto: "f(x) = ..."
    derivada_str: str             # texto: "f'(x) = ..."
    x0_str: str                   # punto inicial que ingresó el usuario
    tolerancia_str: str           # margen de error que ingresó el usuario
    iteraciones: list = field(default_factory=list)  # una IteracionNewton por cada repetición hecha
    raiz_str: str = ""            # último x obtenido: la raíz encontrada (o el más cercano)
    convergio: bool = False       # True si el error bajó de la tolerancia antes de agotar iteraciones
    x_min_grafica: float = 0.0    # ventana inicial de la gráfica (extremo izquierdo)
    x_max_grafica: float = 0.0    # ventana inicial de la gráfica (extremo derecho)
    redibujar: object = None      # función redibujar(x_min, x_max) -> imagen PNG base64 (para el zoom)
    funcion_img: str = ""         # "f(x) = ..." con tipografía matemática (ver logica/formula.py)
    derivada_img: str = ""        # "f'(x) = ..." con tipografía matemática


def _valor_numerico(f_lamb, x_valor):
    """Evalúa f_lamb(x_valor) y lo devuelve como float de Python."""
    return float(f_lamb(x_valor))


def resolver(funcion_txt, x0, tolerancia=1e-6, max_iteraciones=MAXIMO_ITERACIONES_POR_DEFECTO):
    """
    Busca una raíz de f(x) = 0 con el método de Newton-Raphson, empezando
    en x0 y deteniéndose cuando el cambio entre iteraciones es menor que
    `tolerancia`.

    Devuelve un ResultadoNewtonRaphson con la tabla de iteraciones y la
    raíz hallada (o el mejor valor obtenido, si no llegó a converger).
    """
    nombre, x, f = interpretar_funcion(funcion_txt)
    nombre_tex = _tex(nombre)
    # Paso 1: derivar la función (Newton-Raphson necesita f y f').
    f1 = sp.diff(f, x)
    f_lamb = sp.lambdify(x, f, modules=["numpy"])
    f1_lamb = sp.lambdify(x, f1, modules=["numpy"])

    x_actual = float(x0)
    iteraciones = []
    convergio = False

    # Paso 2: repetir x_siguiente = x_actual - f(x_actual)/f'(x_actual)
    # hasta que el cambio entre dos puntos sea menor que la tolerancia
    # (convergió), o hasta agotar el máximo de iteraciones.
    x_tex = sp.latex(x)
    for numero_iteracion in range(1, max_iteraciones + 1):
        valor_f = _valor_numerico(f_lamb, x_actual)
        valor_f1 = _valor_numerico(f1_lamb, x_actual)

        if abs(valor_f1) < 1e-12:
            raise ValueError(
                f"f'(x) se anula en x = {x_actual:.6f}: Newton-Raphson no puede "
                "continuar. Prueba con otro punto inicial."
            )

        x_siguiente = x_actual - valor_f / valor_f1
        error = abs(x_siguiente - x_actual)

        # Guarda la fila de esta iteración para que la interfaz la muestre
        # en la tabla; no es parte de la fórmula, es solo para la UI.
        iteraciones.append(IteracionNewton(
            n=numero_iteracion,
            x_str=f"{x_actual:.6f}",
            fx_str=f"{valor_f:.6f}",
            fpx_str=f"{valor_f1:.6f}",
            x_siguiente_str=f"{x_siguiente:.6f}",
            error_str=f"{error:.6f}",
        ))

        x_actual = x_siguiente

        if error < tolerancia:
            convergio = True
            break

    raiz = x_actual
    valor_en_raiz = _valor_numerico(f_lamb, raiz)

    x_min, x_max = rango_visible(f, x, [raiz])
    etiqueta_raiz = f"({raiz:.2f}, {valor_en_raiz:.2f})"

    def redibujar(nuevo_x_min, nuevo_x_max):
        return graficar_funcion(
            f, x, nuevo_x_min, nuevo_x_max, [(raiz, valor_en_raiz)],
            etiquetas_puntos=[etiqueta_raiz], expr_derivada=f1,
        )

    return ResultadoNewtonRaphson(
        nombre=nombre,
        variable=str(x),
        funcion_str=f"{nombre}({x}) = {f}",
        derivada_str=f"{nombre}'({x}) = {f1}",
        x0_str=str(x0),
        tolerancia_str=str(tolerancia),
        iteraciones=iteraciones,
        raiz_str=f"{raiz:.6f}",
        convergio=convergio,
        x_min_grafica=x_min,
        x_max_grafica=x_max,
        redibujar=redibujar,
        funcion_img=renderizar_formula(f"{nombre_tex}({x_tex}) = {sp.latex(f)}"),
        derivada_img=renderizar_formula(f"{nombre_tex}'({x_tex}) = {sp.latex(f1)}"),
    )
