"""Utilidades para graficar una función de una variable como imagen PNG
(base64), para usarlas desde cualquier método en logica/metodos/.
"""

import base64
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import sympy as sp


def _dominio_real(expr, var):
    """Intervalo (inf, sup) donde la función está definida sobre los reales."""
    try:
        from sympy.calculus.util import continuous_domain
        dom = continuous_domain(expr, var, sp.S.Reals)
    except Exception:
        return None, None

    def _num(v):
        # -oo / +oo (o cualquier cosa no numérica) => sin límite por ese lado
        try:
            return float(v) if v.is_finite else None
        except Exception:
            return None

    try:
        return _num(dom.inf), _num(dom.sup)
    except Exception:
        return None, None


def rango_visible(expr, var, xs_criticos):
    """Elige la ventana en x: alrededor de los puntos críticos y dentro del
    dominio real de la función (para que sqrt, ln, 1/x no queden en blanco)."""
    if xs_criticos:
        lo, hi = min(xs_criticos), max(xs_criticos)
        margen = max(hi - lo, 4.0) * 1.5   # un solo crítico => ventana amplia
        lo, hi = lo - margen, hi + margen
    else:
        lo, hi = -10.0, 10.0

    d_inf, d_sup = _dominio_real(expr, var)
    ancho = hi - lo

    if d_inf is not None and lo < d_inf:
        lo = d_inf + ancho * 0.02          # un pelo dentro del dominio
        hi = max(hi, lo + ancho)
    if d_sup is not None and hi > d_sup:
        hi = d_sup - ancho * 0.02
        lo = min(lo, hi - ancho)
    if d_inf is not None and lo < d_inf:   # dominio más angosto que la ventana
        lo = d_inf + (d_sup - d_inf) * 0.02 if d_sup is not None else d_inf + 1e-6

    if not (hi > lo):
        lo, hi = -10.0, 10.0
    return lo, hi


def _evaluar(f_lamb, xs):
    """Evalúa la función punto a punto; lo no real o no finito queda como NaN."""
    ys = np.full(xs.shape, np.nan)
    with np.errstate(all="ignore"):
        for i, xv in enumerate(xs):
            try:
                yv = f_lamb(xv)
                yv = complex(yv)
                if abs(yv.imag) < 1e-9 and np.isfinite(yv.real):
                    ys[i] = yv.real
            except Exception:
                pass
    return ys


def _limites_y(ys, ys_criticos):
    """Límites en y robustos: si hay asíntotas, recorta con percentiles para
    que la curva no se aplaste en una raya."""
    finitos = ys[np.isfinite(ys)]
    if finitos.size == 0:
        return -1.0, 1.0

    y_min, y_max = float(finitos.min()), float(finitos.max())
    p_bajo, p_alto = np.percentile(finitos, [2, 98])
    span_total = y_max - y_min
    span_robusto = float(p_alto - p_bajo)

    if span_robusto > 0 and span_total > 6 * span_robusto:
        y_min, y_max = float(p_bajo), float(p_alto)

    for yc in ys_criticos:                 # los puntos críticos siempre visibles
        y_min, y_max = min(y_min, yc), max(y_max, yc)

    if y_max - y_min < 1e-9:               # función constante
        y_min, y_max = y_min - 1.0, y_max + 1.0

    margen = (y_max - y_min) * 0.12
    return y_min - margen, y_max + margen


def graficar_funcion(expr, var, x_min=-10, x_max=10, puntos_criticos=None):
    """Genera la gráfica de la función y la devuelve como imagen base64.

    puntos_criticos: lista de tuplas (x, y) que se marcan sobre la curva.
    """
    f_lamb = sp.lambdify(var, expr, modules=["numpy"])

    xs = np.linspace(x_min, x_max, 800)
    ys = _evaluar(f_lamb, xs)

    puntos_criticos = puntos_criticos or []
    y_lo, y_hi = _limites_y(ys, [p[1] for p in puntos_criticos])

    # Corta el trazo en las asíntotas: sin esto matplotlib une los dos lados
    # con una raya vertical falsa (típico en 1/x o tan(x)).
    ys_trazo = ys.copy()
    salto = (y_hi - y_lo) * 0.5
    d = np.abs(np.diff(ys))
    ys_trazo[1:][np.isfinite(d) & (d > salto)] = np.nan

    fig, ax = plt.subplots(figsize=(4.2, 3.6), dpi=130)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    ax.plot(xs, ys_trazo, color="#2563EB", linewidth=2)
    ax.axhline(0, color="#94A3B8", linewidth=1)
    ax.axvline(0, color="#94A3B8", linewidth=1)

    for cx, cy in puntos_criticos:
        ax.plot(cx, cy, "o", color="#16A34A", markersize=7)

    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_lo, y_hi)

    ax.tick_params(colors="#64748B", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#E2E8F0")
    ax.grid(True, color="#F1F5F9", linewidth=0.6)

    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")
