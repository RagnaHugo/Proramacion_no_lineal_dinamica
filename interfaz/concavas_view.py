"""Página "Cóncavas y convexas (1 variable)": portada, métodos disponibles,
información del tema, ejemplo rápido y barra informativa.

Desde aquí se entra a cada método (botón "Resolver") y el "Ejemplo rápido"
puede abrirse precargado en el método que elija el usuario.
"""

import libreria_grafica_hugo as ft

from logica.formula import renderizar_formula
from logica.metodos.criterio_segunda_derivada import resolver as resolver_criterio
from logica.parser import interpretar_funcion

from . import iconos, tema
from .componentes import (
    boton_con_iconos, icono, imagen_formula, pestanas_subrayadas, sombra_suave,
)
from .ilustraciones import ilustracion_portada

EJEMPLO_FUNCION = "f(x) = 2*x**3 - 3*x**2 - 12*x + 5"
EJEMPLO_LATEX = r"f(x) = 2x^3 - 3x^2 - 12x + 5"
EJEMPLO_A = -2
EJEMPLO_B = 4

ETIQUETA_UNA_VARIABLE = "Una variable"
ETIQUETA_CON_DERIVADAS = "Con derivadas"
ETIQUETA_SIN_DERIVADAS = "Sin derivadas"

TEXTO_RESUMEN = (
    "Las funciones cóncavas y convexas son fundamentales en la optimización, ya que permiten "
    "identificar la naturaleza de los puntos críticos y garantizar la búsqueda de máximos o mínimos. "
    "Para funciones de una variable, se utilizan criterios diferenciales (como la segunda derivada) "
    "y métodos numéricos como la razón dorada y Newton-Raphson."
)

CUANDO_USAR = [
    ("Criterio de la 2ª derivada", "cuando se tiene la función y su derivada segunda."),
    ("Razón dorada", "cuando no se tiene la derivada o la función no es diferenciable."),
    ("Newton-Raphson", "cuando se busca un punto crítico resolviendo f'(x) = 0."),
]

FORMULAS_CLAVE = [
    ("Función convexa (mínimo local)", r"f''(x) > 0"),
    ("Función cóncava (máximo local)", r"f''(x) < 0"),
    ("Newton-Raphson, raíz de f", r"x_{n+1} = x_n - \frac{f(x_n)}{f'(x_n)}"),
    ("Newton-Raphson, punto crítico (se aplica a f')", r"x_{n+1} = x_n - \frac{f'(x_n)}{f''(x_n)}"),
    ("Razón áurea", r"\varphi = \frac{1 + \sqrt{5}}{2}, \quad R = \frac{1}{\varphi} = \frac{\sqrt{5} - 1}{2} \approx 0.618"),
    ("Puntos interiores de la razón dorada", r"x_1 = (1 - R)(b - a) + a, \quad x_2 = R(b - a) + a"),
]

TEXTO_BARRA_INFO = (
    "Selecciona un método para comenzar. Cada método cuenta con un formulario dinámico donde podrás "
    "ingresar los datos necesarios y visualizar los resultados en forma de tabla, gráfica y "
    "procedimiento paso a paso."
)

# Solución del ejemplo: se calcula la primera vez que se abre la pestaña y se recuerda.
_solucion_calculada = {}


def _tarjeta_panel(contenido):
    return ft.Container(
        content=contenido,
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(18),
        shadow=sombra_suave(),
    )


def _encabezado_panel(nombre_icono, titulo, subtitulo=None):
    textos = [ft.Text(titulo, size=17, weight=ft.FontWeight.BOLD, color=tema.TEXTO)]
    if subtitulo:
        textos.append(ft.Text(subtitulo, size=12, color=tema.TEXTO_SUAVE))
    return ft.Row(
        controls=[
            ft.Container(
                content=icono(nombre_icono, size=20, color=tema.ACENTO),
                width=40,
                height=40,
                alignment=ft.Alignment(0, 0),
                bgcolor=tema.AZUL_CLARO,
                border_radius=12,
            ),
            ft.Column(controls=textos, spacing=0),
        ],
        spacing=12,
    )


# ---------------------------------------------------------------- portada
def _portada():
    return ft.Container(
        bgcolor=tema.HERO,
        border_radius=12,
        height=122,
        padding=ft.Padding.symmetric(horizontal=24),
        content=ft.Row(
            controls=[
                ft.Container(
                    content=icono(iconos.LOGO, size=34, color=tema.ACENTO),
                    width=66,
                    height=66,
                    alignment=ft.Alignment(0, 0),
                    bgcolor=tema.HERO_ICONO,
                    border_radius=12,
                ),
                ft.Column(
                    controls=[
                        ft.Text("Funciones cóncavas y convexas de una variable", size=24,
                                weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                        ft.Text("Análisis y optimización de funciones de una variable mediante "
                                "criterios diferenciales y métodos numéricos.",
                                size=13.5, color=tema.TEXTO_SUAVE),
                    ],
                    spacing=4,
                    expand=True,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Image(src=ilustracion_portada(tema.MODO), width=250, height=122, fit=ft.BoxFit.CONTAIN),
            ],
            spacing=18,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


# ---------------------------------------------------------------- métodos disponibles
def _simbolo(texto, cursiva=False, tamano=22):
    return ft.Text(texto, size=tamano, italic=cursiva, color=tema.TEXTO_INVERSO,
                   font_family=tema.FUENTE_MATEMATICA, weight=ft.FontWeight.BOLD)


def _tarjeta_metodo(page, simbolo, titulo, descripcion, etiquetas, color, color_claro, al_resolver):
    pildoras = []
    for etiqueta in etiquetas:
        pildoras.append(ft.Container(
            content=ft.Text(etiqueta, size=11.5, weight=ft.FontWeight.BOLD, color=color),
            bgcolor=ft.Colors.with_opacity(0.14, color),
            border_radius=14,
            padding=ft.Padding.symmetric(vertical=4, horizontal=10),
        ))

    cabecera = ft.Row(
        controls=[
            ft.Container(
                content=simbolo,
                width=54,
                height=54,
                alignment=ft.Alignment(0, 0),
                bgcolor=color,
                border_radius=12,
            ),
            ft.Text(titulo, size=17, weight=ft.FontWeight.BOLD, color=tema.TEXTO, expand=True),
        ],
        spacing=12,
    )

    tarjeta = ft.Container(
        col={"xs": 12, "md": 4},
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=[tema.TARJETA, color_claro],
        ),
        border=ft.Border.all(1.5, color),
        border_radius=10,
        padding=ft.Padding.all(16),
        offset=ft.Offset(0, 0),
        animate_offset=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
        content=ft.Column(
            controls=[
                cabecera,
                ft.Container(content=ft.Text(descripcion, size=13.5, color=tema.TEXTO_SUAVE), height=42),
                ft.Row(controls=pildoras, spacing=8, wrap=True),
                boton_con_iconos("Resolver", al_resolver, fondo=color, color_texto=tema.TEXTO_INVERSO,
                                 icono_izquierdo=iconos.RESOLVER, icono_derecho=iconos.FLECHA_DERECHA,
                                 con_sombra=True),
            ],
            spacing=12,
        ),
    )

    def al_pasar_el_mouse(e):
        encima = str(e.data).lower() == "true"
        tarjeta.offset = ft.Offset(0, -0.02) if encima else ft.Offset(0, 0)
        tarjeta.shadow = sombra_suave() if encima else None
        page.update()

    tarjeta.on_hover = al_pasar_el_mouse
    return tarjeta


def _metodos_disponibles(page, navegar_a):
    tarjetas = [
        _tarjeta_metodo(
            page, _simbolo("f''(x)", cursiva=True, tamano=17),
            "Criterio de la 2ª derivada",
            "Permite determinar si un punto crítico es máximo, mínimo o punto de silla.",
            [ETIQUETA_UNA_VARIABLE, ETIQUETA_SIN_DERIVADAS],
            tema.PRIMARIO, tema.AZUL_CLARO, lambda e: navegar_a("criterio"),
        ),
        _tarjeta_metodo(
            page, _simbolo("φ", tamano=26),
            "Método de la razón dorada",
            "Busca el máximo o mínimo de una función unimodal en un intervalo.",
            [ETIQUETA_UNA_VARIABLE, ETIQUETA_SIN_DERIVADAS],
            tema.MORADO, tema.MORADO_CLARO, lambda e: navegar_a("razon_dorada"),
        ),
        _tarjeta_metodo(
            page, _simbolo("√", tamano=28),
            "Newton-Raphson",
            "Encuentra raíces o puntos críticos mediante un proceso iterativo.",
            [ETIQUETA_UNA_VARIABLE, ETIQUETA_CON_DERIVADAS],
            tema.VERDE, tema.VERDE_CLARO, lambda e: navegar_a("newton"),
        ),
    ]
    return _tarjeta_panel(ft.Column(
        controls=[
            _encabezado_panel(iconos.AJUSTES, "Métodos disponibles",
                              "Selecciona el método que deseas utilizar para resolver el problema."),
            ft.ResponsiveRow(controls=tarjetas, spacing=18, run_spacing=18),
        ],
        spacing=16,
    ))


# ---------------------------------------------------------------- información del tema
def _punto_azul():
    return ft.Container(width=6, height=6, border_radius=3, bgcolor=tema.ACENTO)


def _cuando_usar():
    filas = []
    for termino, texto in CUANDO_USAR:
        filas.append(ft.Row(
            controls=[
                ft.Container(content=_punto_azul(), padding=ft.Padding.only(top=7)),
                ft.Text(
                    spans=[
                        ft.TextSpan(f"{termino}: ", style=ft.TextStyle(weight=ft.FontWeight.BOLD, color=tema.TEXTO)),
                        ft.TextSpan(texto),
                    ],
                    size=13.5,
                    color=tema.TEXTO_SUAVE,
                    expand=True,
                ),
            ],
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ))
    return ft.Container(
        bgcolor=tema.AZUL_CLARO,
        border_radius=10,
        padding=ft.Padding.all(14),
        content=ft.Row(
            controls=[
                icono(iconos.IDEA, size=22, color=tema.ACENTO),
                ft.Column(
                    controls=[ft.Text("¿Cuándo usar cada método?", size=14, weight=ft.FontWeight.BOLD, color=tema.TEXTO)] + filas,
                    spacing=6,
                    expand=True,
                ),
            ],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
    )


def _pestana_resumen():
    return ft.Column(
        controls=[
            ft.Text(TEXTO_RESUMEN, size=13.5, color=tema.TEXTO_SUAVE),
            _cuando_usar(),
        ],
        spacing=14,
    )


def _pestana_formulas():
    filas = []
    for descripcion, latex in FORMULAS_CLAVE:
        filas.append(ft.Column(
            controls=[
                ft.Text(descripcion, size=12, color=tema.TEXTO_SUAVE),
                imagen_formula(renderizar_formula(latex, fontsize=17), height=32),
            ],
            spacing=2,
        ))
    return ft.Column(controls=filas, spacing=10)


def _panel_informacion(page):
    return _tarjeta_panel(ft.Column(
        controls=[
            _encabezado_panel(iconos.INFORMACION, "Información del tema"),
            pestanas_subrayadas(page, [("Resumen", _pestana_resumen), ("Fórmulas clave", _pestana_formulas)]),
        ],
        spacing=12,
    ))


# ---------------------------------------------------------------- ejemplo rápido
def _calcular_solucion_ejemplo():
    """Puntos críticos dentro del intervalo (criterio de la 2ª derivada) más los
    dos extremos del intervalo: el máximo del intervalo es el mayor f(x) entre todos."""
    if "filas" in _solucion_calculada:
        return _solucion_calculada["filas"]

    resultado = resolver_criterio(EJEMPLO_FUNCION, EJEMPLO_A, EJEMPLO_B)
    nombre, x, f = interpretar_funcion(EJEMPLO_FUNCION)

    filas = [("Extremo izquierdo", str(EJEMPLO_A), str(f.subs(x, EJEMPLO_A)), "")]
    for punto in resultado.puntos:
        filas.append(("Punto crítico", punto.x_str, punto.y_str, f"{punto.tipo} local"))
    filas.append(("Extremo derecho", str(EJEMPLO_B), str(f.subs(x, EJEMPLO_B)), ""))

    _solucion_calculada["filas"] = filas
    return filas


def _pestana_solucion():
    filas = _calcular_solucion_ejemplo()

    mejor = filas[0]
    for fila in filas:
        if float(fila[2]) > float(mejor[2]):
            mejor = fila

    columnas = []
    for encabezado in ["Candidato", "x", "f(x)", "Tipo"]:
        columnas.append(ft.DataColumn(ft.Text(encabezado, weight=ft.FontWeight.BOLD, size=12.5)))

    filas_tabla = []
    for fila in filas:
        celdas = []
        for valor in fila:
            celdas.append(ft.DataCell(ft.Text(valor, size=12.5)))
        filas_tabla.append(ft.DataRow(cells=celdas, color=tema.VERDE_CLARO if fila is mejor else None))

    if mejor[0].startswith("Extremo"):
        donde = "en un extremo del intervalo"
    else:
        donde = "en un punto crítico"

    return ft.Column(
        controls=[
            ft.Row(controls=[ft.DataTable(columns=columnas, rows=filas_tabla, column_spacing=18,
                                          heading_row_height=36, data_row_min_height=34)],
                   scroll=ft.ScrollMode.AUTO),
            ft.Text(
                f"El máximo en [{EJEMPLO_A}, {EJEMPLO_B}] es f({mejor[1]}) = {mejor[2]}, {donde}. "
                "Al buscar el máximo en un intervalo hay que comparar también sus extremos: "
                "el criterio de la 2ª derivada solo entrega los máximos y mínimos locales.",
                size=13, color=tema.TEXTO_SUAVE,
            ),
        ],
        spacing=10,
    )


def _abrir_ejemplo(page, navegar_a):
    """Ventana para elegir en qué método se abre el ejemplo ya cargado."""

    def abrir_en(destino, datos):
        def al_hacer_clic(e):
            page.pop_dialog()
            navegar_a(destino, datos)
        return al_hacer_clic

    opciones = ft.Column(
        controls=[
            boton_con_iconos(
                "Criterio de la 2ª derivada",
                abrir_en("criterio", {"funcion": EJEMPLO_FUNCION, "a": str(EJEMPLO_A), "b": str(EJEMPLO_B)}),
                fondo=tema.PRIMARIO, color_texto=tema.TEXTO_INVERSO, icono_derecho=iconos.FLECHA_DERECHA, alto=38),
            boton_con_iconos(
                "Método de la razón dorada (buscar máximo)",
                abrir_en("razon_dorada", {"funcion": EJEMPLO_FUNCION, "a": str(EJEMPLO_A), "b": str(EJEMPLO_B),
                                          "buscar": "max"}),
                fondo=tema.MORADO, color_texto=tema.TEXTO_INVERSO, icono_derecho=iconos.FLECHA_DERECHA, alto=38),
            boton_con_iconos(
                "Newton-Raphson (sobre f'(x), desde x0 = -2)",
                abrir_en("newton", {"funcion": "f(x) = 6*x**2 - 6*x - 12", "x0": "-2"}),
                fondo=tema.VERDE, color_texto=tema.TEXTO_INVERSO, icono_derecho=iconos.FLECHA_DERECHA, alto=38),
        ],
        spacing=10,
        width=420,
    )
    dialogo = ft.AlertDialog(
        title=ft.Text("¿En qué método quieres abrir el ejemplo?"),
        content=opciones,
        actions=[ft.TextButton("Cancelar", on_click=lambda e: page.pop_dialog())],
    )
    page.show_dialog(dialogo)


def _pestana_enunciado(page, navegar_a):
    return ft.Container(
        border=ft.Border.all(1, tema.BORDE),
        border_radius=10,
        padding=ft.Padding.all(16),
        content=ft.Column(
            controls=[
                ft.Text("Determina el máximo de la función:", size=13.5, color=tema.TEXTO_SUAVE),
                ft.Container(
                    content=imagen_formula(renderizar_formula(EJEMPLO_LATEX, fontsize=20), height=36),
                    bgcolor=tema.FONDO,
                    border_radius=8,
                    padding=ft.Padding.symmetric(vertical=12),
                    alignment=ft.Alignment(0, 0),
                ),
                ft.Text(f"en el intervalo [−2, {EJEMPLO_B}].", size=13.5, color=tema.TEXTO_SUAVE),
                boton_con_iconos(
                    "Abrir en el método de tu preferencia",
                    lambda e: _abrir_ejemplo(page, navegar_a),
                    fondo=tema.AZUL_CLARO, color_texto=tema.ACENTO, color_borde=tema.ACENTO,
                    icono_izquierdo=iconos.CALCULADORA, icono_derecho=iconos.FLECHA_DERECHA, alto=42,
                ),
            ],
            spacing=12,
        ),
    )


def _panel_ejemplo(page, navegar_a):
    return _tarjeta_panel(ft.Column(
        controls=[
            _encabezado_panel(iconos.CALCULADORA, "Ejemplo rápido", "Función de una variable"),
            pestanas_subrayadas(
                page,
                [("Enunciado", lambda: _pestana_enunciado(page, navegar_a)), ("Solución", _pestana_solucion)],
                fondo_activa=tema.AZUL_CLARO,
            ),
        ],
        spacing=12,
    ))


# ---------------------------------------------------------------- barra informativa
def _barra_informativa(volver):
    return ft.Container(
        bgcolor=tema.BANNER_INFO,
        border=ft.Border.all(1, tema.BANNER_INFO_BORDE),
        border_radius=10,
        padding=ft.Padding.symmetric(vertical=12, horizontal=16),
        content=ft.Row(
            controls=[
                icono(iconos.INFORMACION, size=20, color=tema.ACENTO),
                ft.Text(TEXTO_BARRA_INFO, size=12, color=tema.TEXTO_SUAVE, expand=True),
                ft.Container(
                    content=ft.Row(
                        controls=[
                            icono(iconos.FLECHA_IZQUIERDA, size=15, color=tema.TEXTO),
                            ft.Text("Volver", size=13, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                        ],
                        spacing=8,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    width=108,
                    height=38,
                    bgcolor=tema.TARJETA,
                    border=ft.Border.all(1, tema.ACENTO),
                    border_radius=6,
                    ink=True,
                    on_click=lambda e: volver(),
                ),
            ],
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def build_concavas_view(page: ft.Page, navegar_a, volver):
    fila_inferior = ft.ResponsiveRow(
        controls=[
            ft.Container(col={"xs": 12, "lg": 7}, content=_panel_informacion(page)),
            ft.Container(col={"xs": 12, "lg": 5}, content=_panel_ejemplo(page, navegar_a)),
        ],
        spacing=20,
        run_spacing=20,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )
    return [
        _portada(),
        _metodos_disponibles(page, navegar_a),
        fila_inferior,
        _barra_informativa(volver),
    ]
