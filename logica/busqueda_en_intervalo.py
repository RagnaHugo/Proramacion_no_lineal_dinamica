"""Búsqueda de puntos críticos dentro de un intervalo [a, b].

Se usa desde el criterio de la segunda derivada cuando el usuario indica un
intervalo. Sirve sobre todo para funciones periódicas (seno, coseno...), que
tienen muchísimos picos y valles: así solo se analizan los de ese tramo.
"""

import numpy as np
import sympy as sp

from logica.graficador import evaluar_en_puntos

PUNTOS_BUSQUEDA_NUMERICA = 4000   # en cuántos puntos se revisa el signo de f'(x)
BISECCIONES = 60                  # cuántas veces se parte el tramo para afinar una raíz


def leer_intervalo(a, b):
    """Valida el intervalo opcional: o vienen los dos extremos o ninguno."""
    if a is None and b is None:
        return None, None
    if a is None or b is None:
        raise ValueError("Ingresa los dos extremos del intervalo, o deja ambos vacíos para buscar en todos los reales.")
    a, b = float(a), float(b)
    if not a < b:
        raise ValueError(f"El intervalo es inválido: a = {a:g} debe ser menor que b = {b:g}.")
    return a, b


def _biseccion(f_lamb, izquierda, derecha):
    """Afina una raíz de f_lamb entre dos puntos donde f cambia de signo,
    partiendo el tramo a la mitad y quedándose con la mitad donde sigue
    cambiando de signo."""
    valor_izquierda = float(f_lamb(izquierda))
    for vuelta in range(BISECCIONES):
        medio = (izquierda + derecha) / 2
        valor_medio = float(f_lamb(medio))
        if valor_izquierda * valor_medio <= 0:
            derecha = medio
        else:
            izquierda = medio
            valor_izquierda = valor_medio
    return (izquierda + derecha) / 2


def _criticos_numericos(f1, x, a, b):
    """Plan B cuando sympy no logra resolver f'(x) = 0 de forma exacta: se
    recorre [a, b] revisando dónde f'(x) cambia de signo, y en cada cambio se
    afina la raíz por bisección. (No detecta raíces dobles, donde f' toca el
    cero sin cruzarlo.)"""
    f1_lamb = sp.lambdify(x, f1, modules=["numpy"])
    xs = np.linspace(a, b, PUNTOS_BUSQUEDA_NUMERICA)
    valores = evaluar_en_puntos(f1_lamb, xs)

    raices = []
    for i in range(len(xs) - 1):
        if valores[i] == 0:
            raices.append(sp.Float(xs[i]))
        elif valores[i] * valores[i + 1] < 0:
            raices.append(sp.Float(_biseccion(f1_lamb, xs[i], xs[i + 1])))
    if valores[-1] == 0:
        raices.append(sp.Float(xs[-1]))
    return raices


def criticos_en_intervalo(f1, x, a, b):
    """Soluciones reales de f'(x) = 0 que están dentro de [a, b], ordenadas.

    Primero se intenta de forma exacta con solveset, que a diferencia de
    solve devuelve TODAS las soluciones del intervalo (por ejemplo, todos los
    múltiplos de pi que caben en [a, b] para un seno). Si sympy no puede, se
    usa el barrido numérico.
    """
    try:
        soluciones = sp.solveset(sp.Eq(f1, 0), x, sp.Interval(a, b))
    except Exception:
        soluciones = None

    if isinstance(soluciones, sp.FiniteSet):
        reales = []
        for solucion in soluciones:
            if getattr(solucion, "is_real", True):
                reales.append(solucion)
        return sorted(reales, key=float)
    return _criticos_numericos(f1, x, a, b)
