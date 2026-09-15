"""Widgets reutilizables entre vistas (inicio, módulos, etc.)."""

import libreria_grafica_hugo as ft

from logica.graficador import graficar_funcion, rango_visible
from logica.parser import interpretar_funcion

from . import iconos, tema

BORDE_RECTO = ft.RoundedRectangleBorder(radius=0)


def icono(nombre, size=18, color=None):
    """Icono SVG (recursos/iconos/<nombre>.svg, ver interfaz/iconos.py).

    El archivo se pinta con `color` vía color_blend_mode (SRC_IN), así el
    mismo .svg sirve para cualquier color sin tener que duplicar archivos.
    """
    return ft.Image(
        src=f"iconos/{nombre}.svg",
        width=size,
        height=size,
        color=color or tema.TEXTO_SUAVE,
        color_blend_mode=ft.BlendMode.SRC_IN,
        fit=ft.BoxFit.CONTAIN,
    )


def tarjeta_modulo(titulo, subtitulo, on_click, activa=False, deshabilitada=False, etiqueta=None):
    """Tarjeta clicable (botón grande) usada en Inicio para entrar a un módulo.

    `activa=True` la resalta con el color principal.
    `deshabilitada=True` la atenúa y desactiva el click (ej. "Próximamente").
    `etiqueta` agrega un texto pequeño extra (ej. "Próximamente").
    Es un botón: esquinas rectas, sin border_radius.
    """
    color_titulo = tema.TEXTO_INVERSO if activa else tema.TEXTO
    color_subtitulo = tema.TEXTO_INVERSO if activa else tema.TEXTO_SUAVE

    controles_texto = [
        ft.Text(titulo, size=28, weight=ft.FontWeight.BOLD, color=color_titulo, text_align=ft.TextAlign.CENTER),
        ft.Text(subtitulo, size=12, color=color_subtitulo, text_align=ft.TextAlign.CENTER),
    ]
    if etiqueta:
        controles_texto.append(insignia(etiqueta, tema.TEXTO_SUAVE))

    contenido = ft.Column(
        controls=controles_texto,
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=6,
    )

    estilo = {}
    if activa:
        estilo["bgcolor"] = tema.PRIMARIO
    else:
        estilo["bgcolor"] = tema.TARJETA
        estilo["border"] = ft.Border.all(1, tema.BORDE)

    return ft.Container(
        content=contenido,
        width=200,
        height=140,
        border_radius=0,
        padding=ft.Padding.all(16),
        ink=not deshabilitada,
        opacity=0.55 if deshabilitada else 1.0,
        on_click=None if deshabilitada else on_click,
        **estilo,
    )


def insignia(texto, color):
    """Etiqueta pequeña tipo 'pill' (ej. estado, conteo, clasificación).

    No es un botón (no es clicable): conserva la forma redondeada.
    """
    return ft.Container(
        content=ft.Text(texto, size=11, weight=ft.FontWeight.BOLD, color=color),
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, color),
        border_radius=999,
        padding=ft.Padding.symmetric(vertical=4, horizontal=10),
    )


def insignia_circular(nombre_icono, color, size=36):
    """Círculo relleno de color con un ícono blanco adentro (ej. check, trofeo)."""
    return ft.Container(
        content=icono(nombre_icono, size=size * 0.55, color=tema.TEXTO_INVERSO),
        width=size,
        height=size,
        bgcolor=color,
        border_radius=999,
        alignment=ft.Alignment(0, 0),
    )


def tarjeta_resultado(titulo, contenido, bgcolor=None, col=None, height=None, esquina=None):
    """Tarjeta responsiva para un paso del análisis (función, derivada, etc.).

    Pensada para vivir dentro de un ft.ResponsiveRow: `col` define cuánto
    ancho ocupa por breakpoint, así las tarjetas se reacomodan solas en vez
    de solaparse cuando la ventana es angosta.

    `height`, si se da, fija el alto (ej. para que todas las tarjetas de
    una grilla se vean del mismo tamaño); el contenido gana scroll propio
    por si en algún caso no entra.
    `esquina`, si se da, es un control chico (ícono) que se muestra a la
    derecha del título — igual que en la imagen de referencia.
    """
    fila_titulo = ft.Text(titulo, size=12, weight=ft.FontWeight.BOLD, color=tema.TEXTO_SUAVE)
    if esquina:
        fila_titulo = ft.Row(
            controls=[fila_titulo, ft.Container(expand=True), esquina],
        )

    columna = ft.Column(
            controls=[
                fila_titulo,
                ft.Container(height=6),
                contenido,
            ],
            spacing=0,
            tight=height is None,
            scroll=ft.ScrollMode.AUTO if height else None,
            expand=True if height else None,
    )
    return ft.Container(
        col=col or {"xs": 12, "md": 6},
        bgcolor=bgcolor or tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(16),
        height=height,
        content=columna,
    )


def envoltura_contenido(controles):
    """Área de contenido del shell (junto a la barra lateral): con scroll
    propio para que nada se corte ni se solape si la ventana es chica.
    """
    return ft.Container(
        expand=True,
        bgcolor=tema.FONDO,
        padding=ft.Padding.all(32),
        content=ft.Column(
            controls=controles,
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
    )


def _dialogo_cerrable(page, titulo, contenido):
    """Ventana emergente (AlertDialog) con un botón "Cerrar"."""
    dialogo = ft.AlertDialog(
        title=ft.Text(titulo),
        content=contenido,
        actions=[ft.TextButton("Cerrar", on_click=lambda e: page.pop_dialog())],
    )
    page.show_dialog(dialogo)


def boton_graficar_funcion(page, campo_funcion, texto="Graficar función"):
    """Botón "Graficar función": lee `campo_funcion.value` al hacer clic,
    la grafica con nuestro propio graficador (logica/graficador.py) y
    muestra el resultado en una ventana emergente.

    Como recalcula la gráfica cada vez que se aprieta, sirve para "probar"
    la función antes de resolver — por ejemplo, para elegir un buen punto
    inicial (Newton-Raphson) o un buen intervalo (sección áurea) — sin
    depender de ningún servicio externo.
    """

    def on_click(e):
        texto_funcion = campo_funcion.value.strip()
        if not texto_funcion:
            _dialogo_cerrable(page, "Graficar función", ft.Text("Ingresa una función primero."))
            return
        try:
            nombre, x, f = interpretar_funcion(texto_funcion)
            x_min, x_max = rango_visible(f, x, [])
            imagen_b64 = graficar_funcion(f, x, x_min, x_max)
        except Exception as ex:
            _dialogo_cerrable(page, "No se pudo graficar", ft.Text(str(ex)))
            return

        _dialogo_cerrable(
            page,
            f"Gráfica de {nombre}({x})",
            ft.Container(
                width=460,
                height=380,
                content=ft.Image(src=imagen_b64, fit=ft.BoxFit.CONTAIN),
            ),
        )

    return ft.TextButton(
        content=ft.Row(
            controls=[
                icono(iconos.LOGO, size=15, color=tema.ACENTO),
                ft.Text(texto, color=tema.ACENTO),
            ],
            spacing=6,
            tight=True,
        ),
        style=ft.ButtonStyle(shape=BORDE_RECTO),
        on_click=on_click,
    )
