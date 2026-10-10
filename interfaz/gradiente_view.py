"""Vista: Método del Gradiente y Hessiano — funciones de varias variables.

Formulario para ingresar una función multivariable, calcular el gradiente ∇f,
resolver el sistema ∇f = 0, construir la matriz Hessiana H y clasificar
todos los puntos críticos encontrados con fórmulas en tipografía matemática LaTeX.
"""

import libreria_grafica_hugo as ft
import sympy as sp

from logica.graficador import ASPECTO_FIGURA_2V
from logica.metodos.gradiente import resolver_gradiente

from . import iconos, tema
from .componentes import (
    grafica_3d_rotable,
    icono,
    imagen_formula,
    insignia,
    insignia_circular,
    tarjeta_resultado,
)

COL_MITAD = {"xs": 12, "md": 6}
COL_COMPLETA = {"xs": 12}
ALTURA_TABS = 580

EJEMPLOS = [
    ("Ejemplo 1 (Mínimo)", "f(x1, x2) = 2*x1^2 + 3*x2^2 - 8*x1 - 12*x2"),
    ("Ejemplo 2 (Silla y Mínimo)", "f(x, y) = x^3 - 3*x*y + y^3"),
    ("Ejemplo 3 (Máximo)", "f(x1, x2) = -x1^2 - 2*x2^2 + 4*x1 + 8*x2"),
    ("Ejemplo 4 (Múltiples críticos)", "f(x1, x2) = x1^3 + x2^3 - 3*x1 - 12*x2 + 2"),
]


_estado_guardado = {
    "funcion": "",
    "resultado": None,
}


def build_gradiente_view(page: ft.Page, precarga=None):
    def _guardar_campos(e=None):
        _estado_guardado["funcion"] = input_funcion.value

    input_funcion = ft.TextField(
        hint_text="Ej: f(x1, x2) = 2*x1^2 + 3*x2^2 - 8*x1 - 12*x2",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        expand=True,
        on_change=_guardar_campos,
    )

    if precarga:
        input_funcion.value = precarga.get("funcion", "")
        _estado_guardado["funcion"] = input_funcion.value
        _estado_guardado["resultado"] = None
    elif _estado_guardado["funcion"]:
        input_funcion.value = _estado_guardado["funcion"]

    mensaje_error = ft.Text("", size=13, color=tema.ERROR, visible=False)

    marcador_vacio = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(28),
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        insignia_circular(iconos.LOGO, tema.ACENTO, size=36),
                        ft.Column(
                            controls=[
                                ft.Text(
                                    "Listo para resolver funciones multivariables",
                                    size=15,
                                    weight=ft.FontWeight.BOLD,
                                    color=tema.TEXTO,
                                ),
                                ft.Text(
                                    'Ingresa una función arriba (ej. f(x1, x2) = ...) o elige un ejemplo rápido y presiona "Resolver".',
                                    size=13,
                                    color=tema.TEXTO_SUAVE,
                                ),
                            ],
                            spacing=2,
                        ),
                    ],
                    spacing=14,
                ),
            ],
            spacing=8,
        ),
    )

    resultado_slot = ft.Container(content=marcador_vacio)
    if _estado_guardado.get("resultado") is not None:
        try:
            resultado_slot.content = _construir_tabs(_estado_guardado["resultado"])
        except Exception:
            _estado_guardado["resultado"] = None

    def _pagina_pestania(controles):
        """Contenido de una pestaña: alto fijo (ALTURA_TABS) con scroll vertical propio."""
        return ft.Container(
            padding=ft.Padding.only(top=16, bottom=16, right=10),
            content=ft.Column(
                controles,
                spacing=16,
                scroll=ft.ScrollMode.AUTO,
                expand=True,
            ),
        )

    def _color_de_tipo(tipo):
        t = tipo.lower()
        if "mínimo" in t:
            return tema.VERDE, tema.TARJETA_VERDE
        if "máximo" in t:
            return tema.ERROR, tema.TARJETA_AMBAR
        if "silla" in t:
            return tema.AMBAR, tema.TARJETA_AMBAR
        return tema.TEXTO_SUAVE, tema.TARJETA

    def _analisis_menores(p):
        """Determinante, menores principales Δk con su signo y la conclusión
        en un recuadro del color de la clasificación."""
        color_t, fondo_t = _color_de_tipo(p.tipo)
        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Determinante:", size=12.5, color=tema.TEXTO),
                        imagen_formula(p.determinante_img, height=26),
                    ],
                    spacing=10,
                    wrap=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Text("Menores principales:", size=12.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                *[
                    ft.Row(
                        controls=[
                            ft.Text("•", size=13, color=tema.TEXTO),
                            imagen_formula(img, height=24),
                        ],
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    )
                    for img in p.menores_imgs
                ],
                ft.Container(
                    bgcolor=fondo_t,
                    border=ft.Border.all(1, color_t),
                    border_radius=8,
                    padding=ft.Padding.all(12),
                    content=ft.Row(
                        controls=[
                            insignia_circular(iconos.CLASIFICACION, color_t, size=28),
                            ft.Text(p.conclusion_menores, size=12.5, color=tema.TEXTO, expand=True),
                        ],
                        spacing=10,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ),
            ],
            spacing=6,
        )

    # ---------------------------------------------------------------- PESTAÑA RESUMEN
    def _pestania_resumen(resultado):
        tarjetas = []

        # 1. Función y Variables identificadas
        contenido_funcion = ft.Column(
            controls=[
                ft.Container(
                    content=imagen_formula(resultado.funcion_img, height=34),
                    padding=ft.Padding.only(bottom=6),
                ),
                ft.Row(
                    controls=[
                        insignia(f"{len(resultado.variables)} variable(s): {resultado.variables_str}", tema.ACENTO),
                        insignia(f"Función: {resultado.nombre}", tema.PRIMARIO),
                    ],
                    spacing=8,
                    wrap=True,
                ),
            ],
            spacing=6,
        )
        tarjetas.append(tarjeta_resultado(
            "1. FUNCIÓN Y VARIABLES",
            contenido_funcion,
            col=COL_MITAD,
            esquina=icono(iconos.LOGO, size=24, color=tema.ACENTO),
        ))

        # 2. Gradiente ∇f
        grad_controles = []
        for img in resultado.gradiente_imgs:
            grad_controles.append(
                ft.Container(
                    content=imagen_formula(img, height=30),
                    padding=ft.Padding.symmetric(vertical=2),
                )
            )
        tarjetas.append(tarjeta_resultado(
            "2. GRADIENTE ∇f",
            ft.Column(controls=grad_controles, spacing=4),
            col=COL_MITAD,
            esquina=icono(iconos.CALCULADORA, size=24, color=tema.ACENTO),
        ))

        # 3. Sistema ∇f = 0
        sistema_controles = []
        for img in resultado.sistema_imgs:
            sistema_controles.append(
                ft.Container(
                    content=imagen_formula(img, height=28),
                    padding=ft.Padding.symmetric(vertical=2),
                )
            )
        tarjetas.append(tarjeta_resultado(
            "3. SISTEMA DE PUNTOS CRÍTICOS ∇f = 0",
            ft.Column(controls=sistema_controles, spacing=4),
            col=COL_MITAD,
            esquina=icono(iconos.RESOLVER, size=24, color=tema.ACENTO),
        ))

        # 4. Matriz Hessiana general
        contenido_hessiano = ft.Column(
            controls=[
                ft.Container(
                    content=imagen_formula(resultado.hessiano_img, height=54),
                    padding=ft.Padding.symmetric(vertical=4),
                ),
                ft.Text(
                    "Matriz simétrica de segundas derivadas parciales H_ij = ∂²f / (∂xi ∂xj)",
                    size=12,
                    color=tema.TEXTO_SUAVE,
                ),
            ],
            spacing=4,
        )
        tarjetas.append(tarjeta_resultado(
            "4. MATRIZ HESSIANA H(x)",
            contenido_hessiano,
            col=COL_MITAD,
            esquina=icono(iconos.PNL, size=24, color=tema.ACENTO),
        ))

        # 5. Puntos críticos encontrados
        if resultado.puntos:
            for punto in resultado.puntos:
                color_t, fondo_t = _color_de_tipo(punto.tipo)
                contenido_punto = ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                insignia_circular(iconos.CLASIFICACION, color_t, size=32),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            f"Punto Crítico P_{punto.indice}",
                                            size=14,
                                            weight=ft.FontWeight.BOLD,
                                            color=tema.TEXTO,
                                        ),
                                        insignia(punto.clasificacion.upper(), color_t),
                                    ],
                                    spacing=2,
                                ),
                            ],
                            spacing=10,
                        ),
                        ft.Container(height=4),
                        ft.Text("Coordenadas:", size=11, color=tema.TEXTO_SUAVE, weight=ft.FontWeight.BOLD),
                        imagen_formula(punto.coordenadas_img, height=30),
                        ft.Text("Valor en la función:", size=11, color=tema.TEXTO_SUAVE, weight=ft.FontWeight.BOLD),
                        imagen_formula(punto.valor_funcion_img, height=30),
                        ft.Text("Hessiano evaluado:", size=11, color=tema.TEXTO_SUAVE, weight=ft.FontWeight.BOLD),
                        imagen_formula(punto.hessiano_evaluado_img, height=48),
                        ft.Container(height=4),
                        _analisis_menores(punto),
                    ],
                    spacing=3,
                )
                tarjetas.append(tarjeta_resultado(
                    f"5.{punto.indice} ANÁLISIS DE P_{punto.indice}",
                    contenido_punto,
                    bgcolor=fondo_t,
                    col=COL_MITAD,
                ))
        else:
            tarjetas.append(tarjeta_resultado(
                "5. PUNTOS CRÍTICOS",
                ft.Text(resultado.mensaje, size=13, color=tema.TEXTO_SUAVE),
                col=COL_COMPLETA,
            ))

        return _pagina_pestania([
            ft.ResponsiveRow(controls=tarjetas, spacing=16, run_spacing=16)
        ])

    # ---------------------------------------------------------------- PESTAÑA PROCEDIMIENTO
    def _pestania_procedimiento(resultado):
        lineas = []

        # Encabezado informativo
        lineas.append(ft.Text(
            "PROCEDIMIENTO ANALÍTICO DETALLADO",
            size=16,
            weight=ft.FontWeight.BOLD,
            color=tema.ACENTO,
        ))
        lineas.append(ft.Text(
            "Resolución rigurosa paso a paso siguiendo el método del gradiente y criterio del Hessiano.",
            size=12.5,
            color=tema.TEXTO_SUAVE,
        ))
        lineas.append(ft.Container(height=6))

        # Paso 1
        lineas.append(ft.Text(
            "Paso 1. Identificar la función y las variables involucradas",
            size=14.5,
            weight=ft.FontWeight.BOLD,
            color=tema.TEXTO,
        ))
        lineas.append(imagen_formula(resultado.funcion_img, height=34))
        lineas.append(ft.Text(
            f"Variables independientes detectadas: {resultado.variables_str} (dimensión n = {len(resultado.variables)}).",
            size=13,
            color=tema.TEXTO_SUAVE,
        ))
        lineas.append(ft.Container(height=8))

        # Paso 2
        lineas.append(ft.Text(
            "Paso 2. Calcular el gradiente ∇f (vector de derivadas parciales primeras)",
            size=14.5,
            weight=ft.FontWeight.BOLD,
            color=tema.TEXTO,
        ))
        lineas.append(ft.Text(
            "El gradiente ∇f reúne todas las razones de cambio respecto a cada variable independiente:",
            size=12.5,
            color=tema.TEXTO_SUAVE,
        ))
        for img in resultado.gradiente_imgs:
            lineas.append(imagen_formula(img, height=30))
        lineas.append(ft.Container(height=8))

        # Paso 3
        lineas.append(ft.Text(
            "Paso 3. Plantear la condición necesaria de primer orden (∇f = 0)",
            size=14.5,
            weight=ft.FontWeight.BOLD,
            color=tema.TEXTO,
        ))
        lineas.append(ft.Text(
            "Los puntos críticos sin restricciones satisfacen que todas las derivadas parciales se anulan simultáneamente:",
            size=12.5,
            color=tema.TEXTO_SUAVE,
        ))
        for img in resultado.sistema_imgs:
            lineas.append(imagen_formula(img, height=28))

        if resultado.puntos:
            lineas.append(ft.Text(
                f"Al resolver el sistema se hallaron {len(resultado.puntos)} punto(s) crítico(s) real(es):",
                size=13,
                color=tema.TEXTO,
                weight=ft.FontWeight.BOLD,
            ))
            for p in resultado.puntos:
                lineas.append(ft.Row(
                    controls=[
                        ft.Text(f"• P_{p.indice}:", size=13, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
                        imagen_formula(p.coordenadas_img, height=28),
                        ft.Text("→", size=13, color=tema.TEXTO_SUAVE),
                        imagen_formula(p.valor_funcion_img, height=28),
                    ],
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    wrap=True,
                ))
        else:
            lineas.append(ft.Text(resultado.mensaje, size=13, color=tema.AMBAR))

        lineas.append(ft.Container(height=8))

        # Paso 4
        lineas.append(ft.Text(
            "Paso 4. Construir la matriz Hessiana H de segundas derivadas",
            size=14.5,
            weight=ft.FontWeight.BOLD,
            color=tema.TEXTO,
        ))
        lineas.append(ft.Text(
            "La matriz Hessiana contiene la curvatura de la función en cada dirección:",
            size=12.5,
            color=tema.TEXTO_SUAVE,
        ))
        lineas.append(imagen_formula(resultado.hessiano_img, height=54))
        lineas.append(ft.Container(height=8))

        # Paso 5
        lineas.append(ft.Text(
            "Paso 5. Evaluar H en cada punto crítico y clasificar con los menores principales Δk",
            size=14.5,
            weight=ft.FontWeight.BOLD,
            color=tema.TEXTO,
        ))
        lineas.append(ft.Text(
            "Δk (menor principal) = determinante de la submatriz k×k de la esquina superior izquierda de H. "
            "Todos Δk > 0 → mínimo local. Signos alternados (Δ1 < 0, Δ2 > 0, Δ3 < 0, …) → máximo local. "
            "Otro patrón con det(H) ≠ 0 → punto silla. det(H) = 0 → no concluyente.",
            size=12.5,
            color=tema.TEXTO_SUAVE,
        ))

        if resultado.puntos:
            for p in resultado.puntos:
                color_t, _ = _color_de_tipo(p.tipo)
                lineas.append(ft.Container(
                    bgcolor=tema.TARJETA,
                    border=ft.Border.all(1, tema.BORDE),
                    border_radius=10,
                    padding=ft.Padding.all(14),
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        f"Evaluación en P_{p.indice} {p.coordenadas_str}:",
                                        size=13.5,
                                        weight=ft.FontWeight.BOLD,
                                        color=tema.TEXTO,
                                    ),
                                    insignia(p.clasificacion.upper(), color_t),
                                ],
                                spacing=10,
                            ),
                            ft.Row(
                                controls=[
                                    ft.Text("Hessiano numérico:", size=12, color=tema.TEXTO_SUAVE),
                                    imagen_formula(p.hessiano_evaluado_img, height=48),
                                ],
                                spacing=12,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                wrap=True,
                            ),
                            _analisis_menores(p),
                        ],
                        spacing=6,
                    ),
                ))
        else:
            lineas.append(ft.Text("No hay puntos críticos para clasificar.", size=13, color=tema.TEXTO_SUAVE))

        return _pagina_pestania(lineas)

    # ---------------------------------------------------------------- PESTAÑA PUNTOS CRÍTICOS
    def _pestania_puntos(resultado):
        if not resultado.puntos:
            return _pagina_pestania([
                tarjeta_resultado(
                    "PUNTOS CRÍTICOS",
                    ft.Text(resultado.mensaje, size=13, color=tema.TEXTO_SUAVE),
                    col=COL_COMPLETA,
                )
            ])

        tarjetas_puntos = []
        for p in resultado.puntos:
            color_t, fondo_t = _color_de_tipo(p.tipo)
            tarjetas_puntos.append(tarjeta_resultado(
                f"PUNTO CRÍTICO P_{p.indice} ({p.clasificacion.upper()})",
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                insignia_circular(iconos.CLASIFICACION, color_t, size=34),
                                ft.Column(
                                    controls=[
                                        imagen_formula(p.coordenadas_img, height=30),
                                        imagen_formula(p.valor_funcion_img, height=30),
                                    ],
                                    spacing=4,
                                ),
                            ],
                            spacing=12,
                        ),
                        ft.Container(height=6),
                        ft.Text("Matriz Hessiana evaluada:", size=11, color=tema.TEXTO_SUAVE, weight=ft.FontWeight.BOLD),
                        imagen_formula(p.hessiano_evaluado_img, height=48),
                        ft.Container(height=4),
                        insignia(p.clasificacion.upper(), color_t),
                        ft.Text(f"Autovalores: {p.valores_propios_str}", size=12, color=tema.TEXTO),
                        ft.Text(p.determinante_str, size=12, color=tema.TEXTO_SUAVE),
                        ft.Text(p.detalle_clasificacion, size=12, color=tema.TEXTO_SUAVE),
                    ],
                    spacing=4,
                ),
                bgcolor=fondo_t,
                col=COL_MITAD,
            ))

        return _pagina_pestania([
            ft.ResponsiveRow(controls=tarjetas_puntos, spacing=16, run_spacing=16)
        ])

    # ---------------------------------------------------------------- PESTAÑA GRÁFICA
    def _pestania_grafica(resultado):
        if resultado.redibujar_superficie is None:
            return _pagina_pestania([
                tarjeta_resultado(
                    "GRÁFICA",
                    ft.Text(
                        f"La gráfica está disponible para funciones de 2 variables "
                        f"(esta tiene {len(resultado.variables)}: {resultado.variables_str}).",
                        size=13,
                        color=tema.TEXTO_SUAVE,
                    ),
                    col=COL_COMPLETA,
                )
            ])

        try:
            superficie = grafica_3d_rotable(page, resultado.redibujar_superficie)
            curvas = ft.Container(
                content=ft.Image(src=resultado.redibujar_curvas(), fit=ft.BoxFit.CONTAIN),
                aspect_ratio=ASPECTO_FIGURA_2V,
            )
        except Exception as ex:
            return _pagina_pestania([
                tarjeta_resultado("GRÁFICA", ft.Text(f"No se pudo graficar: {ex}", color=tema.ERROR), col=COL_COMPLETA)
            ])

        return _pagina_pestania([
            ft.ResponsiveRow(
                controls=[
                    tarjeta_resultado("SUPERFICIE z = f(x, y)", superficie, col=COL_MITAD),
                    tarjeta_resultado(
                        "CURVAS DE NIVEL Y CAMPO ∇f",
                        ft.Column(
                            controls=[
                                ft.Text(
                                    "Las flechas apuntan en la dirección de ∇f (máximo crecimiento); "
                                    "en los puntos críticos ∇f = 0.",
                                    size=12,
                                    color=tema.TEXTO_SUAVE,
                                ),
                                curvas,
                            ],
                            spacing=8,
                        ),
                        col=COL_MITAD,
                    ),
                ],
                spacing=16,
                run_spacing=16,
            )
        ])

    def _construir_tabs(resultado):
        return ft.Tabs(
            length=4,
            selected_index=0,
            content=ft.Column(
                controls=[
                    ft.TabBar(
                        tabs=[
                            ft.Tab(label="Resumen"),
                            ft.Tab(label="Procedimiento paso a paso"),
                            ft.Tab(label=f"Puntos críticos ({len(resultado.puntos)})"),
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
                                _pestania_procedimiento(resultado),
                                _pestania_puntos(resultado),
                                _pestania_grafica(resultado),
                            ],
                        ),
                    ),
                ],
            ),
        )

    # ---------------------------------------------------------------- EVENTOS
    def on_resolver(e=None):
        txt = input_funcion.value.strip()
        _guardar_campos()
        if not txt:
            mensaje_error.value = "Por favor, ingresa una función multivariable antes de resolver."
            mensaje_error.visible = True
            resultado_slot.content = marcador_vacio
            page.update()
            return

        mensaje_error.visible = False
        try:
            resultado = resolver_gradiente(txt)
            _estado_guardado["resultado"] = resultado
            resultado_slot.content = _construir_tabs(resultado)
        except Exception as ex:
            _estado_guardado["resultado"] = None
            mensaje_error.value = f"Error al procesar la función: {ex}"
            mensaje_error.visible = True
        page.update()

    def on_limpiar(e=None):
        input_funcion.value = ""
        _estado_guardado["funcion"] = ""
        _estado_guardado["resultado"] = None
        mensaje_error.visible = False
        resultado_slot.content = marcador_vacio
        page.update()

    def cargar_ejemplo(formula_ejemplo):
        def handler(e):
            input_funcion.value = formula_ejemplo
            _estado_guardado["funcion"] = formula_ejemplo
            _estado_guardado["resultado"] = None
            on_resolver()
        return handler

    # Botones
    estilo_boton_recto = ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8))

    boton_resolver = ft.Button(
        content=ft.Row(
            [
                icono(iconos.RESOLVER, size=16, color=tema.TEXTO_INVERSO),
                ft.Text("Resolver", weight=ft.FontWeight.BOLD),
            ],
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
            [
                icono(iconos.LIMPIAR, size=15, color=tema.TEXTO_SUAVE),
                ft.Text("Limpiar"),
            ],
            spacing=6,
            tight=True,
        ),
        on_click=on_limpiar,
    )

    # Chips de ejemplos rápidos
    chips_ejemplos = []
    for titulo, formula in EJEMPLOS:
        chips_ejemplos.append(
            ft.Container(
                content=ft.Text(titulo, size=11.5, color=tema.ACENTO, weight=ft.FontWeight.W_500),
                bgcolor=tema.AZUL_CLARO,
                padding=ft.Padding.symmetric(vertical=5, horizontal=10),
                border_radius=16,
                ink=True,
                tooltip=formula,
                on_click=cargar_ejemplo(formula),
            )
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
                        ft.Row(
                            controls=[
                                icono(iconos.CALCULADORA, size=18, color=tema.ACENTO),
                                ft.Text(
                                    "Función objetivo multivariable",
                                    size=14,
                                    weight=ft.FontWeight.BOLD,
                                    color=tema.TEXTO,
                                ),
                            ],
                            spacing=8,
                        ),
                        ft.Container(expand=True),
                        boton_limpiar,
                    ],
                ),
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(col={"xs": 12, "md": 10}, content=input_funcion),
                        ft.Container(col={"xs": 12, "md": 2}, content=boton_resolver),
                    ],
                    spacing=10,
                    run_spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                mensaje_error,
                ft.Row(
                    controls=[
                        ft.Text("Ejemplos rápidos:", size=11.5, color=tema.TEXTO_SUAVE, weight=ft.FontWeight.BOLD),
                        *chips_ejemplos,
                    ],
                    spacing=8,
                    wrap=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=12,
        ),
    )

    # Si había precarga, resolver automáticamente
    if precarga and input_funcion.value:
        on_resolver()

    return [
        ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(
                            "MÉTODO DEL GRADIENTE Y HESSIANO",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color=tema.TEXTO,
                        ),
                        ft.Text(
                            "Funciones de varias variables · Sin restricciones · Optimización analítica ∇f = 0 y clasificación por Hessiano",
                            size=13,
                            color=tema.TEXTO_SUAVE,
                        ),
                    ],
                    spacing=3,
                ),
            ],
        ),
        tarjeta_entrada,
        resultado_slot,
    ]
