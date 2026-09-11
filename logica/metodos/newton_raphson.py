"""Método: Newton-Raphson para hallar una raíz de f(x) = 0.

Dado un punto inicial x0 y un margen de error, se repite:

    x_siguiente = x_actual - f(x_actual) / f'(x_actual)

hasta que la diferencia entre dos puntos consecutivos sea menor que el
margen de error (ya convergió), o hasta agotar el número máximo de
iteraciones (no convergió).
"""

from dataclasses import dataclass, field

import sympy as sp

from logica.formula import renderizar_formula
from logica.graficador import graficar_funcion, rango_visible
from logica.parser import interpretar_funcion

MAXIMO_ITERACIONES_POR_DEFECTO = 50


def _tex(nombre):
    """Escapa un nombre de función/variable para insertarlo en LaTeX."""
    return nombre.replace("_", r"\_")


@dataclass
class IteracionNewton:
    """Una fila de la tabla de iteraciones."""
    n: int
    x_str: str
    fx_str: str
    fpx_str: str
    x_siguiente_str: str
    error_str: str


@dataclass
class ResultadoNewtonRaphson:
    """Resultado del método, ya separado por paso para la interfaz."""
    nombre: str
    variable: str
    funcion_str: str
    derivada_str: str
    x0_str: str
    tolerancia_str: str
    iteraciones: list = field(default_factory=list)  # de IteracionNewton
    raiz_str: str = ""
    convergio: bool = False
    imagen_b64: str = ""
    funcion_img: str = ""
    derivada_img: str = ""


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
    x_tex = sp.latex(x)

    f1 = sp.diff(f, x)
    f_lamb = sp.lambdify(x, f, modules=["numpy"])
    f1_lamb = sp.lambdify(x, f1, modules=["numpy"])

    x_actual = float(x0)
    iteraciones = []
    convergio = False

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
    img_b64 = graficar_funcion(f, x, x_min, x_max, [(raiz, valor_en_raiz)])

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
        imagen_b64=img_b64,
        funcion_img=renderizar_formula(f"{nombre_tex}({x_tex}) = {sp.latex(f)}"),
        derivada_img=renderizar_formula(f"{nombre_tex}'({x_tex}) = {sp.latex(f1)}"),
    )
