"""Vista: Inicio — banner del proyecto, bienvenida y acceso a los módulos."""

import libreria_grafica_hugo as ft

from . import datos_proyecto, iconos, tema
from .componentes import icono, tarjeta_modulo


def _insignia_integrante(nombre):
    """Nombre de un integrante, como pastilla pequeña dentro del banner."""
    return ft.Container(
        content=ft.Row(
            controls=[
                icono(iconos.PERSONA, size=13, color=tema.PRIMARIO),
                ft.Text(nombre, size=12, color=tema.TEXTO),
            ],
            spacing=6,
            tight=True,
        ),
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=999,
        padding=ft.Padding.symmetric(vertical=5, horizontal=12),
    )


def _banner_proyecto():
    """Presentación del proyecto (universidad, curso, docente, integrantes)
    como un banner arriba de todo, en vez de una tarjeta perdida al fondo
    de la barra lateral. El detalle completo sigue en "Información"."""
    integrantes = ft.Row(
        controls=[_insignia_integrante(nombre) for nombre in datos_proyecto.INTEGRANTES],
        spacing=8,
        wrap=True,
        run_spacing=8,
    )

    logo = ft.Container(
        content=ft.Image(src=datos_proyecto.LOGO, width=76, height=76, fit=ft.BoxFit.CONTAIN),
        bgcolor=tema.TARJETA,
        border_radius=999,
        padding=ft.Padding.all(10),
    )

    textos = ft.Column(
        controls=[
            ft.Text(datos_proyecto.UNIVERSIDAD, size=18, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
            ft.Text(f"{datos_proyecto.FACULTAD}  ·  {datos_proyecto.CURSO}", size=13, color=tema.TEXTO_SUAVE),
            ft.Text(f"Docente: {datos_proyecto.DOCENTE}  ·  {datos_proyecto.ANIO}", size=13, color=tema.TEXTO_SUAVE),
            ft.Container(height=6),
            integrantes,
        ],
        spacing=4,
    )

    return ft.Container(
        bgcolor=tema.TARJETA_MORADA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=16,
        padding=ft.Padding.all(20),
        content=ft.ResponsiveRow(
            controls=[
                ft.Container(col={"xs": 12, "sm": 2}, content=logo, alignment=ft.Alignment(0, 0)),
                ft.Container(col={"xs": 12, "sm": 10}, content=textos),
            ],
            spacing=16,
            run_spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def build_inicio_view(on_pnl):
    bienvenida = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(20),
        content=ft.Column(
            controls=[
                ft.Text("Bienvenido", size=16, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
                ft.Text(
                    "Esta herramienta ha sido desarrollada como parte del curso de "
                    "Programación No Lineal y Dinámica.",
                    size=13,
                    color=tema.TEXTO_SUAVE,
                ),
            ],
            spacing=6,
        ),
    )

    pregunta = ft.Text("¿Qué desea explorar?", size=15, weight=ft.FontWeight.BOLD, color=tema.TEXTO)

    tarjetas = ft.Row(
        controls=[
            tarjeta_modulo("PNL", "Programación No Lineal", on_pnl, activa=True),
            tarjeta_modulo("Dinámica", "Modelos", None, deshabilitada=True, etiqueta="Próximamente"),
        ],
        spacing=20,
        wrap=True,
        run_spacing=20,
    )

    return [_banner_proyecto(), bienvenida, pregunta, tarjetas]
