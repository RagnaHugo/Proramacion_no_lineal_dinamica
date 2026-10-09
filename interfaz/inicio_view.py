"""Vista: Inicio — dashboard universitario con tipografía amplia y legible.

Muestra el banner institucional (UNMSM), accesos a los programas (PNL y PD),
el mapa temático del curso, los integrantes del equipo, el resumen y accesos rápidos.
"""

import libreria_grafica_hugo as ft

from . import datos_proyecto, iconos, tema
from .componentes import icono

AZUL_OSCURO = "#0A1A3F"
LINKEDIN = "#0A66C2"
ALTO_POR_DEFECTO = 920


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def _cabecera(icono_ctl, titulo, subtitulo=None, color=None):
    color = color or tema.PRIMARIO
    textos = [ft.Text(titulo, size=17, weight=ft.FontWeight.BOLD, color=tema.TEXTO)]
    if subtitulo:
        textos.append(ft.Text(subtitulo, size=12.5, color=tema.TEXTO_SUAVE))
    return ft.Row(
        controls=[
            ft.Container(
                content=icono_ctl,
                bgcolor=ft.Colors.with_opacity(0.12, color),
                padding=ft.Padding.all(7),
                border_radius=8,
            ),
            ft.Column(controls=textos, spacing=1, tight=True),
        ],
        spacing=10,
    )


def _tarjeta(contenido, expand, padding=16):
    return ft.Container(
        content=contenido,
        expand=expand,
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(padding),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


def _fila(controles, expand):
    """Fila que ocupa `expand` partes de la altura y estira sus hijos."""
    return ft.Row(
        controls=controles,
        spacing=16,
        expand=expand,
        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
    )


# ----------------------------------------------------------------------------
# 1. Banner
# ----------------------------------------------------------------------------
def _metadato(icono_ctl, label, valor):
    return ft.Row(
        controls=[
            ft.Container(
                content=icono_ctl,
                bgcolor=ft.Colors.with_opacity(0.18, ft.Colors.WHITE),
                padding=ft.Padding.all(8),
                border_radius=999,
            ),
            ft.Column(
                controls=[
                    ft.Text(label, size=11.5, color=ft.Colors.WHITE70),
                    ft.Text(valor, size=14, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                ],
                spacing=0,
                tight=True,
            ),
        ],
        spacing=10,
        tight=True,
    )


def _banner_hero(alto=215):
    escudo = ft.Container(
        content=ft.Image(src=datos_proyecto.LOGO, width=68, height=68, fit=ft.BoxFit.CONTAIN),
        bgcolor=ft.Colors.WHITE,
        border_radius=999,
        padding=ft.Padding.all(9),
    )

    textos = ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Text("UNMSM", size=25, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                    ft.Container(width=8),
                    ft.Text("—", size=18, color=ft.Colors.WHITE70),
                    ft.Container(width=8),
                    ft.Text("Universidad Nacional Mayor de San Marcos", size=13.5, color=ft.Colors.WHITE70),
                ],
                spacing=0,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.Text(
                "Programación No Lineal y Dinámica",
                size=28,
                weight=ft.FontWeight.BOLD,
                color=ft.Colors.WHITE,
            ),
            ft.Text(
                "Optimización y Análisis de Modelos Complejos",
                size=15,
                weight=ft.FontWeight.W_500,
                color=ft.Colors.WHITE70,
            ),
            ft.Container(height=4),
            ft.Row(
                controls=[
                    _metadato(
                        icono(iconos.PERSONA, size=16, color=ft.Colors.WHITE),
                        "Docente",
                        f"Dr. {datos_proyecto.DOCENTE}",
                    ),
                    ft.Container(
                        width=1,
                        height=32,
                        bgcolor=ft.Colors.with_opacity(0.35, ft.Colors.WHITE),
                    ),
                    _metadato(
                        ft.Icon(ft.Icons.CALENDAR_MONTH, size=16, color=ft.Colors.WHITE),
                        "Ciclo académico",
                        "2026 - II",
                    ),
                ],
                spacing=20,
                wrap=True,
            ),
        ],
        spacing=2,
        tight=True,
        expand=True,
        alignment=ft.MainAxisAlignment.CENTER,
    )

    contenido = ft.Container(
        content=ft.Row(
            controls=[escudo, textos],
            spacing=22,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.Padding.symmetric(horizontal=32, vertical=16),
        left=0, top=0, right=0, bottom=0,
    )

    foto = ft.Container(
        content=ft.Image(src="imagenes/university_banner_1791551721600.jpg", fit=ft.BoxFit.COVER),
        left=0, top=0, right=0, bottom=0,
    )

    degradado = ft.Container(
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, 0),
            end=ft.Alignment(1, 0),
            colors=[
                ft.Colors.with_opacity(0.97, AZUL_OSCURO),
                ft.Colors.with_opacity(0.88, AZUL_OSCURO),
                ft.Colors.with_opacity(0.20, AZUL_OSCURO),
            ],
            stops=[0.0, 0.5, 1.0],
        ),
        left=0, top=0, right=0, bottom=0,
    )

    cita = ft.Container(
        content=ft.Text(
            '"Modelos que transforman decisiones..."',
            size=13.5,
            italic=True,
            color=ft.Colors.WHITE70,
        ),
        top=14, right=26,
    )

    return ft.Container(
        content=ft.Stack(controls=[foto, degradado, contenido, cita]),
        height=alto,
        border_radius=14,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


# ----------------------------------------------------------------------------
# 2. Tarjetas de programas
# ----------------------------------------------------------------------------
def _tarjeta_programa(titulo, descripcion, color_fondo, icono_nombre,
                      nombre_imagen, on_click, color_boton):
    cabecera = ft.Row(
        controls=[
            ft.Container(
                content=icono(icono_nombre, size=22, color=color_boton),
                bgcolor=ft.Colors.with_opacity(0.15, color_boton),
                padding=ft.Padding.all(7),
                border_radius=10,
            ),
            ft.Text(titulo, size=18, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
        ],
        spacing=10,
    )

    boton = ft.Button(
        content=ft.Row(
            controls=[
                ft.Text("Ver detalles", color=ft.Colors.WHITE, size=13, weight=ft.FontWeight.BOLD),
                icono(iconos.FLECHA_DERECHA, size=15, color=ft.Colors.WHITE),
            ],
            spacing=6,
            tight=True,
        ),
        bgcolor=color_boton,
        color=ft.Colors.WHITE,
        on_click=on_click,
        height=36,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
    )

    izquierda = ft.Column(
        controls=[
            cabecera,
            ft.Text(descripcion, size=13.5, color=tema.TEXTO_SUAVE),
            boton,
        ],
        spacing=10,
        expand=True,
        alignment=ft.MainAxisAlignment.CENTER,
    )

    imagen = ft.Container(
        content=ft.Image(src=f"imagenes/{nombre_imagen}", fit=ft.BoxFit.COVER),
        width=165,
        border_radius=10,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )

    return ft.Container(
        content=ft.Row(
            controls=[izquierda, imagen],
            spacing=16,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        expand=1,
        bgcolor=color_fondo,
        border=ft.Border.all(1, ft.Colors.with_opacity(0.35, color_boton)),
        border_radius=12,
        padding=ft.Padding.all(16),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


def _tarjetas_programas(on_pnl, on_pd, expand):
    return _fila(
        [
            _tarjeta_programa(
                "Programación No Lineal",
                "Optimización de funciones no lineales mediante métodos analíticos y numéricos.",
                tema.TARJETA_MORADA, iconos.PNL, "3d_surface_1791551732695.jpg",
                on_pnl, tema.PRIMARIO,
            ),
            _tarjeta_programa(
                "Programación Dinámica",
                "Resolución de problemas mediante la descomposición en etapas y estados recursivos.",
                tema.TARJETA_VERDE, iconos.DINAMICA, "dynamic_flow_1791551794583.jpg",
                on_pd, tema.VERDE,
            ),
        ],
        expand,
    )


# ----------------------------------------------------------------------------
# 3. Mapa del curso
# ----------------------------------------------------------------------------
def _pill(texto, color):
    return ft.Container(
        content=ft.Text(texto, size=12.5, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
        bgcolor=color,
        border_radius=8,
        padding=ft.Padding.symmetric(horizontal=16, vertical=5),
    )


def _bullets(items):
    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Container(width=5, height=5, bgcolor=tema.TEXTO_SUAVE, border_radius=999),
                    ft.Text(t, size=11.5, color=tema.TEXTO_SUAVE),
                ],
                spacing=6,
                tight=True,
            )
            for t in items
        ],
        spacing=4,
        tight=True,
    )


def _mini_tarjeta(titulo, cuerpo, expand=None):
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(titulo, size=11.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                cuerpo,
            ],
            spacing=5,
            tight=True,
        ),
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=8,
        padding=ft.Padding.all(10),
        expand=expand,
    )


def _panel_pnl():
    una_variable = _mini_tarjeta(
        "Una variable",
        _bullets(["Cóncavas y convexas", "Criterio 2ª derivada", "Razón dorada", "Newton-Raphson"]),
        expand=2,
    )
    varias_variables = _mini_tarjeta(
        "Varias variables",
        ft.Row(
            controls=[
                _mini_tarjeta("Sin restricciones", _bullets(["Gradiente", "Lagrange", "KKT"]), expand=True),
                _mini_tarjeta("Con restricciones", _bullets(["Lagrange", "KKT"]), expand=True),
            ],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
        expand=3,
    )
    return ft.Container(
        content=ft.Column(
            controls=[
                _pill("Programación No Lineal", tema.PRIMARIO),
                ft.Row(
                    controls=[una_variable, varias_variables],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
            ],
            spacing=10,
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=tema.TARJETA_MORADA,
        border_radius=10,
        padding=ft.Padding.all(12),
        expand=5,
    )


def _panel_pd():
    def nodo(texto, icono_nombre):
        return ft.Container(
            content=ft.Column(
                controls=[
                    icono(icono_nombre, size=18, color=tema.VERDE),
                    ft.Text(texto, size=11.5, color=tema.TEXTO, text_align=ft.TextAlign.CENTER),
                ],
                spacing=5,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True,
            ),
            bgcolor=tema.TARJETA,
            border=ft.Border.all(1, tema.BORDE),
            border_radius=8,
            padding=ft.Padding.all(10),
            expand=True,
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                _pill("Programación Dinámica", tema.VERDE),
                ft.Row(
                    controls=[
                        nodo("Determinísticos", iconos.AJUSTES),
                        nodo("Probabilísticos", iconos.RESULTADO),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
            ],
            spacing=10,
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=tema.TARJETA_VERDE,
        border_radius=10,
        padding=ft.Padding.all(12),
        expand=3,
    )


def _mapa_del_curso(expand):
    conector = ft.Column(
        controls=[
            ft.Container(width=2, height=10, bgcolor=tema.AZUL_CLARO),
            ft.Container(height=2, bgcolor=tema.AZUL_CLARO,
                         margin=ft.Margin.only(left=50, right=50)),
        ],
        spacing=0,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        tight=True,
    )

    arbol = ft.Column(
        controls=[
            _pill("PNL y Dinámica", tema.PRIMARIO),
            conector,
            ft.Row(
                controls=[_panel_pnl(), _panel_pd()],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
        ],
        spacing=0,
        tight=True,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    return _tarjeta(
        ft.Column(
            controls=[
                _cabecera(
                    icono(iconos.AJUSTES, size=20, color=tema.PRIMARIO),
                    "Mapa del curso",
                    "Estructura general de los temas y métodos",
                ),
                arbol,
            ],
            spacing=10,
            alignment=ft.MainAxisAlignment.START,
        ),
        expand=expand,
    )


# ----------------------------------------------------------------------------
# 4. Integrantes
# ----------------------------------------------------------------------------
def _integrante(nombre, rol, foto=None):
    avatar = ft.CircleAvatar(
        content=ft.Text(nombre[0], size=22, color=ft.Colors.WHITE) if not foto else None,
        foreground_image_src=foto,
        bgcolor=tema.AVATAR,
        radius=30,
    )
    return ft.Container(
        content=ft.Column(
            controls=[
                avatar,
                ft.Text(nombre, size=12.5, weight=ft.FontWeight.BOLD,
                        color=tema.TEXTO, text_align=ft.TextAlign.CENTER),
                ft.Text(rol, size=11, color=tema.TEXTO_SUAVE, text_align=ft.TextAlign.CENTER),
                ft.Icon(ft.Icons.LINK, size=17, color=LINKEDIN),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=3,
            tight=True,
        ),
        expand=True,
    )


def _integrantes_grupo(expand):
    fotos = getattr(datos_proyecto, "FOTOS", [])
    integrantes_ui = []
    for i, nombre in enumerate(datos_proyecto.INTEGRANTES):
        rol = "Líder del grupo" if i == 0 else "Integrante"
        foto = fotos[i] if i < len(fotos) else None
        integrantes_ui.append(_integrante(nombre, rol, foto))

    return _tarjeta(
        ft.Column(
            controls=[
                _cabecera(
                    icono(iconos.PERSONA, size=20, color=tema.PRIMARIO),
                    "Integrantes del grupo",
                    "Trabajo colaborativo y desarrollo",
                ),
                ft.Container(
                    content=ft.Row(
                        controls=integrantes_ui,
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    ),
                    expand=True,
                    alignment=ft.Alignment(0, 0),
                ),
            ],
            spacing=10,
        ),
        expand=expand,
    )


# ----------------------------------------------------------------------------
# 5. Resumen del curso
# ----------------------------------------------------------------------------
def _resumen_curso(expand):
    texto = (
        "El curso aborda los principales métodos de optimización para resolver problemas reales, "
        "tanto en contextos estáticos (Programación No Lineal) como secuenciales (Programación Dinámica), "
        "aplicando herramientas analíticas y computacionales para el análisis, modelado y solución de "
        "problemas de decisión óptima."
    )
    izquierda = ft.Column(
        controls=[
            _cabecera(
                ft.Icon(ft.Icons.SHIELD_OUTLINED, size=20, color=tema.PRIMARIO),
                "Resumen del curso",
            ),
            ft.Text(texto, size=13, color=tema.TEXTO_SUAVE),
        ],
        spacing=10,
        expand=True,
    )
    imagen = ft.Container(
        content=ft.Image(src="imagenes/laptop_graph_1791551805380.jpg", fit=ft.BoxFit.COVER),
        width=180,
        border_radius=10,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )
    return _tarjeta(
        ft.Row(
            controls=[izquierda, imagen],
            spacing=16,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        expand=expand,
    )


# ----------------------------------------------------------------------------
# 6. Accesos rápidos
# ----------------------------------------------------------------------------
def _acceso_rapido(titulo, subtitulo, icono_ctl, color):
    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Container(
                    content=icono_ctl,
                    bgcolor=ft.Colors.with_opacity(0.15, color),
                    padding=ft.Padding.all(8),
                    border_radius=8,
                ),
                ft.Column(
                    controls=[
                        ft.Text(titulo, size=13, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                        ft.Text(subtitulo, size=11.5, color=tema.TEXTO_SUAVE),
                    ],
                    spacing=1,
                    tight=True,
                    expand=True,
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=ft.Colors.with_opacity(0.08, color),
        border=ft.Border.all(1, ft.Colors.with_opacity(0.35, color)),
        border_radius=10,
        padding=ft.Padding.symmetric(horizontal=12, vertical=8),
        ink=True,
        expand=True,
    )


def _accesos_rapidos(expand):
    fila1 = ft.Row(
        controls=[
            _acceso_rapido("Manual del curso", "Temas y métodos",
                           ft.Icon(ft.Icons.MENU_BOOK, size=18, color=tema.PRIMARIO), tema.PRIMARIO),
            _acceso_rapido("Guía de uso del programa", "Paso a paso",
                           ft.Icon(ft.Icons.DESCRIPTION_OUTLINED, size=18, color=tema.MORADO), tema.MORADO),
        ],
        spacing=12,
        expand=True,
        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
    )
    fila2 = ft.Row(
        controls=[
            _acceso_rapido("Ejemplos y ejercicios", "Práctica guiada",
                           ft.Icon(ft.Icons.CODE, size=18, color=tema.VERDE), tema.VERDE),
            _acceso_rapido("Contacto del docente", "Consultas y soporte",
                           ft.Icon(ft.Icons.LIGHTBULB_OUTLINE, size=18, color=tema.AMBAR), tema.AMBAR),
        ],
        spacing=12,
        expand=True,
        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
    )
    return _tarjeta(
        ft.Column(
            controls=[
                _cabecera(ft.Icon(ft.Icons.LINK, size=20, color=tema.PRIMARIO), "Accesos rápidos"),
                fila1,
                fila2,
            ],
            spacing=10,
        ),
        expand=expand,
    )


# ----------------------------------------------------------------------------
# Vista completa
# ----------------------------------------------------------------------------
def build_inicio_view(on_pnl, on_pd=None, alto=None, page=None, reservado=125):
    """Vista de Inicio con banner amplio y textos legibles."""
    if alto is None and page is not None and page.height:
        alto = page.height - reservado
    alto = max(alto or ALTO_POR_DEFECTO, 820)

    contenido = ft.Column(
        controls=[
            _banner_hero(),
            _tarjetas_programas(on_pnl, on_pd, expand=7),
            _fila([_mapa_del_curso(expand=7), _integrantes_grupo(expand=5)], expand=12),
            _fila([_resumen_curso(expand=7), _accesos_rapidos(expand=5)], expand=8),
        ],
        spacing=14,
    )

    return [ft.Container(content=contenido, height=alto)]