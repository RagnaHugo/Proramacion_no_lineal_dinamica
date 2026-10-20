"""Armazón de la app: barra lateral + barra superior + área de contenido.

Cada navegación reconstruye el shell completo (page.clean + page.add) en
vez de mutar controles ya montados: es el mismo patrón simple usado en
toda la app y evita mantener estado de widgets vivos entre vistas.
"""

import libreria_grafica_hugo as ft

from . import navegacion, tema
from .aurea_view import build_aurea_view
from .componentes import envoltura_contenido
from .concavas_view import build_concavas_view
from .gradiente_view import build_gradiente_view
from .informacion_view import build_informacion_view
from .inicio_view import build_inicio_view
from .lagrange_view import build_lagrange_view
from .newton_view import build_newton_view
from .pnl_view import build_pnl_view
from .sidebar import build_sidebar
from .topbar import build_topbar
from .varias_variables_view import build_varias_variables_view

# Páginas que se visitaron antes de la actual, para el botón "Volver".
historial = []


def build_shell(page: ft.Page, activo="inicio", precarga=None):
    """`precarga` es un diccionario con datos para llenar el formulario del
    método al que se navega (lo usa el "Ejemplo rápido")."""
    page.bgcolor = tema.FONDO
    page.theme_mode = ft.ThemeMode.DARK if tema.MODO == "oscuro" else ft.ThemeMode.LIGHT

    def navegar_a(destino, datos=None, guardar_historial=True):
        if guardar_historial and destino != activo:
            historial.append(activo)
        page.clean()
        page.add(build_shell(page, activo=destino, precarga=datos))

    def refrescar():
        page.clean()
        page.add(build_shell(page, activo=activo, precarga=precarga))

    def volver():
        destino = historial.pop() if historial else "inicio"
        navegar_a(destino, guardar_historial=False)

    def cambiar_modo(modo):
        tema.aplicar_modo(modo)
        refrescar()

    barra = build_sidebar(activo, al_navegar=navegar_a, al_refrescar=refrescar)
    topbar = build_topbar(navegacion.migas_de_pan(activo), navegar_a, tema.MODO, cambiar_modo)

    if activo == "concavas":
        controles = build_concavas_view(page, navegar_a, volver)
    elif activo == "criterio":
        controles = build_pnl_view(page, precarga)
    elif activo == "razon_dorada":
        controles = build_aurea_view(page, precarga)
    elif activo == "newton":
        controles = build_newton_view(page, precarga)
    elif activo == "gradiente":
        controles = build_gradiente_view(page, precarga)
    elif activo == "lagrange":
        controles = build_lagrange_view(page, precarga)
    elif activo == "varias_variables":
        controles = build_varias_variables_view(navegar_a)
    elif activo == "informacion":
        controles = build_informacion_view()
    else:
        controles = build_inicio_view(lambda e: navegar_a("concavas"))

    return ft.Row(
        controls=[barra, envoltura_contenido([topbar] + controles)],
        spacing=0,
        expand=True,
    )
