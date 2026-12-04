"""Utilidades para graficar funciones como imagen PNG (base64), para usarlas
desde cualquier método en logica/metodos/: curvas de una variable y, para
funciones de dos variables, superficie 3D y mapa de curvas de nivel.
"""

import base64
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np
import sympy as sp
from matplotlib import font_manager
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

# Tamaño de la figura y posición fija de los ejes dentro de ella (fracciones
# del total): la interfaz las usa para convertir el cursor en un valor de x.
ANCHO_FIGURA_PULGADAS = 8.0
ALTO_FIGURA_PULGADAS = 4.7
ASPECTO_FIGURA = ANCHO_FIGURA_PULGADAS / ALTO_FIGURA_PULGADAS
EJES_IZQUIERDA = 0.09
EJES_ABAJO = 0.10
EJES_ANCHO = 0.885
EJES_ALTO = 0.87

# Figuras de dos variables (superficie y curvas de nivel), mismo tamaño las dos
# para que queden alineadas lado a lado.
ANCHO_FIGURA_2V = 6.0
ALTO_FIGURA_2V = 5.0
ASPECTO_FIGURA_2V = ANCHO_FIGURA_2V / ALTO_FIGURA_2V

# Misma fuente que la interfaz (recursos/fuentes/Inter.ttf).
_RUTA_FUENTE = Path(__file__).resolve().parent.parent / "recursos" / "fuentes" / "Inter.ttf"
try:
    font_manager.fontManager.addfont(str(_RUTA_FUENTE))
    _FUENTE = font_manager.FontProperties(fname=str(_RUTA_FUENTE)).get_name()
except Exception:
    _FUENTE = "DejaVu Sans"

# Colores de las gráficas; el fondo coincide con tema.TARJETA para que la
# imagen se funda con la tarjeta que la contiene.
_PALETA_CLARA = {
    "fondo": "#FFFFFF",
    "texto": "#4B5A7A",
    "rejilla": "#E6ECF5",
    "ejes": "#9AA8C2",
    "curva": "#1D5FD8",
    "derivada": "#F59E0B",
    "punto": "#16A34A",
    "mínimo local": "#16A34A",
    "máximo local": "#DC2626",
    "mínimo global": "#16A34A",
    "máximo global": "#DC2626",
    "punto silla": "#D97706",
    "inconcluso": "#64748B",
    "flechas": "#0F1E4A",
}
_PALETA_OSCURA = {
    "fondo": "#131D3B",
    "texto": "#9DAECF",
    "rejilla": "#22305A",
    "ejes": "#5B6B90",
    "curva": "#6EA0FF",
    "derivada": "#F5A524",
    "punto": "#34C77F",
    "mínimo local": "#34C77F",
    "máximo local": "#F87171",
    "mínimo global": "#34C77F",
    "máximo global": "#F87171",
    "punto silla": "#F5A524",
    "inconcluso": "#9DAECF",
    "flechas": "#E8EEFF",
}
_paleta = dict(_PALETA_CLARA)

MAPA_COLORES = LinearSegmentedColormap.from_list(
    "optimizacion", ["#1E3A8A", "#2563EB", "#06B6D4", "#34D399", "#FACC15"]
)


def usar_modo_oscuro(oscuro):
    """Cambia los colores de las gráficas que se dibujen desde ahora."""
    _paleta.clear()
    _paleta.update(_PALETA_OSCURA if oscuro else _PALETA_CLARA)


def _estilo():
    """rcParams comunes a todas las figuras."""
    return {
        "font.family": _FUENTE,
        "font.size": 9,
        "text.color": _paleta["texto"],
        "axes.labelcolor": _paleta["texto"],
        "xtick.color": _paleta["texto"],
        "ytick.color": _paleta["texto"],
        "grid.color": _paleta["rejilla"],
        "axes.edgecolor": _paleta["rejilla"],
    }


def _a_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor())
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def _estilizar_ejes_2d(ax):
    """Ejes limpios: sin marco superior/derecho, rejilla suave, sin rayitas."""
    ax.set_facecolor(_paleta["fondo"])
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(_paleta["rejilla"])
    ax.tick_params(length=0, pad=6, labelsize=9)
    ax.grid(True, linewidth=0.8)
    ax.set_axisbelow(True)


def _etiqueta_con_caja(ax, texto, xy, color):
    ax.annotate(
        texto, xy,
        textcoords="offset points", xytext=(10, 10),
        fontsize=8.5, color=_paleta["texto"],
        bbox=dict(boxstyle="round,pad=0.35", fc=_paleta["fondo"], ec=color, lw=1),
        zorder=6,
    )


def _marcar_punto(ax, x, y, color):
    """Punto con halo suave y borde del color de fondo."""
    ax.scatter([x], [y], s=260, color=color, alpha=0.18, linewidths=0, zorder=4)
    ax.scatter([x], [y], s=60, color=color, edgecolors=_paleta["fondo"], linewidths=2, zorder=5)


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


def evaluar_en_puntos(f_lamb, xs):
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


def _puntos_dentro_de_la_ventana(puntos, etiquetas, x_min, x_max):
    """Se queda solo con los puntos (y sus etiquetas) cuyo x cae dentro de la
    ventana. Al hacer zoom, un punto que quedó afuera no debe dibujarse ni
    obligar al eje y a estirarse hasta él."""
    tolerancia = (x_max - x_min) * 1e-9
    puntos_visibles = []
    etiquetas_visibles = []
    for indice in range(len(puntos)):
        x_punto = puntos[indice][0]
        if x_min - tolerancia <= x_punto <= x_max + tolerancia:
            puntos_visibles.append(puntos[indice])
            if etiquetas and indice < len(etiquetas):
                etiquetas_visibles.append(etiquetas[indice])
            else:
                etiquetas_visibles.append(None)
    return puntos_visibles, etiquetas_visibles


def _cortar_asintotas(ys, salto):
    """Corta el trazo en las asíntotas: sin esto matplotlib une los dos lados
    con una raya vertical falsa (típico en 1/x o tan(x))."""
    ys_trazo = ys.copy()
    d = np.abs(np.diff(ys))
    ys_trazo[1:][np.isfinite(d) & (d > salto)] = np.nan
    return ys_trazo


def _construir_figura(expr, var, x_min=-10, x_max=10, puntos_criticos=None,
                       etiquetas_puntos=None, expr_derivada=None):
    """Arma la Figure de matplotlib con la gráfica de la función.

    puntos_criticos: lista de tuplas (x, y) que se marcan sobre la curva.
    etiquetas_puntos: texto a mostrar junto a cada punto (mismo orden y
        largo que puntos_criticos), por ejemplo "(2.00, -1.00)".
    expr_derivada: si se da, también se grafica esta expresión (la
        derivada) como una curva punteada de otro color, para ver dónde
        cruza el cero.

    El eje y se recalcula cada vez a partir de lo que se ve en [x_min, x_max]:
    por eso, al hacer zoom, la curva siempre llena bien el recuadro.
    """
    f_lamb = sp.lambdify(var, expr, modules=["numpy"])

    xs = np.linspace(x_min, x_max, 800)
    ys = evaluar_en_puntos(f_lamb, xs)

    puntos_visibles, etiquetas_visibles = _puntos_dentro_de_la_ventana(
        puntos_criticos or [], etiquetas_puntos, x_min, x_max,
    )
    y_lo, y_hi = _limites_y(ys, [punto[1] for punto in puntos_visibles])
    salto = (y_hi - y_lo) * 0.5
    ys_trazo = _cortar_asintotas(ys, salto)

    with matplotlib.rc_context(_estilo()):
        fig = Figure(figsize=(ANCHO_FIGURA_PULGADAS, ALTO_FIGURA_PULGADAS), dpi=140)
        fig.patch.set_facecolor(_paleta["fondo"])
        ax = fig.add_axes([EJES_IZQUIERDA, EJES_ABAJO, EJES_ANCHO, EJES_ALTO])
        _estilizar_ejes_2d(ax)

        if y_lo < 0 < y_hi:
            ax.axhline(0, color=_paleta["ejes"], linewidth=1, zorder=1)
        if x_min < 0 < x_max:
            ax.axvline(0, color=_paleta["ejes"], linewidth=1, zorder=1)

        # Relleno tenue entre la curva y el eje x (o el borde, si y = 0 no se ve)
        base = min(max(0.0, y_lo), y_hi)
        ax.fill_between(xs, ys_trazo, base, where=np.isfinite(ys_trazo),
                        color=_paleta["curva"], alpha=0.08, linewidth=0, zorder=2)
        ax.plot(xs, ys_trazo, color=_paleta["curva"], linewidth=2.4,
                solid_capstyle="round", label="f(x)", zorder=3)

        if expr_derivada is not None:
            f1_lamb = sp.lambdify(var, expr_derivada, modules=["numpy"])
            ys1_trazo = _cortar_asintotas(evaluar_en_puntos(f1_lamb, xs), salto)
            ax.plot(xs, ys1_trazo, color=_paleta["derivada"], linewidth=1.8,
                    linestyle=(0, (5, 3)), label="f'(x)", zorder=3)
            ax.legend(loc="best", fontsize=9, facecolor=_paleta["fondo"],
                      edgecolor=_paleta["rejilla"], framealpha=0.95)

        for indice in range(len(puntos_visibles)):
            cx, cy = puntos_visibles[indice]
            _marcar_punto(ax, cx, cy, _paleta["punto"])
            if etiquetas_visibles[indice]:
                _etiqueta_con_caja(ax, etiquetas_visibles[indice], (cx, cy), _paleta["punto"])

        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_lo, y_hi)

    return fig


def graficar_funcion(expr, var, x_min=-10, x_max=10, puntos_criticos=None,
                      etiquetas_puntos=None, expr_derivada=None):
    """Genera la gráfica de la función y la devuelve como imagen PNG (base64).

    Ver `_construir_figura` para el significado de cada parámetro.
    """
    if not x_min < x_max:
        raise ValueError(f"La ventana de la gráfica es inválida: x mínimo ({x_min}) debe ser menor que x máximo ({x_max}).")
    return _a_base64(_construir_figura(expr, var, x_min, x_max, puntos_criticos, etiquetas_puntos, expr_derivada))


# ---------------------------------------------------------------- DOS VARIABLES

def ventana_2v(puntos):
    """Ventana cuadrada (centro_x, centro_y, radio) alrededor de los puntos
    críticos (lista de (x, y)); sin puntos, centrada en el origen."""
    if not puntos:
        return 0.0, 0.0, 5.0
    xs = [p[0] for p in puntos]
    ys = [p[1] for p in puntos]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    return cx, cy, max(span, 2.0) * 1.1


def _evaluar_malla(f_lamb, X, Y):
    """f en toda la malla; lo no real o no finito queda como NaN."""
    with np.errstate(all="ignore"):
        try:
            Z = np.asarray(f_lamb(X, Y), dtype=complex)
            Z = np.broadcast_to(Z, X.shape)
        except Exception:
            Z = np.array([[complex(f_lamb(a, b)) for a, b in zip(fx, fy)] for fx, fy in zip(X, Y)])
    Z_real = np.where(np.abs(Z.imag) < 1e-9, Z.real, np.nan)
    Z_real[~np.isfinite(Z_real)] = np.nan
    return Z_real


def _recortar_z(Z, zs_puntos):
    """Límites en z robustos (como `_limites_y`): solo si hay asíntotas se
    recorta con percentiles y lo que se sale queda en NaN."""
    finitos = Z[np.isfinite(Z)]
    if finitos.size == 0:
        return Z, -1.0, 1.0
    z_lo, z_hi = float(finitos.min()), float(finitos.max())
    p_bajo, p_alto = np.percentile(finitos, [2, 98])
    if p_alto > p_bajo and z_hi - z_lo > 6 * (p_alto - p_bajo):
        z_lo, z_hi = float(p_bajo), float(p_alto)
    for zc in zs_puntos:
        z_lo, z_hi = min(z_lo, zc), max(z_hi, zc)
    if z_hi - z_lo < 1e-9:
        z_lo, z_hi = z_lo - 1.0, z_hi + 1.0
    margen = (z_hi - z_lo) * 0.05
    z_lo, z_hi = float(z_lo - margen), float(z_hi + margen)
    Z = np.where((Z >= z_lo) & (Z <= z_hi), Z, np.nan)
    return Z, z_lo, z_hi


def _leyenda_tipos(ax, puntos, **kwargs):
    """Leyenda con un marcador por tipo de punto crítico presente."""
    tipos = []
    for p in puntos:
        if p[3] not in tipos:
            tipos.append(p[3])
    if not tipos:
        return
    manejadores = [
        Line2D([], [], marker="o", linestyle="", markersize=7,
               markerfacecolor=_paleta.get(t, _paleta["inconcluso"]),
               markeredgecolor=_paleta["fondo"], label=t.capitalize())
        for t in tipos
    ]
    ax.legend(handles=manejadores, fontsize=8.5, facecolor=_paleta["fondo"],
              edgecolor=_paleta["rejilla"], framealpha=0.95, **kwargs)


_X_DECORATIVA, _Y_DECORATIVA = sp.symbols("x y")
_EXPR_DECORATIVA = 3 * sp.exp(-(_X_DECORATIVA ** 2 + _Y_DECORATIVA ** 2) / 7)
_cache_decorativa = {}


def ilustracion_superficie_decorativa():
    """Superficie 3D genérica (sin datos de ningún método) para usar como
    imagen de portada en encabezados — ej. "Funciones de varias variables".
    Se cachea por modo de color (claro/oscuro), ya que `graficar_superficie`
    lee la paleta activa en el momento de dibujar."""
    if _paleta["fondo"] in _cache_decorativa:
        return _cache_decorativa[_paleta["fondo"]]
    imagen = graficar_superficie(_EXPR_DECORATIVA, _X_DECORATIVA, _Y_DECORATIVA, [], azimut=-55, elevacion=25)
    _cache_decorativa[_paleta["fondo"]] = imagen
    return imagen


def graficar_superficie(expr, var_x, var_y, puntos, azimut=-60, elevacion=28):
    """Superficie 3D z = f(x, y) con sus curvas de nivel proyectadas en el piso.

    puntos: lista de (x, y, z, tipo) con tipo "mínimo local", "máximo local",
        "punto silla" o "inconcluso"; se marcan con su color.
    azimut, elevacion: ángulo de la cámara en grados.
    """
    cx, cy, radio = ventana_2v([(p[0], p[1]) for p in puntos])
    malla = np.linspace(-radio, radio, 70)
    X, Y = np.meshgrid(cx + malla, cy + malla)
    f_lamb = sp.lambdify((var_x, var_y), expr, modules=["numpy"])
    Z, z_lo, z_hi = _recortar_z(_evaluar_malla(f_lamb, X, Y), [p[2] for p in puntos])

    with matplotlib.rc_context(_estilo()):
        fig = Figure(figsize=(ANCHO_FIGURA_2V, ALTO_FIGURA_2V), dpi=140)
        fig.patch.set_facecolor(_paleta["fondo"])
        # computed_zorder=False: los puntos críticos se dibujan encima de la
        # superficie en vez de quedar tapados por ella.
        ax = fig.add_axes([0.0, 0.02, 1.0, 0.98], projection="3d", computed_zorder=False)
        ax.set_facecolor(_paleta["fondo"])
        for eje in (ax.xaxis, ax.yaxis, ax.zaxis):
            eje.set_pane_color((0, 0, 0, 0))
            eje.line.set_color(_paleta["rejilla"])
        ax.tick_params(labelsize=8, pad=1)

        ax.plot_surface(X, Y, Z, cmap=MAPA_COLORES, vmin=z_lo, vmax=z_hi,
                        rstride=1, cstride=1, linewidth=0, antialiased=True, alpha=0.92, zorder=1)
        if np.isfinite(Z).any():
            ax.contour(X, Y, Z, zdir="z", offset=z_lo, levels=14,
                       cmap=MAPA_COLORES, linewidths=1, alpha=0.7, zorder=0)

        for px, py, pz, tipo in puntos:
            ax.scatter([px], [py], [pz], s=70, color=_paleta.get(tipo, _paleta["inconcluso"]),
                       edgecolors=_paleta["fondo"], linewidths=1.5, depthshade=False, zorder=10)

        ax.set_xlim(cx - radio, cx + radio)
        ax.set_ylim(cy - radio, cy + radio)
        ax.set_zlim(z_lo, z_hi)
        ax.set_xlabel(str(var_x), labelpad=2)
        ax.set_ylabel(str(var_y), labelpad=2)
        ax.set_zlabel("f", labelpad=2)
        ax.view_init(elev=elevacion, azim=azimut)
        ax.set_box_aspect(None, zoom=0.88)
        _leyenda_tipos(ax, puntos, loc="upper left")

    return _a_base64(fig)


def graficar_superficie_restriccion_3v(funcion, restriccion, var_x, var_y, var_z, puntos, azimut=-60, elevacion=22):
    """Para 3 variables con una restricción (n=3, m=1, sección 8): grafica la
    superficie que define la restricción en el espacio (x, y, z), coloreada
    según el valor de f en cada punto de esa superficie — así se ve dónde,
    sobre la "cáscara" que impone la restricción, f es más alta o más baja.

    Requiere poder despejar var_z de la restricción (ej. una esfera se
    despeja como z = ±√(r² − x² − y²), y se grafican ambas ramas); si no se
    puede, lanza una excepción — el llamador debe mostrar que la gráfica no
    está disponible para este caso en particular.

    puntos: lista de (x, y, z, tipo) con las coordenadas exactas de cada
    punto crítico (no se recalculan a partir de x, y como la superficie).
    """
    ramas = sp.solve(restriccion, var_z)
    if not ramas:
        raise ValueError("No se pudo despejar una variable de la restricción para graficar la superficie.")

    cx, cy, radio = ventana_2v([(p[0], p[1]) for p in puntos])
    malla = np.linspace(-radio, radio, 60)
    X, Y = np.meshgrid(cx + malla, cy + malla)
    f_lamb = sp.lambdify((var_x, var_y, var_z), funcion, modules=["numpy"])

    superficies = []
    for rama in ramas[:2]:  # a lo sumo 2 ramas (ej. ± raíz de una esfera)
        z_lamb = sp.lambdify((var_x, var_y), rama, modules=["numpy"])
        Z = _evaluar_malla(z_lamb, X, Y)
        if not np.isfinite(Z).any():
            continue
        with np.errstate(all="ignore"):
            F = np.asarray(f_lamb(X, Y, Z), dtype=complex)
            F = np.where(np.isfinite(Z), np.real(F), np.nan)
        superficies.append((Z, F))

    if not superficies:
        raise ValueError("La restricción no tiene puntos reales en la ventana de la gráfica.")

    todos_F = np.concatenate([F[np.isfinite(F)] for _, F in superficies if np.isfinite(F).any()])
    if todos_F.size == 0:
        f_lo, f_hi = 0.0, 1.0
    else:
        f_lo, f_hi = float(todos_F.min()), float(todos_F.max())
        if f_hi - f_lo < 1e-9:
            f_lo, f_hi = f_lo - 1.0, f_hi + 1.0

    with matplotlib.rc_context(_estilo()):
        fig = Figure(figsize=(ANCHO_FIGURA_2V, ALTO_FIGURA_2V), dpi=140)
        fig.patch.set_facecolor(_paleta["fondo"])
        ax = fig.add_axes([0.0, 0.02, 0.88, 0.98], projection="3d", computed_zorder=False)
        ax.set_facecolor(_paleta["fondo"])
        for eje in (ax.xaxis, ax.yaxis, ax.zaxis):
            eje.set_pane_color((0, 0, 0, 0))
            eje.line.set_color(_paleta["rejilla"])
        ax.tick_params(labelsize=8, pad=1)

        norma = Normalize(vmin=f_lo, vmax=f_hi)
        for Z, F in superficies:
            colores = MAPA_COLORES(norma(np.nan_to_num(F, nan=f_lo)))
            ax.plot_surface(X, Y, Z, facecolors=colores, rstride=1, cstride=1,
                            linewidth=0, antialiased=True, alpha=0.85, zorder=1, shade=False)

        for px, py, pz, tipo in puntos:
            ax.scatter([px], [py], [pz], s=70, color=_paleta.get(tipo, _paleta["inconcluso"]),
                       edgecolors=_paleta["fondo"], linewidths=1.5, depthshade=False, zorder=10)

        ax.set_xlim(cx - radio, cx + radio)
        ax.set_ylim(cy - radio, cy + radio)
        ax.set_xlabel(str(var_x), labelpad=2)
        ax.set_ylabel(str(var_y), labelpad=2)
        ax.set_zlabel(str(var_z), labelpad=2)
        ax.view_init(elev=elevacion, azim=azimut)
        ax.set_box_aspect(None, zoom=0.88)
        _leyenda_tipos(ax, puntos, loc="upper left")

        sm = ScalarMappable(cmap=MAPA_COLORES, norm=norma)
        sm.set_array([])
        barra_ax = fig.add_axes([0.90, 0.15, 0.03, 0.7])
        barra = fig.colorbar(sm, cax=barra_ax)
        barra.outline.set_visible(False)
        barra.ax.tick_params(length=0, labelsize=8)
        barra.set_label("f", fontsize=9)

    return _a_base64(fig)


def graficar_curvas_nivel(expr, var_x, var_y, puntos):
    """Mapa de curvas de nivel de f(x, y) con el campo del gradiente ∇f
    (flechas: dirección de máximo crecimiento) y los puntos críticos.

    puntos: lista de (x, y, z, tipo), igual que en `graficar_superficie`.
    """
    cx, cy, radio = ventana_2v([(p[0], p[1]) for p in puntos])
    malla = np.linspace(-radio, radio, 160)
    X, Y = np.meshgrid(cx + malla, cy + malla)
    f_lamb = sp.lambdify((var_x, var_y), expr, modules=["numpy"])
    Z, z_lo, z_hi = _recortar_z(_evaluar_malla(f_lamb, X, Y), [p[2] for p in puntos])

    # Gradiente en una malla gruesa, normalizado: solo importa la dirección
    gx_lamb = sp.lambdify((var_x, var_y), sp.diff(expr, var_x), modules=["numpy"])
    gy_lamb = sp.lambdify((var_x, var_y), sp.diff(expr, var_y), modules=["numpy"])
    gruesa = np.linspace(-radio, radio, 17)
    GX_pos, GY_pos = np.meshgrid(cx + gruesa, cy + gruesa)
    U = _evaluar_malla(gx_lamb, GX_pos, GY_pos)
    V = _evaluar_malla(gy_lamb, GX_pos, GY_pos)
    with np.errstate(all="ignore"):
        norma = np.hypot(U, V)
        U, V = U / norma, V / norma

    with matplotlib.rc_context(_estilo()):
        fig = Figure(figsize=(ANCHO_FIGURA_2V, ALTO_FIGURA_2V), dpi=140)
        fig.patch.set_facecolor(_paleta["fondo"])
        ax = fig.add_axes([0.11, 0.10, 0.70, 0.84])
        _estilizar_ejes_2d(ax)
        ax.grid(False)

        niveles = np.linspace(z_lo, z_hi, 22)
        relleno = ax.contourf(X, Y, Z, levels=niveles, cmap=MAPA_COLORES, alpha=0.9)
        ax.contour(X, Y, Z, levels=niveles, colors=_paleta["fondo"], linewidths=0.6,
                   linestyles="solid", alpha=0.6)
        ax.quiver(GX_pos, GY_pos, U, V, color=_paleta["flechas"], alpha=0.55,
                  angles="xy", scale=26, width=0.0035, headwidth=4, zorder=3)

        for indice, (px, py, pz, tipo) in enumerate(puntos, start=1):
            color = _paleta.get(tipo, _paleta["inconcluso"])
            _marcar_punto(ax, px, py, color)
            _etiqueta_con_caja(ax, f"P{indice}", (px, py), color)

        ax.set_xlim(cx - radio, cx + radio)
        ax.set_ylim(cy - radio, cy + radio)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel(str(var_x))
        ax.set_ylabel(str(var_y))

        barra_ax = fig.add_axes([0.85, 0.10, 0.03, 0.84])
        barra = fig.colorbar(relleno, cax=barra_ax)
        barra.outline.set_visible(False)
        barra.ax.tick_params(length=0, labelsize=8)
        barra.set_label(f"f({var_x}, {var_y})", fontsize=9)
        _leyenda_tipos(ax, puntos, loc="upper right")

    return _a_base64(fig)


_COLORES_RESTRICCIONES = ["#F59E0B", "#A855F7", "#EC4899", "#06B6D4", "#84CC16"]


def graficar_curvas_nivel_restriccion(expr, restricciones, var_x, var_y, puntos):
    """Igual que `graficar_curvas_nivel`, pero además dibuja la curva de cada
    restricción g_i(x, y) = 0 (una línea de color por restricción) — así se
    ve la tangencia entre una curva de nivel de f y la(s) restricción(es) en
    cada punto óptimo, que es la idea geométrica detrás de los
    multiplicadores de Lagrange.

    `restricciones` puede ser una sola expresión sympy (una restricción) o
    una lista de expresiones (varias restricciones simultáneas).
    puntos: lista de (x, y, z, tipo), igual que en `graficar_curvas_nivel`.
    """
    if not isinstance(restricciones, (list, tuple)):
        restricciones = [restricciones]

    cx, cy, radio = ventana_2v([(p[0], p[1]) for p in puntos])
    malla = np.linspace(-radio, radio, 160)
    X, Y = np.meshgrid(cx + malla, cy + malla)
    f_lamb = sp.lambdify((var_x, var_y), expr, modules=["numpy"])
    Z, z_lo, z_hi = _recortar_z(_evaluar_malla(f_lamb, X, Y), [p[2] for p in puntos])

    with matplotlib.rc_context(_estilo()):
        fig = Figure(figsize=(ANCHO_FIGURA_2V, ALTO_FIGURA_2V), dpi=140)
        fig.patch.set_facecolor(_paleta["fondo"])
        ax = fig.add_axes([0.11, 0.10, 0.70, 0.84])
        _estilizar_ejes_2d(ax)
        ax.grid(False)

        niveles = np.linspace(z_lo, z_hi, 22)
        relleno = ax.contourf(X, Y, Z, levels=niveles, cmap=MAPA_COLORES, alpha=0.9)
        ax.contour(X, Y, Z, levels=niveles, colors=_paleta["fondo"], linewidths=0.6,
                   linestyles="solid", alpha=0.6)

        lineas_restricciones = []
        for i, g in enumerate(restricciones):
            color = _COLORES_RESTRICCIONES[i % len(_COLORES_RESTRICCIONES)]
            g_lamb = sp.lambdify((var_x, var_y), g, modules=["numpy"])
            G = _evaluar_malla(g_lamb, X, Y)
            if np.isfinite(G).any():
                ax.contour(X, Y, G, levels=[0], colors=color, linewidths=2.2, zorder=4)
            etiqueta = f"g_{i+1}(x, y) = 0" if len(restricciones) > 1 else "g(x, y) = 0"
            lineas_restricciones.append(Line2D([], [], color=color, linewidth=2.2, label=etiqueta))

        for indice, (px, py, pz, tipo) in enumerate(puntos, start=1):
            color = _paleta.get(tipo, _paleta["inconcluso"])
            _marcar_punto(ax, px, py, color)
            _etiqueta_con_caja(ax, f"P{indice}", (px, py), color)

        ax.set_xlim(cx - radio, cx + radio)
        ax.set_ylim(cy - radio, cy + radio)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlabel(str(var_x))
        ax.set_ylabel(str(var_y))

        barra_ax = fig.add_axes([0.85, 0.10, 0.03, 0.84])
        barra = fig.colorbar(relleno, cax=barra_ax)
        barra.outline.set_visible(False)
        barra.ax.tick_params(length=0, labelsize=8)
        barra.set_label(f"f({var_x}, {var_y})", fontsize=9)

        tipos_presentes = [p[3] for p in puntos]
        manejadores = list(lineas_restricciones)
        for t in dict.fromkeys(tipos_presentes):
            manejadores.append(Line2D([], [], marker="o", linestyle="", markersize=7,
                                       markerfacecolor=_paleta.get(t, _paleta["inconcluso"]),
                                       markeredgecolor=_paleta["fondo"], label=t.capitalize()))
        ax.legend(handles=manejadores, fontsize=8.5, facecolor=_paleta["fondo"],
                  edgecolor=_paleta["rejilla"], framealpha=0.95, loc="upper right")

    return _a_base64(fig)
