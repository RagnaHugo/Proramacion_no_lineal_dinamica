"""Vista: página de aterrizaje "Funciones de varias variables" — presenta
los dos subgrupos (sin restricciones / con restricciones) y el único
método disponible en cada uno, con acceso directo a resolverlo.
"""

import libreria_grafica_hugo as ft

from logica.graficador import ASPECTO_FIGURA_2V, ilustracion_superficie_decorativa

from . import iconos, tema
from .componentes import icono

COL_MITAD = {"xs": 12, "md": 6}

# Colores de inicio/fin de los íconos con degradado (no hay un "azul claro
# intenso" ni "morado intenso" en tema.py — esos tonos son solo para fondos
# muy pálidos — así que el degradado de los íconos se arma acá, aparte).
_DEGRADADO_AZUL = ("#5B9CFB", tema.PRIMARIO)
_DEGRADADO_MORADO = ("#A480F2", tema.MORADO)


def _icono_degradado(nombre_icono, caja, tamano, colores):
    """Ícono blanco sobre una caja redondeada con degradado diagonal."""
    return ft.Container(
        content=icono(nombre_icono, size=tamano, color=ft.Colors.WHITE),
        width=caja,
        height=caja,
        border_radius=caja * 0.4,
        alignment=ft.Alignment(0, 0),
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=list(colores),
        ),
    )


def _ilustracion_3d(alto):
    """Miniatura decorativa de una superficie 3D (no es el resultado de
    ningún método — solo ambienta la portada, como el resto del tema de
    "Funciones de varias variables")."""
    return ft.Container(
        content=ft.Image(src=ilustracion_superficie_decorativa(), fit=ft.BoxFit.CONTAIN),
        width=alto * ASPECTO_FIGURA_2V,
        height=alto,
    )


def _tarjeta_metodo(nombre_icono, titulo, descripcion, color, colores_degradado, on_click):
    return ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=10,
        padding=ft.Padding.all(14),
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        _icono_degradado(nombre_icono, 36, 18, colores_degradado),
                        ft.Text(titulo, size=14.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO, expand=True),
                    ],
                    spacing=10,
                ),
                ft.Text(descripcion, size=12.5, color=tema.TEXTO_SUAVE),
                ft.Container(
                    content=ft.Row(
                        controls=[
                            icono(iconos.RESOLVER, size=14, color=tema.TEXTO_INVERSO),
                            ft.Text("Explorar método", size=13, weight=ft.FontWeight.BOLD, color=tema.TEXTO_INVERSO),
                        ],
                        spacing=6,
                        tight=True,
                    ),
                    bgcolor=color,
                    border_radius=8,
                    padding=ft.Padding.symmetric(vertical=10, horizontal=14),
                    ink=True,
                    on_click=on_click,
                ),
            ],
            spacing=10,
        ),
    )


def _tarjeta_grupo(nombre_icono, titulo, descripcion, color, color_fondo, colores_degradado, metodo, tip):
    return ft.Container(
        col=COL_MITAD,
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(20),
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        _icono_degradado(nombre_icono, 52, 26, colores_degradado),
                        ft.Column(
                            controls=[
                                ft.Text(titulo, size=18, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                                ft.Text(descripcion, size=12.5, color=tema.TEXTO_SUAVE),
                            ],
                            spacing=2,
                            expand=True,
                        ),
                    ],
                    spacing=14,
                ),
                ft.Container(height=4),
                ft.Text("MÉTODO DISPONIBLE", size=11, weight=ft.FontWeight.BOLD, color=tema.TEXTO_SUAVE),
                metodo,
                ft.Container(
                    bgcolor=color_fondo,
                    border_radius=10,
                    padding=ft.Padding.all(12),
                    content=ft.Row(
                        controls=[
                            icono(iconos.IDEA, size=16, color=color),
                            ft.Text(tip, size=12, color=tema.TEXTO, expand=True),
                        ],
                        spacing=10,
                    ),
                ),
            ],
            spacing=12,
        ),
    )


def build_varias_variables_view(navegar_a):
    encabezado = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(18),
        content=ft.Row(
            controls=[
                _icono_degradado(iconos.LOGO, 52, 26, _DEGRADADO_AZUL),
                ft.Column(
                    controls=[
                        ft.Text("Funciones de varias variables", size=20, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                        ft.Text(
                            "Análisis y optimización de funciones de varias variables mediante "
                            "métodos analíticos y numéricos.",
                            size=13,
                            color=tema.TEXTO_SUAVE,
                        ),
                    ],
                    spacing=3,
                    expand=True,
                ),
                _ilustracion_3d(90),
            ],
            spacing=16,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    tarjeta_sin_restricciones = _tarjeta_grupo(
        iconos.TENDENCIA,
        "Sin restricciones",
        "Optimización de funciones de varias variables sin limitaciones en el dominio.",
        tema.PRIMARIO,
        tema.AZUL_CLARO,
        _DEGRADADO_AZUL,
        _tarjeta_metodo(
            iconos.TENDENCIA,
            "Método de la gradiente",
            "Utiliza la dirección del gradiente para encontrar el punto óptimo de la función.",
            tema.PRIMARIO,
            _DEGRADADO_AZUL,
            lambda e: navegar_a("gradiente"),
        ),
        "Se analiza el gradiente, el Hessiano y se clasifica el punto como mínimo, máximo o punto de silla.",
    )

    tarjeta_con_restricciones = _tarjeta_grupo(
        iconos.RED,
        "Con restricciones",
        "Optimización de funciones de varias variables sujetas a restricciones de igualdad.",
        tema.MORADO,
        tema.MORADO_CLARO,
        _DEGRADADO_MORADO,
        _tarjeta_metodo(
            iconos.RED,
            "Multiplicadores de Lagrange",
            "Transforma el problema con restricciones en uno sin restricciones mediante el Lagrangiano.",
            tema.MORADO,
            _DEGRADADO_MORADO,
            lambda e: navegar_a("lagrange"),
        ),
        "Se construye el Lagrangiano, se resuelve el sistema de ecuaciones y se analiza la Hessiana orlada.",
    )

    tarjeta_objetivo = ft.Container(
        bgcolor=tema.AZUL_CLARO,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(18),
        content=ft.Row(
            controls=[
                ft.Container(
                    content=icono(iconos.NEWTON, size=22, color=tema.PRIMARIO),
                    bgcolor=tema.TARJETA,
                    padding=ft.Padding.all(10),
                    border_radius=10,
                ),
                ft.Column(
                    controls=[
                        ft.Text("Objetivo", size=14.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                        ft.Text(
                            "Encontrar el punto óptimo (máximo, mínimo o punto de silla) de una función "
                            "de varias variables, considerando o no restricciones, según el método aplicado.",
                            size=12.5,
                            color=tema.TEXTO_SUAVE,
                        ),
                    ],
                    spacing=2,
                    expand=True,
                ),
                _ilustracion_3d(60),
            ],
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    return [
        encabezado,
        ft.ResponsiveRow(
            controls=[tarjeta_sin_restricciones, tarjeta_con_restricciones],
            spacing=16,
            run_spacing=16,
        ),
        tarjeta_objetivo,
    ]
