"""Barra lateral persistente: logo, navegación y datos del proyecto."""

import libreria_grafica_hugo as ft

from . import datos_proyecto, iconos, tema
from .componentes import icono

ANCHO = 270


def _item_nav(nombre_icono, texto, on_click, activo=False, deshabilitado=False, etiqueta=None):
    controles = [
        icono(nombre_icono, size=22, color=tema.SIDEBAR_TEXTO if activo else tema.SIDEBAR_TEXTO_SUAVE),
        ft.Text(
            texto,
            size=17,
            weight=ft.FontWeight.BOLD if activo else ft.FontWeight.NORMAL,
            color=tema.SIDEBAR_TEXTO if activo else tema.SIDEBAR_TEXTO_SUAVE,
        ),
    ]
    if etiqueta:
        controles.append(ft.Container(expand=True))
        controles.append(
            ft.Text(etiqueta, size=11, color=tema.SIDEBAR_TEXTO_SUAVE, italic=True)
        )

    return ft.Container(
        content=ft.Row(controles, spacing=12),
        bgcolor=tema.PRIMARIO if activo else None,
        border_radius=0,  # es un botón de navegación: esquinas rectas
        padding=ft.Padding.symmetric(vertical=12, horizontal=14),
        ink=not deshabilitado,
        opacity=0.5 if deshabilitado else 1.0,
        on_click=None if deshabilitado else on_click,
    )


def _item_nav_hijo(nombre_icono, texto, on_click, activo=False):
    """Item de submenú, indentado bajo su grupo padre (ver `_grupo_nav`)."""
    return ft.Container(
        content=ft.Row(
            controls=[
                icono(nombre_icono, size=18, color=tema.SIDEBAR_TEXTO if activo else tema.SIDEBAR_TEXTO_SUAVE),
                ft.Text(
                    texto,
                    size=15,
                    weight=ft.FontWeight.BOLD if activo else ft.FontWeight.NORMAL,
                    color=tema.SIDEBAR_TEXTO if activo else tema.SIDEBAR_TEXTO_SUAVE,
                ),
            ],
            spacing=10,
        ),
        bgcolor=tema.PRIMARIO if activo else None,
        border_radius=0,
        padding=ft.Padding.only(left=38, top=10, right=14, bottom=10),
        ink=True,
        on_click=on_click,
    )


def _grupo_nav(nombre_icono, texto, on_click_encabezado, hijos, expandido):
    """Item de menú expandible: un encabezado y una lista de hijos
    (métodos del mismo módulo) que se muestran solo si `expandido` es True.

    El encabezado se marca "activo" cuando el grupo está expandido, ya que
    eso significa que uno de sus hijos es la vista actual.
    """
    flecha = iconos.EXPANDIR_ABAJO if expandido else iconos.EXPANDIR_DERECHA

    encabezado = ft.Container(
        content=ft.Row(
            controls=[
                icono(nombre_icono, size=22, color=tema.SIDEBAR_TEXTO if expandido else tema.SIDEBAR_TEXTO_SUAVE),
                ft.Text(
                    texto,
                    size=17,
                    weight=ft.FontWeight.BOLD if expandido else ft.FontWeight.NORMAL,
                    color=tema.SIDEBAR_TEXTO if expandido else tema.SIDEBAR_TEXTO_SUAVE,
                    expand=True,
                ),
                icono(flecha, size=16, color=tema.SIDEBAR_TEXTO_SUAVE),
            ],
            spacing=12,
        ),
        border_radius=0,
        padding=ft.Padding.symmetric(vertical=12, horizontal=14),
        ink=True,
        on_click=on_click_encabezado,
    )

    controles_grupo = [encabezado]
    if expandido:
        controles_grupo.extend(hijos)

    return ft.Column(controls=controles_grupo, spacing=2)


def _tarjeta_proyecto():
    integrantes = ft.Column(
        controls=[
            ft.Row(
                [
                    icono(iconos.PERSONA, size=16, color=tema.PRIMARIO),
                    ft.Text(nombre, size=15, color=tema.SIDEBAR_TEXTO, expand=True),
                ],
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.START,
            )
            for nombre in datos_proyecto.INTEGRANTES
        ],
        spacing=8,
    )

    return ft.Container(
        bgcolor=tema.SIDEBAR_TARJETA,
        border=ft.Border.all(1, tema.SIDEBAR_BORDE),
        border_radius=14,
        padding=ft.Padding.all(16),
        content=ft.Column(
            controls=[
                ft.Row(
                    [ft.Image(src=datos_proyecto.LOGO, width=72, height=72, fit=ft.BoxFit.CONTAIN)],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Container(height=12),
                ft.Text(f"Curso: {datos_proyecto.CURSO}", size=14, color=tema.SIDEBAR_TEXTO_SUAVE),
                ft.Text(f"Docente: {datos_proyecto.DOCENTE}", size=14, color=tema.SIDEBAR_TEXTO_SUAVE),
                ft.Container(height=10),
                ft.Text("INTEGRANTES", size=13, weight=ft.FontWeight.BOLD, color=tema.SIDEBAR_TEXTO_SUAVE),
                integrantes,
                ft.Container(height=10),
                ft.Text(f"Año: {datos_proyecto.ANIO}", size=13, color=tema.SIDEBAR_TEXTO_SUAVE),
            ],
            spacing=6,
        ),
    )


def build_sidebar(activo, on_inicio, on_pnl, on_newton, on_aurea, on_informacion):
    logo = ft.Row(
        controls=[
            icono(iconos.LOGO, size=34, color=tema.PRIMARIO),
            ft.Column(
                controls=[
                    ft.Text("PNL", size=21, weight=ft.FontWeight.BOLD, color=tema.SIDEBAR_TEXTO),
                    ft.Text("y Dinámica", size=13, color=tema.SIDEBAR_TEXTO_SUAVE),
                ],
                spacing=0,
            ),
        ],
        spacing=12,
    )

    grupo_pnl_expandido = activo in ("pnl", "newton", "aurea")

    navegacion = ft.Column(
        controls=[
            _item_nav(iconos.INICIO, "Inicio", on_inicio, activo=activo == "inicio"),
            _grupo_nav(
                iconos.PNL, "f(x)  PNL",
                on_click_encabezado=on_pnl,
                expandido=grupo_pnl_expandido,
                hijos=[
                    _item_nav_hijo(iconos.CLASIFICACION, "Criterio 2ª derivada", on_pnl, activo=activo == "pnl"),
                    _item_nav_hijo(iconos.NEWTON, "Newton-Raphson", on_newton, activo=activo == "newton"),
                    _item_nav_hijo(iconos.AUREA, "Sección áurea", on_aurea, activo=activo == "aurea"),
                ],
            ),
            _item_nav(iconos.DINAMICA, "Dinámica", None, deshabilitado=True, etiqueta="Próximamente"),
            _item_nav(iconos.INFORMACION, "Información", on_informacion, activo=activo == "informacion"),
        ],
        spacing=4,
    )

    return ft.Container(
        width=ANCHO,
        bgcolor=tema.SIDEBAR,
        border=ft.Border(right=ft.BorderSide(1, tema.SIDEBAR_BORDE)),
        padding=ft.Padding.all(20),
        content=ft.Column(
            controls=[
                logo,
                ft.Container(height=24),
                navegacion,
                ft.Container(height=32),
                _tarjeta_proyecto(),
            ],
            spacing=0,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
    )
