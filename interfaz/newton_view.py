"""Vista: Módulo Newton-Raphson — ingresar función, punto inicial y margen
de error, y ver la tabla de iteraciones hasta encontrar la raíz.

El resultado se organiza en pestañas (Resumen / Iteraciones / Gráfica),
igual que en el módulo PNL, así cada parte tiene su propio espacio y
scroll en vez de quedar todo apilado en una sola pantalla larga.
"""

import libreria_grafica_hugo as ft

from logica.metodos.newton_raphson import resolver as resolver_newton

from . import iconos, tema
from .componentes import (
    boton_graficar_funcion, grafica_con_zoom, icono, imagen_formula, insignia, leer_numero, tarjeta_resultado,
)

COL_MITAD = {"xs": 12, "md": 6}
COL_COMPLETA = {"xs": 12}
ALTURA_TABS = 560


def _tabla_iteraciones(iteraciones):
    """Tabla con una fila por iteración: x_n, f(x_n), f'(x_n), x_(n+1), error."""
    encabezados = ["n", "x_n", "f(x_n)", "f'(x_n)", "x_(n+1)", "error"]
    columnas = [ft.DataColumn(ft.Text(texto, weight=ft.FontWeight.BOLD)) for texto in encabezados]

    filas = []
    for iteracion in iteraciones:
        celdas = [
            ft.DataCell(ft.Text(str(iteracion.n))),
            ft.DataCell(ft.Text(iteracion.x_str)),
            ft.DataCell(ft.Text(iteracion.fx_str)),
            ft.DataCell(ft.Text(iteracion.fpx_str)),
            ft.DataCell(ft.Text(iteracion.x_siguiente_str)),
            ft.DataCell(ft.Text(iteracion.error_str)),
        ]
        filas.append(ft.DataRow(cells=celdas))

    return ft.DataTable(columns=columnas, rows=filas, column_spacing=24)


_estado_guardado = {
    "funcion": "",
    "x0": "",
    "tolerancia": "0.000001",
    "resultado": None,
}


def build_newton_view(page: ft.Page, precarga=None):
    def _guardar_campos(e=None):
        _estado_guardado["funcion"] = input_funcion.value
        _estado_guardado["x0"] = input_x0.value
        _estado_guardado["tolerancia"] = input_tolerancia.value

    input_funcion = ft.TextField(
        hint_text="Ej: f(x) = x**2 - 2",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        expand=True,
        on_change=_guardar_campos,
    )

    input_x0 = ft.TextField(
        label="Punto inicial (x0)",
        hint_text="Ej: 1",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        on_change=_guardar_campos,
    )

    input_tolerancia = ft.TextField(
        label="Margen de error",
        value=_estado_guardado["tolerancia"] or "0.000001",
        hint_text="Ej: 0.000001",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        on_change=_guardar_campos,
    )

    if precarga:
        input_funcion.value = precarga.get("funcion", "")
        input_x0.value = precarga.get("x0", "")
        _guardar_campos()
        _estado_guardado["resultado"] = None
    else:
        if _estado_guardado["funcion"]:
            input_funcion.value = _estado_guardado["funcion"]
        if _estado_guardado["x0"]:
            input_x0.value = _estado_guardado["x0"]
        if _estado_guardado["tolerancia"]:
            input_tolerancia.value = _estado_guardado["tolerancia"]

    mensaje_error = ft.Text("", size=13, color=tema.ERROR, visible=False)

    marcador_vacio = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(24),
        content=ft.Text(
            "Ingresa una función, un punto inicial y un margen de error, "
            "luego presiona “Resolver” para ver las iteraciones.",
            size=13,
            color=tema.TEXTO_SUAVE,
        ),
    )

    resultado_slot = ft.Container(content=marcador_vacio)
    if _estado_guardado.get("resultado") is not None:
        try:
            resultado_slot.content = _construir_tabs(_estado_guardado["resultado"])
        except Exception:
            _estado_guardado["resultado"] = None

    def _pagina_pestania(controles):
        """Contenido de una pestaña: alto fijo (ALTURA_TABS) con scroll propio."""
        return ft.Container(
            padding=ft.Padding.only(top=16),
            content=ft.Column(controles, spacing=16, scroll=ft.ScrollMode.AUTO, expand=True),
        )

    def _tarjeta_raiz(resultado):
        cantidad = len(resultado.iteraciones)
        if resultado.convergio:
            titulo = "RAÍZ ENCONTRADA"
            color_estado = tema.VERDE
            texto_valor = f"x ≈ {resultado.raiz_str}"
            fondo = tema.TARJETA_VERDE
            mensaje_estado = f"Convergió en {cantidad} iteración(es)."
        else:
            titulo = "NO CONVERGIÓ — ÚLTIMA APROXIMACIÓN"
            color_estado = tema.ERROR
            texto_valor = f"x ≈ {resultado.raiz_str}  (no es una raíz confiable)"
            fondo = tema.TARJETA_AMBAR
            error_final = float(resultado.iteraciones[-1].error_str)
            mensaje_estado = (
                f"NO convergió tras {cantidad} iteraciones (el máximo permitido): el error final "
                f"({error_final:.3e}) sigue siendo mayor que el margen de error ({resultado.tolerancia_str}). "
                "Prueba con otro punto inicial."
            )
        return tarjeta_resultado(
            titulo,
            ft.Column(
                controls=[
                    ft.Text(texto_valor, size=20, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                    ft.Container(height=6),
                    ft.Text(
                        mensaje_estado,
                        size=13,
                        weight=ft.FontWeight.NORMAL if resultado.convergio else ft.FontWeight.BOLD,
                        color=tema.TEXTO_SUAVE if resultado.convergio else color_estado,
                    ),
                    ft.Container(height=6),
                    insignia(f"x0 = {resultado.x0_str}   ·   margen = {resultado.tolerancia_str}", tema.ACENTO),
                ],
                spacing=4,
            ),
            bgcolor=fondo,
            col=COL_MITAD,
        )

    def _tarjeta_funcion(resultado):
        return tarjeta_resultado(
            "FUNCIÓN Y DERIVADA",
            ft.Column(
                controls=[
                    imagen_formula(resultado.funcion_img),
                    ft.Container(height=6),
                    imagen_formula(resultado.derivada_img),
                ],
                spacing=4,
            ),
            bgcolor=tema.TARJETA_MORADA,
            col=COL_MITAD,
            esquina=icono(iconos.NEWTON, size=26, color=tema.PRIMARIO),
        )

    def _pestania_resumen(resultado):
        tarjetas = [_tarjeta_raiz(resultado), _tarjeta_funcion(resultado)]
        return _pagina_pestania([ft.ResponsiveRow(controls=tarjetas, run_spacing=16, spacing=16)])

    def _pestania_iteraciones(resultado):
        return _pagina_pestania([
            tarjeta_resultado(
                "ITERACIONES",
                ft.Row(controls=[_tabla_iteraciones(resultado.iteraciones)], scroll=ft.ScrollMode.AUTO),
                col=COL_COMPLETA,
            )
        ])

    def _pestania_grafica(resultado):
        return _pagina_pestania([
            tarjeta_resultado(
                "GRÁFICA (la raíz obtenida se marca en verde; la curva punteada es f'(x))",
                grafica_con_zoom(page, resultado.redibujar, resultado.x_min_grafica, resultado.x_max_grafica),
                col=COL_COMPLETA,
            ),
        ])

    def _construir_tabs(resultado):
        return ft.Tabs(
            length=3,
            selected_index=0,
            content=ft.Column(
                controls=[
                    ft.TabBar(
                        tabs=[
                            ft.Tab(label="Resumen"),
                            ft.Tab(label="Iteraciones"),
                            ft.Tab(label="Gráfica"),
                        ],
                        label_color=tema.PRIMARIO,
                        unselected_label_color=tema.TEXTO_SUAVE,
                        indicator_color=tema.PRIMARIO,
                    ),
                    ft.Container(
                        height=ALTURA_TABS,
                        content=ft.TabBarView(
                            controls=[
                                _pestania_resumen(resultado),
                                _pestania_iteraciones(resultado),
                                _pestania_grafica(resultado),
                            ],
                        ),
                    ),
                ],
            ),
        )

    def on_resolver(e=None):
        _guardar_campos()
        mensaje_error.visible = False

        funcion_txt = input_funcion.value.strip()
        if not funcion_txt:
            mensaje_error.value = "Ingresa una función."
            mensaje_error.visible = True
            page.update()
            return

        try:
            x0 = leer_numero(input_x0, "Punto inicial (x0)")
            tolerancia = leer_numero(input_tolerancia, "Margen de error")
            resultado = resolver_newton(funcion_txt, x0, tolerancia)
            _estado_guardado["resultado"] = resultado
            resultado_slot.content = _construir_tabs(resultado)
        except Exception as ex:
            _estado_guardado["resultado"] = None
            mensaje_error.value = f"Error al procesar la función: {ex}"
            mensaje_error.visible = True

        page.update()

    def on_limpiar(e=None):
        input_funcion.value = ""
        input_x0.value = ""
        input_tolerancia.value = "0.000001"
        _estado_guardado["funcion"] = ""
        _estado_guardado["x0"] = ""
        _estado_guardado["tolerancia"] = "0.000001"
        _estado_guardado["resultado"] = None
        mensaje_error.visible = False
        resultado_slot.content = marcador_vacio
        page.update()

    estilo_boton_recto = ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=0))

    boton_resolver = ft.Button(
        content=ft.Row(
            [icono(iconos.RESOLVER, size=16, color=tema.TEXTO_INVERSO), ft.Text("Resolver")],
            spacing=6,
            tight=True,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        bgcolor=tema.PRIMARIO,
        color=tema.TEXTO_INVERSO,
        height=tema.ALTURA_CONTROL,
        style=estilo_boton_recto,
        on_click=on_resolver,
    )

    boton_limpiar = ft.TextButton(
        content=ft.Row(
            [icono(iconos.LIMPIAR, size=15, color=tema.TEXTO_SUAVE), ft.Text("Limpiar")],
            spacing=6,
            tight=True,
        ),
        style=estilo_boton_recto,
        on_click=on_limpiar,
    )

    tarjeta_entrada = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(20),
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Ingresa la función, x0 y el margen de error", size=14, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
                        ft.Container(expand=True),
                        boton_limpiar,
                    ],
                ),
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(col={"xs": 12, "sm": 6}, content=input_funcion),
                        ft.Container(col={"xs": 6, "sm": 3}, content=input_x0),
                        ft.Container(col={"xs": 6, "sm": 3}, content=input_tolerancia),
                    ],
                    spacing=10,
                    run_spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
                ft.Row(
                    controls=[
                        ft.Text("¿No sabes qué x0 elegir? Mira la función primero:", size=12, color=tema.TEXTO_SUAVE),
                        boton_graficar_funcion(page, input_funcion, texto="Graficar función"),
                    ],
                    spacing=6,
                    wrap=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                boton_resolver,
                mensaje_error,
                ft.Text(
                    "Ejemplo:  f(x) = x**2 - 2     x0 = 1     margen = 0.000001",
                    size=11,
                    color=tema.TEXTO_SUAVE,
                ),
            ],
            spacing=10,
        ),
    )

    return [
        ft.Text("NEWTON-RAPHSON", size=18, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
        tarjeta_entrada,
        resultado_slot,
    ]
