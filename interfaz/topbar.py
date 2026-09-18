"""Barra superior: migas de pan a la izquierda; selector de tema y usuario a la derecha."""

import libreria_grafica_hugo as ft

from . import iconos, tema
from .componentes import icono


def _miga(etiqueta, destino, es_ultima, al_navegar):
    texto = ft.Text(
        etiqueta,
        size=13.5,
        weight=ft.FontWeight.BOLD if es_ultima else ft.FontWeight.NORMAL,
        color=tema.TEXTO if es_ultima else tema.TEXTO_SUAVE,
    )
    if destino is None:
        return texto
    return ft.Container(
        content=texto,
        ink=True,
        border_radius=4,
        padding=ft.Padding.symmetric(vertical=2, horizontal=2),
        on_click=lambda e: al_navegar(destino),
    )


def _migas(migas, al_navegar):
    controles = [icono(iconos.INICIO, size=16, color=tema.ACENTO)]
    for indice in range(len(migas)):
        etiqueta, destino = migas[indice]
        es_ultima = indice == len(migas) - 1
        if indice > 0:
            controles.append(icono(iconos.EXPANDIR_DERECHA, size=14, color=tema.TEXTO_SUAVE))
        controles.append(_miga(etiqueta, destino, es_ultima, al_navegar))
    return ft.Row(controls=controles, spacing=6, wrap=True, run_spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER)


def _boton_de_modo(nombre_icono, seleccionado, al_elegir):
    return ft.Container(
        content=icono(nombre_icono, size=16, color=tema.ACENTO if seleccionado else tema.TEXTO_SUAVE),
        width=32,
        height=28,
        alignment=ft.Alignment(0, 0),
        bgcolor=tema.AZUL_CLARO if seleccionado else None,
        border_radius=999,
        ink=True,
        on_click=al_elegir,
    )


def _selector_de_tema(modo, al_cambiar_modo):
    return ft.Container(
        content=ft.Row(
            controls=[
                _boton_de_modo(iconos.SOL, modo == "claro", lambda e: al_cambiar_modo("claro")),
                _boton_de_modo(iconos.LUNA, modo == "oscuro", lambda e: al_cambiar_modo("oscuro")),
            ],
            spacing=2,
        ),
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=999,
        padding=ft.Padding.all(3),
    )


def _avatar():
    return ft.Container(
        content=icono(iconos.PERSONA, size=17, color=tema.TEXTO_INVERSO),
        width=34,
        height=34,
        alignment=ft.Alignment(0, 0),
        bgcolor=tema.AVATAR,
        border_radius=999,
    )


def build_topbar(migas, al_navegar, modo, al_cambiar_modo):
    return ft.Row(
        controls=[
            ft.Container(content=_migas(migas, al_navegar), expand=True),
            _selector_de_tema(modo, al_cambiar_modo),
            _avatar(),
        ],
        spacing=12,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )
