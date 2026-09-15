"""Utilidades para graficar una función de una variable como imagen PNG
(base64), para usarlas desde cualquier método en logica/metodos/.

(Se probó embeber la gráfica como canvas interactivo con
`flet_charts.MatplotlibChartWithToolbar`, pero ese control es inestable en
esta versión de Flet — falla al redimensionar o al cambiar de pestaña. Por
eso quedó como imagen estática, que es 100% confiable. La interfaz igual
puede volver a llamar a `graficar_funcion` en cualquier momento — por
ejemplo, en una ventana emergente con la función que se está escribiendo,
antes de resolver — así que la gráfica sigue siendo dinámica, solo que la
recalculamos nosotros en vez de depender de un servicio externo.)
"""

import base64
import io

import numpy as np
import sympy as sp
from matplotlib.figure import Figure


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


def _construir_figura(expr, var, x_min=-10, x_max=10, puntos_criticos=None,
                       etiquetas_puntos=None, expr_derivada=None):
    """Arma la Figure de matplotlib con la gráfica de la función.

    puntos_criticos: lista de tuplas (x, y) que se marcan sobre la curva.
    etiquetas_puntos: texto a mostrar junto a cada punto (mismo orden y
        largo que puntos_criticos), por ejemplo "(2.00, -1.00)".
    expr_derivada: si se da, también se grafica esta expresión (la
        derivada) como una curva punteada de otro color, para ver dónde
        cruza el cero.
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

    fig = Figure(figsize=(4.2, 3.6), dpi=130)
    ax = fig.subplots()
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    ax.plot(xs, ys_trazo, color="#2563EB", linewidth=2, label="f(x)")
    ax.axhline(0, color="#94A3B8", linewidth=1)
    ax.axvline(0, color="#94A3B8", linewidth=1)

    if expr_derivada is not None:
        f1_lamb = sp.lambdify(var, expr_derivada, modules=["numpy"])
        ys1 = _evaluar(f1_lamb, xs)
        ys1_trazo = ys1.copy()
        d1 = np.abs(np.diff(ys1))
        ys1_trazo[1:][np.isfinite(d1) & (d1 > salto)] = np.nan
        ax.plot(xs, ys1_trazo, color="#D97706", linewidth=1.5, linestyle="--", label="f'(x)")
        ax.legend(fontsize=8, loc="best", frameon=False)

    etiquetas_puntos = etiquetas_puntos or [None] * len(puntos_criticos)
    for (cx, cy), etiqueta in zip(puntos_criticos, etiquetas_puntos):
        ax.plot(cx, cy, "o", color="#16A34A", markersize=7)
        if etiqueta:
            ax.annotate(
                etiqueta, (cx, cy),
                textcoords="offset points", xytext=(8, 8),
                fontsize=8, color="#16A34A",
            )

    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_lo, y_hi)

    ax.tick_params(colors="#64748B", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#E2E8F0")
    ax.grid(True, color="#F1F5F9", linewidth=0.6)

    fig.tight_layout()
    return fig


def graficar_funcion(expr, var, x_min=-10, x_max=10, puntos_criticos=None,
                      etiquetas_puntos=None, expr_derivada=None):
    """Genera la gráfica de la función y la devuelve como imagen PNG (base64).

    Ver `_construir_figura` para el significado de cada parámetro.
    """
    fig = _construir_figura(expr, var, x_min, x_max, puntos_criticos, etiquetas_puntos, expr_derivada)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor())
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")
