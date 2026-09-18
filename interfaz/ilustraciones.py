"""Ilustraciones decorativas dibujadas con matplotlib (imágenes PNG en base64)."""

import base64
import io

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Ellipse

_cache = {}

# colores (nube, ejes, curva) por modo
_COLORES = {
    "claro": ("#FFFFFF", "#1D5FD8", "#1D5FD8"),
    "oscuro": ("#2E56B8", "#8DB4FF", "#6EA0FF"),
}


def ilustracion_portada(modo):
    """Nube difusa con ejes cartesianos y una curva cúbica (máximo y mínimo locales)."""
    if modo in _cache:
        return _cache[modo]

    color_nube, color_ejes, color_curva = _COLORES[modo]

    figura = Figure(figsize=(2.5, 1.22), dpi=220)
    figura.patch.set_alpha(0.0)
    ejes = figura.add_axes([0, 0, 1, 1])
    ejes.set_xlim(0, 1)
    ejes.set_ylim(0, 1)
    ejes.axis("off")
    ejes.patch.set_alpha(0.0)

    for ancho, alto, transparencia in [(0.98, 0.95, 0.20), (0.82, 0.78, 0.30), (0.62, 0.60, 0.45)]:
        ejes.add_patch(Ellipse((0.52, 0.52), ancho, alto, color=color_nube, alpha=transparencia, linewidth=0))

    flecha = dict(arrowstyle="-|>", color=color_ejes, lw=1.6, shrinkA=0, shrinkB=0)
    ejes.annotate("", xy=(0.16, 0.90), xytext=(0.16, 0.14), arrowprops=flecha)
    ejes.annotate("", xy=(0.93, 0.14), xytext=(0.16, 0.14), arrowprops=flecha)
    ejes.text(0.115, 0.90, "y", color=color_ejes, fontsize=7, style="italic", ha="center", va="center")
    ejes.text(0.93, 0.07, "x", color=color_ejes, fontsize=7, style="italic", ha="center", va="center")

    t = np.linspace(-1.5, 1.6, 200)
    y = 0.6 * (t ** 3 - 1.2 * t)
    ejes.plot(0.20 + (t + 1.5) / 3.1 * 0.70, 0.46 + 0.28 * y, color=color_curva, linewidth=2.6, solid_capstyle="round")

    memoria = io.BytesIO()
    figura.savefig(memoria, format="png", transparent=True)
    memoria.seek(0)
    _cache[modo] = base64.b64encode(memoria.read()).decode("utf-8")
    return _cache[modo]
