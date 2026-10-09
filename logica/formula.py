"""Tipografía matemática real (superíndices, fracciones, etc.) para la
interfaz, sin depender de una instalación de LaTeX.

matplotlib trae su propio motor de tipeo matemático ("mathtext"): entiende
un subconjunto de LaTeX (^, _, \\frac, \\sqrt, \\sin, ...) y lo dibuja con
glifos reales. Aquí lo usamos para renderizar una fórmula sola, recortada,
como imagen PNG con fondo transparente — no para graficar.
"""

import base64
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


import sympy as sp


_cache = {}


def renderizar_formula(latex, color="#0F172A", fontsize=20):
    """Convierte una expresión en formato LaTeX/mathtext a imagen PNG (base64).

    Cachea por (latex, color, fontsize): las etiquetas de esquina (d/dx,
    d²/dx²) son iguales en cada resolución, no hace falta re-dibujarlas.
    """
    clave = (latex, color, fontsize)
    if clave in _cache:
        return _cache[clave]

    try:
        fig = plt.figure(figsize=(0.1, 0.1))
        fig.patch.set_alpha(0.0)
        fig.text(0, 0, f"${latex}$", fontsize=fontsize, color=color)

        buf = io.BytesIO()
        fig.savefig(
            buf, format="png", transparent=True,
            bbox_inches="tight", pad_inches=0.04, dpi=200,
        )
        plt.close(fig)
        buf.seek(0)
        resultado = base64.b64encode(buf.read()).decode("utf-8")
        _cache[clave] = resultado
        return resultado
    except Exception:
        plt.close("all")
        return ""


def renderizar_matriz(matriz, prefijo="H = ", color="#0F172A", fontsize=15):
    """Renderiza una matriz sympy como imagen PNG (base64) con corchetes
    y tipografía matemática en cada celda, sin requerir entornos LaTeX."""
    clave = (str(matriz), prefijo, color, fontsize)
    if clave in _cache:
        return _cache[clave]

    try:
        filas = matriz.rows if hasattr(matriz, "rows") else len(matriz)
        cols = matriz.cols if hasattr(matriz, "cols") else (len(matriz[0]) if filas > 0 else 0)
        if filas == 0 or cols == 0:
            return ""

        elementos = []
        for i in range(filas):
            fila_vals = []
            for j in range(cols):
                val = matriz[i, j] if hasattr(matriz, "__getitem__") else matriz[i][j]
                fila_vals.append(sp.latex(val))
            elementos.append(fila_vals)

        ancho = max(1.8, cols * 0.95 + (0.9 if prefijo else 0.4))
        alto = max(0.9, filas * 0.6)
        fig, ax = plt.subplots(figsize=(ancho, alto), dpi=200)
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(0.0)
        ax.axis("off")

        x_inicio = 0.05
        if prefijo:
            prefijo_tex = prefijo.replace(" ", r"\ ")
            ax.text(x_inicio, 0.5, f"${prefijo_tex}$", fontsize=fontsize, color=color, va="center", ha="left")
            x_inicio += 0.28 if cols > 1 else 0.35

        x_izq = x_inicio
        x_der = 0.95

        col_xs = [x_izq + 0.06 + j * ((x_der - x_izq - 0.12) / max(1, cols - 1)) for j in range(cols)] if cols > 1 else [(x_izq + x_der) / 2]
        row_ys = [0.80 - i * (0.60 / max(1, filas - 1)) for i in range(filas)] if filas > 1 else [0.5]

        for i in range(filas):
            for j in range(cols):
                ax.text(col_xs[j], row_ys[i], f"${elementos[i][j]}$", fontsize=fontsize, color=color, va="center", ha="center")

        y_sup = max(row_ys) + 0.14
        y_inf = min(row_ys) - 0.14
        d = 0.03
        ax.plot([x_izq + d, x_izq, x_izq, x_izq + d], [y_sup, y_sup, y_inf, y_inf], color=color, lw=1.5)
        ax.plot([x_der - d, x_der, x_der, x_der - d], [y_sup, y_sup, y_inf, y_inf], color=color, lw=1.5)

        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)

        buf = io.BytesIO()
        fig.savefig(buf, format="png", transparent=True, bbox_inches="tight", pad_inches=0.04, dpi=200)
        plt.close(fig)
        buf.seek(0)
        resultado = base64.b64encode(buf.read()).decode("utf-8")
        _cache[clave] = resultado
        return resultado
    except Exception:
        plt.close("all")
        return ""
