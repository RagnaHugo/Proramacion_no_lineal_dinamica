"""Método: criterio de la primera y segunda derivada.

Optimización de una función de una sola variable f(x):
    1. Se calcula f'(x) y se resuelve f'(x) = 0  -> puntos críticos.
    2. Se calcula f''(x) y se evalúa en cada punto crítico:
         f''(c) > 0  -> la función es convexa ahí   -> mínimo local
         f''(c) < 0  -> la función es cóncava ahí    -> máximo local
         f''(c) = 0  -> el criterio no decide         -> indeterminado

Si se indica un intervalo [a, b], solo se consideran los puntos críticos de ese tramo.
"""

from dataclasses import dataclass, field

import sympy as sp

from logica.busqueda_en_intervalo import criticos_en_intervalo, leer_intervalo
from logica.formula import renderizar_formula
from logica.graficador import graficar_funcion, rango_visible
from logica.parser import interpretar_funcion

TOLERANCIA_CERO = 1e-7   # una f'' menor que esto (en valor absoluto) cuenta como 0


def _tex(nombre):
    """Escapa un nombre de función/variable para insertarlo en LaTeX."""
    return nombre.replace("_", r"\_")


@dataclass
class PuntoCritico:
    """Un punto crítico ya clasificado, listo para mostrarse en una tarjeta."""
    x_str: str
    y_str: str
    condicion: str      # "> 0", "< 0" o "= 0"
    tipo: str            # "Mínimo", "Máximo" o "Indeterminado"
    clasificacion: str   # "convexa", "cóncava" o "Convexa y Cóncava"
    valor_critico_img: str = ""   # imagen "x = c"
    punto_img: str = ""            # imagen "(c, f(c))"


@dataclass
class ResultadoCriterioSegundaDerivada:
    """Cada campo es un paso del análisis, para que la interfaz lo pinte
    directamente sin tener que volver a calcular nada."""
    nombre: str                          # nombre de la función, ej. "f"
    variable: str                        # variable usada, ej. "x"
    funcion_str: str                     # texto: "f(x) = ..."
    primera_derivada_str: str            # texto: "f'(x) = ..."
    segunda_derivada_str: str            # texto: "f''(x) = ..."
    ecuacion_critica_str: str            # texto: "f'(x) = 0"
    valores_criticos_str: list = field(default_factory=list)  # texto por cada solución de f'(x) = 0
    puntos: list = field(default_factory=list)  # un PuntoCritico ya clasificado por cada solución
    intervalo_str: str = ""              # "[a, b]" si se pidió un intervalo; "" si se buscó en todos los reales
    x_min_grafica: float = 0.0           # ventana inicial de la gráfica (extremo izquierdo)
    x_max_grafica: float = 0.0           # ventana inicial de la gráfica (extremo derecho)
    redibujar: object = None             # función redibujar(x_min, x_max) -> imagen PNG base64 (para el zoom)
    funcion_img: str = ""                # "f(x) = ..." con tipografía matemática (ver logica/formula.py)
    primera_derivada_img: str = ""       # "f'(x) = ..." con tipografía matemática
    segunda_derivada_img: str = ""       # "f''(x) = ..." con tipografía matemática
    ecuacion_critica_img: str = ""       # "f'(x) = 0" con tipografía matemática


def _clasificar_punto_critico(valor_f2):
    """A partir del signo de f''(c), decide condición / tipo / clasificación."""
    if valor_f2.has(sp.Float):
        # Punto crítico hallado numéricamente: por el redondeo, un valor casi cero cuenta como 0.
        numero = float(valor_f2)
        if numero > TOLERANCIA_CERO:
            return "> 0", "Mínimo", "convexa"
        if numero < -TOLERANCIA_CERO:
            return "< 0", "Máximo", "cóncava"
        return "= 0", "Indeterminado", "Convexa y Cóncava"
    if valor_f2.is_positive:
        return "> 0", "Mínimo", "convexa"
    if valor_f2.is_negative:
        return "< 0", "Máximo", "cóncava"
    return "= 0", "Indeterminado", "Convexa y Cóncava"


def _construir_punto_critico(c, f, f2, x, x_tex):
    """Evalúa f y f'' en el punto crítico c y arma el PuntoCritico con sus
    imágenes ya renderizadas."""
    valor_f2 = sp.simplify(f2.subs(x, c))
    valor_y = sp.simplify(f.subs(x, c))
    condicion, tipo, clasificacion = _clasificar_punto_critico(valor_f2)

    return PuntoCritico(
        x_str=str(c),
        y_str=str(valor_y),
        condicion=condicion,
        tipo=tipo,
        clasificacion=clasificacion,
        valor_critico_img=renderizar_formula(f"{x_tex} = {sp.latex(c)}", fontsize=16),
        punto_img=renderizar_formula(f"({sp.latex(c)}, {sp.latex(valor_y)})", fontsize=16),
    )


def _coordenadas_para_grafica(c, f, x):
    """(x, y) numéricos del punto crítico, o None si no se puede evaluar
    como número real (por ejemplo si depende de un parámetro)."""
    try:
        valor_y = sp.simplify(f.subs(x, c))
        return float(c), float(valor_y)
    except Exception:
        return None


def resolver(funcion_txt, a=None, b=None):
    """
    Analiza la función: calcula derivadas, halla puntos críticos, evalúa la
    concavidad y clasifica máximos/mínimos. Con `a` y `b` solo considera los
    puntos críticos dentro de [a, b] y la gráfica muestra ese tramo.

    Devuelve un ResultadoCriterioSegundaDerivada con cada paso ya separado
    para la interfaz, incluyendo imágenes con tipografía matemática real
    (ver logica/formula.py).
    """
    a, b = leer_intervalo(a, b)
    nombre, x, f = interpretar_funcion(funcion_txt)

    # Paso 1: derivar la función.
    f1 = sp.diff(f, x)

    # Paso 2: igualar la primera derivada a cero y resolver -> puntos críticos.
    if a is None:
        criticos = sp.solve(sp.Eq(f1, 0), x)
        criticos_reales = [c for c in criticos if getattr(c, "is_real", True)]
    else:
        criticos_reales = criticos_en_intervalo(f1, x, a, b)

    # Paso 3: derivar otra vez, para poder evaluar la concavidad.
    f2 = sp.diff(f1, x)

    # Paso 4: evaluar la segunda derivada en cada punto crítico y clasificar
    # (mínimo si f'' > 0, máximo si f'' < 0, indeterminado si f'' = 0).
    x_tex = sp.latex(x)
    puntos = []
    puntos_para_grafica = []
    etiquetas_para_grafica = []
    for c in criticos_reales:
        puntos.append(_construir_punto_critico(c, f, f2, x, x_tex))

        coordenadas = _coordenadas_para_grafica(c, f, x)
        if coordenadas is not None:
            puntos_para_grafica.append(coordenadas)
            etiquetas_para_grafica.append(f"({coordenadas[0]:.2f}, {coordenadas[1]:.2f})")

    # De acá para abajo ya no es el método: es solo armar la gráfica y las
    # imágenes con tipografía matemática para que la interfaz las muestre.
    nombre_tex = _tex(nombre)
    if a is None:
        xs_criticos = [coordenada[0] for coordenada in puntos_para_grafica]
        x_min, x_max = rango_visible(f, x, xs_criticos)
        intervalo_str = ""
    else:
        x_min, x_max = a, b
        intervalo_str = f"[{a:g}, {b:g}]"

    def redibujar(nuevo_x_min, nuevo_x_max):
        return graficar_funcion(
            f, x, nuevo_x_min, nuevo_x_max, puntos_para_grafica,
            etiquetas_puntos=etiquetas_para_grafica, expr_derivada=f1,
        )

    return ResultadoCriterioSegundaDerivada(
        nombre=nombre,
        variable=str(x),
        funcion_str=f"{nombre}({x}) = {f}",
        primera_derivada_str=f"{nombre}'({x}) = {f1}",
        segunda_derivada_str=f"{nombre}''({x}) = {f2}",
        ecuacion_critica_str=f"{f1} = 0",
        valores_criticos_str=[f"{x} = {c}" for c in criticos_reales],
        puntos=puntos,
        intervalo_str=intervalo_str,
        x_min_grafica=x_min,
        x_max_grafica=x_max,
        redibujar=redibujar,
        funcion_img=renderizar_formula(f"{nombre_tex}({x_tex}) = {sp.latex(f)}"),
        primera_derivada_img=renderizar_formula(f"{nombre_tex}'({x_tex}) = {sp.latex(f1)}"),
        segunda_derivada_img=renderizar_formula(f"{nombre_tex}''({x_tex}) = {sp.latex(f2)}"),
        ecuacion_critica_img=renderizar_formula(f"{sp.latex(f1)} = 0", fontsize=18),
    )
