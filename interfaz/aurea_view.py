"""Vista: Módulo Sección Áurea — ingresar función, intervalo [a, b], margen
de error y qué se busca (mínimo o máximo); ver la tabla de iteraciones
hasta que el intervalo se achica lo suficiente.
"""

import libreria_grafica_hugo as ft

from logica.metodos.seccion_aurea import resolver as resolver_aurea

from . import iconos, tema
from .componentes import icono, insignia, tarjeta_resultado

COL_MITAD = {"xs": 12, "md": 6}
COL_COMPLETA = {"xs": 12}
ALTURA_GRAFICA = 380


def _imagen_formula(b64, height=30):
    return ft.Image(src=b64, height=height, fit=ft.BoxFit.CONTAIN)


def _tabla_iteraciones(iteraciones):
    """Tabla con una fila por iteración: intervalo, los dos puntos
    interiores, sus valores de f y qué lado se descartó."""
    encabezados = ["n", "a", "b", "x1", "x2", "f(x1)", "f(x2)", "decisión"]
    columnas = [ft.DataColumn(ft.Text(texto, weight=ft.FontWeight.BOLD)) for texto in encabezados]

    filas = []
    for iteracion in iteraciones:
        celdas = [
            ft.DataCell(ft.Text(str(iteracion.n))),
            ft.DataCell(ft.Text(iteracion.a_str)),
            ft.DataCell(ft.Text(iteracion.b_str)),
            ft.DataCell(ft.Text(iteracion.x1_str)),
            ft.DataCell(ft.Text(iteracion.x2_str)),
            ft.DataCell(ft.Text(iteracion.f_x1_str)),
            ft.DataCell(ft.Text(iteracion.f_x2_str)),
            ft.DataCell(ft.Text(iteracion.descartado_str)),
        ]
        filas.append(ft.DataRow(cells=celdas))

    return ft.DataTable(columns=columnas, rows=filas, column_spacing=20)


def build_aurea_view(page: ft.Page):
    input_funcion = ft.TextField(
        hint_text="Ej: f(x) = (x - 2)**2 + 1",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        expand=True,
    )

    input_a = ft.TextField(
        label="Intervalo: a",
        hint_text="Ej: 0",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
    )

    input_b = ft.TextField(
        label="Intervalo: b",
        hint_text="Ej: 5",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
    )

    input_tolerancia = ft.TextField(
        label="Margen de error",
        value="0.0001",
        hint_text="Ej: 0.0001",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
    )

    selector_tipo = ft.RadioGroup(
        value="min",
        content=ft.Row(
            controls=[
                ft.Radio(value="min", label="Buscar mínimo", label_style=ft.TextStyle(color=tema.TEXTO)),
                ft.Radio(value="max", label="Buscar máximo", label_style=ft.TextStyle(color=tema.TEXTO)),
            ],
            spacing=20,
        ),
    )

    mensaje_error = ft.Text("", size=13, color=tema.ERROR, visible=False)

    marcador_vacio = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(24),
        content=ft.Text(
            "Ingresa una función, un intervalo [a, b] y un margen de error, "
            "luego presiona “Resolver” para ver las iteraciones.",
            size=13,
            color=tema.TEXTO_SUAVE,
        ),
    )

    resultado_slot = ft.Container(content=marcador_vacio)

    def _tarjeta_optimo(resultado):
        if resultado.convergio:
            color = tema.VERDE
            estado = f"Convergió en {len(resultado.iteraciones)} iteración(es)."
        else:
            color = tema.ERROR
            estado = (
                f"No convergió tras {len(resultado.iteraciones)} iteración(es); "
                "se muestra el mejor intervalo obtenido."
            )
        return tarjeta_resultado(
            f"{resultado.tipo.upper()} ENCONTRADO",
            ft.Column(
                controls=[
                    ft.Text(
                        f"x ≈ {resultado.x_optimo_str}   f(x) ≈ {resultado.valor_optimo_str}",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=tema.TEXTO,
                    ),
                    ft.Container(height=6),
                    ft.Text(estado, size=13, color=tema.TEXTO_SUAVE),
                    ft.Container(height=6),
                    insignia(
                        f"[a, b] = [{resultado.a0_str}, {resultado.b0_str}]   ·   margen = {resultado.tolerancia_str}",
                        tema.ACENTO,
                    ),
                ],
                spacing=4,
            ),
            bgcolor=tema.TARJETA_VERDE if resultado.convergio else tema.TARJETA_AMBAR,
            col=COL_MITAD,
        )

    def _tarjeta_funcion(resultado):
        return tarjeta_resultado(
            "FUNCIÓN",
            _imagen_formula(resultado.funcion_img),
            bgcolor=tema.TARJETA_MORADA,
            col=COL_MITAD,
            esquina=icono(iconos.AUREA, size=26, color=tema.PRIMARIO),
        )

    def _tarjeta_iteraciones(resultado):
        return tarjeta_resultado(
            "ITERACIONES",
            ft.Row(
                controls=[_tabla_iteraciones(resultado.iteraciones)],
                scroll=ft.ScrollMode.AUTO,
            ),
            col=COL_COMPLETA,
        )

    def _tarjeta_grafica(resultado):
        return tarjeta_resultado(
            f"GRÁFICA (el {resultado.tipo} encontrado se marca en verde)",
            ft.Container(
                content=ft.Image(src=resultado.imagen_b64, fit=ft.BoxFit.CONTAIN),
                alignment=ft.Alignment(0, 0),
                height=ALTURA_GRAFICA,
            ),
            col=COL_COMPLETA,
        )

    def _construir_resultado(resultado):
        tarjetas = [
            _tarjeta_optimo(resultado),
            _tarjeta_funcion(resultado),
            _tarjeta_iteraciones(resultado),
            _tarjeta_grafica(resultado),
        ]
        return ft.ResponsiveRow(controls=tarjetas, run_spacing=16, spacing=16)

    def _leer_numero(campo, etiqueta):
        texto = campo.value.strip()
        if not texto:
            raise ValueError(f"Ingresa un valor para «{etiqueta}».")
        try:
            return float(texto)
        except ValueError:
            raise ValueError(f"«{etiqueta}» debe ser un número (ingresaste: {texto}).")

    def on_resolver(e):
        mensaje_error.visible = False

        funcion_txt = input_funcion.value.strip()
        if not funcion_txt:
            mensaje_error.value = "Ingresa una función."
            mensaje_error.visible = True
            page.update()
            return

        try:
            a = _leer_numero(input_a, "Intervalo: a")
            b = _leer_numero(input_b, "Intervalo: b")
            tolerancia = _leer_numero(input_tolerancia, "Margen de error")
            resultado = resolver_aurea(funcion_txt, a, b, tolerancia, buscar=selector_tipo.value)
            resultado_slot.content = _construir_resultado(resultado)
        except Exception as ex:
            mensaje_error.value = f"Error al procesar la función: {ex}"
            mensaje_error.visible = True

        page.update()

    def on_limpiar(e):
        input_funcion.value = ""
        input_a.value = ""
        input_b.value = ""
        input_tolerancia.value = "0.0001"
        selector_tipo.value = "min"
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
                        ft.Text("Ingresa la función, el intervalo y el margen de error", size=14, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
                        ft.Container(expand=True),
                        boton_limpiar,
                    ],
                ),
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(col={"xs": 12, "sm": 6}, content=input_funcion),
                        ft.Container(col={"xs": 6, "sm": 3}, content=input_a),
                        ft.Container(col={"xs": 6, "sm": 3}, content=input_b),
                    ],
                    spacing=10,
                    run_spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(col={"xs": 12, "sm": 4}, content=input_tolerancia),
                        ft.Container(col={"xs": 12, "sm": 8}, content=selector_tipo),
                    ],
                    spacing=10,
                    run_spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                boton_resolver,
                mensaje_error,
                ft.Text(
                    "Ejemplo:  f(x) = (x - 2)**2 + 1     a = 0     b = 5     margen = 0.0001",
                    size=11,
                    color=tema.TEXTO_SUAVE,
                ),
            ],
            spacing=10,
        ),
    )

    return [
        ft.Text("MÓDULO: SECCIÓN ÁUREA", size=18, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
        tarjeta_entrada,
        resultado_slot,
    ]
