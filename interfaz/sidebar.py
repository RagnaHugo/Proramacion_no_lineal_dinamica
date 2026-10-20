"""Barra lateral fija: marca, árbol de navegación y frase inferior.

El árbol sale de navegacion.ARBOL. Los grupos se abren y cierran con su
flecha; lo que el usuario abrió o cerró se recuerda en ESTADO_GRUPOS porque
cada navegación reconstruye la pantalla completa. Al empezar, los grupos
están comprimidos y solo se abre el que contiene la página actual.
"""

import libreria_grafica_hugo as ft

from . import iconos, navegacion, tema
from .componentes import icono

ANCHO = 300

# etiqueta del grupo -> True (abierto) / False (cerrado), solo si el usuario lo cambió
ESTADO_GRUPOS = {}


def _marca():
    return ft.Row(
        controls=[
            ft.Container(
                content=icono(iconos.LOGO, size=26, color=tema.SIDEBAR_ACTIVO),
                width=46,
                height=46,
                alignment=ft.Alignment(0, 0),
                border=ft.Border.all(1.5, tema.SIDEBAR_ACTIVO),
                border_radius=12,
            ),
            ft.Column(
                controls=[
                    ft.Text("PNL y Dinámica", size=22, weight=ft.FontWeight.BOLD, color=tema.SIDEBAR_TEXTO),
                    ft.Text("Optimización y Análisis", size=14, color=tema.SIDEBAR_TEXTO_SUAVE),
                ],
                spacing=0,
            ),
        ],
        spacing=12,
    )


def _texto(etiqueta, tamano, activo, negrita=False):
    return ft.Text(
        etiqueta,
        size=tamano,
        color=tema.SIDEBAR_TEXTO,
        weight=ft.FontWeight.BOLD if (activo or negrita) else ft.FontWeight.NORMAL,
        expand=True,
    )


def _hoja(nodo, nivel, activo, al_navegar, atenuado):
    """Página a la que se puede ir. En el nivel 0 lleva ícono; más adentro, un punto."""
    es_activa = nodo["id"] == activo

    if nivel == 0:
        adorno = icono(nodo["icono"], size=22, color=tema.SIDEBAR_TEXTO if es_activa else tema.SIDEBAR_ICONO)
        tamano = 14.5
        relleno = ft.Padding.symmetric(vertical=11, horizontal=12)
    else:
        adorno = ft.Container(
            width=6,
            height=6,
            border_radius=3,
            bgcolor=tema.SIDEBAR_TEXTO if es_activa else tema.SIDEBAR_ACTIVO,
        )
        tamano = 12.5
        relleno = ft.Padding.symmetric(vertical=8, horizontal=8)

    borde_izquierdo = None
    if es_activa and nivel == 0:
        borde_izquierdo = ft.Border(left=ft.BorderSide(3, "#8DB4FF"))

    return ft.Container(
        content=ft.Row(controls=[adorno, _texto(nodo["etiqueta"], tamano, es_activa)], spacing=10),
        bgcolor=tema.SIDEBAR_ACTIVO if es_activa else None,
        border=borde_izquierdo,
        border_radius=6,
        padding=relleno,
        ink=not atenuado,
        opacity=0.55 if atenuado else 1.0,
        tooltip="Próximamente" if atenuado else None,
        on_click=None if atenuado else (lambda e: al_navegar(nodo["id"])),
    )


def _grupo(nodo, nivel, activo, al_navegar, al_refrescar, atenuado):
    """Encabezado con flecha + los hijos (visibles solo si el grupo está abierto).

    El título navega a la página del grupo (su "destino", ej. la portada
    "Funciones de varias variables"); la flecha, aparte, solo abre o cierra
    la lista de hijos — son dos áreas clicables independientes para no
    perder ninguna de las dos acciones."""
    etiqueta = nodo["etiqueta"]
    abierto = ESTADO_GRUPOS.get(etiqueta)
    if abierto is None:
        abierto = navegacion.contiene_pagina(nodo, activo)
    atenuado_aqui = atenuado or nodo.get("proximamente", False)

    def alternar(e):
        ESTADO_GRUPOS[etiqueta] = not abierto
        al_refrescar()

    def navegar_al_grupo(e):
        al_navegar(nodo["destino"])

    controles_fila = []
    if "icono" in nodo:
        tamano_icono = 22 if nivel == 0 else 18
        controles_fila.append(icono(nodo["icono"], size=tamano_icono, color=tema.SIDEBAR_ICONO))

    if nodo.get("proximamente", False):
        titulo = ft.Column(
            controls=[
                _texto(etiqueta, 14.5 if nivel == 0 else 13.5, activo=False, negrita=True),
                ft.Text("Próximamente", size=10.5, italic=True, color=tema.SIDEBAR_TEXTO_SUAVE),
            ],
            spacing=0,
            expand=True,
        )
    else:
        titulo = _texto(etiqueta, 14.5 if nivel == 0 else (13.5 if nivel == 1 else 13), activo=False, negrita=nivel < 2)
    controles_fila.append(titulo)

    tiene_pagina_propia = bool(nodo.get("destino")) and not atenuado_aqui

    titulo_click = ft.Container(
        content=ft.Row(controls=controles_fila, spacing=8),
        expand=True,
        padding=ft.Padding.symmetric(vertical=9),
        border_radius=6,
        ink=tiene_pagina_propia,
        tooltip="Ir a esta página" if tiene_pagina_propia else None,
        on_click=navegar_al_grupo if tiene_pagina_propia else None,
    )

    flecha = iconos.EXPANDIR_ARRIBA if abierto else iconos.EXPANDIR_ABAJO
    boton_flecha = ft.Container(
        content=icono(flecha, size=16, color=tema.SIDEBAR_TEXTO_SUAVE),
        padding=ft.Padding.all(9),
        border_radius=6,
        ink=not atenuado_aqui,
        tooltip="Mostrar/ocultar" if not atenuado_aqui else None,
        on_click=None if atenuado_aqui else alternar,
    )

    encabezado = ft.Container(
        content=ft.Row(
            controls=[titulo_click, boton_flecha],
            spacing=4,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        border_radius=6,
        padding=ft.Padding.symmetric(vertical=3, horizontal=12 if nivel == 0 else 8),
        opacity=0.6 if atenuado_aqui else 1.0,
        on_click=alternar if (not tiene_pagina_propia and not atenuado_aqui) else None,
    )

    controles = [encabezado]
    if abierto:
        hijos = []
        for hijo in nodo["hijos"]:
            hijos.append(_nodo(hijo, nivel + 1, activo, al_navegar, al_refrescar, atenuado_aqui))
        controles.append(
            ft.Container(
                content=ft.Column(controls=hijos, spacing=2),
                margin=ft.Margin.only(left=12),
                padding=ft.Padding.only(left=4),
                border=ft.Border(left=ft.BorderSide(1, tema.SIDEBAR_BORDE)),
            )
        )
    return ft.Column(controls=controles, spacing=2)


def _nodo(nodo, nivel, activo, al_navegar, al_refrescar, atenuado):
    if "hijos" in nodo:
        return _grupo(nodo, nivel, activo, al_navegar, al_refrescar, atenuado)
    return _hoja(nodo, nivel, activo, al_navegar, atenuado)


def _frase_inferior():
    return ft.Column(
        controls=[
            ft.Text(navegacion.FRASE_INFERIOR, size=12, italic=True, color=tema.SIDEBAR_TEXTO_SUAVE),
            ft.Container(width=38, height=2, bgcolor=tema.SIDEBAR_ACTIVO, border_radius=2),
        ],
        spacing=10,
    )


def build_sidebar(activo, al_navegar, al_refrescar):
    nodos = []
    for nodo in navegacion.ARBOL:
        nodos.append(_nodo(nodo, 0, activo, al_navegar, al_refrescar, False))

    return ft.Container(
        width=ANCHO,
        bgcolor=tema.SIDEBAR,
        padding=ft.Padding.only(left=14, right=14, top=22, bottom=22),
        content=ft.Column(
            controls=[
                _marca(),
                ft.Container(height=22),
                ft.Column(controls=nodos, spacing=4, scroll=ft.ScrollMode.AUTO, expand=True),
                ft.Container(height=14),
                _frase_inferior(),
            ],
            spacing=0,
            expand=True,
        ),
    )
