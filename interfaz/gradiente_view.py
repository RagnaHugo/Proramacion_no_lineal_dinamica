"""Vista: Método del Gradiente y Hessiano — funciones de varias variables.

Formulario para ingresar una función multivariable, calcular el gradiente ∇f,
resolver el sistema ∇f = 0, construir la matriz Hessiana H y clasificar
todos los puntos críticos encontrados con fórmulas en tipografía matemática LaTeX.

Layout: columna izquierda fija ("Datos del problema" + "Información del
método") y columna derecha con pestañas (Resultado / Solución / Explicación
del método / Gráfica) — la pestaña "Resultado" muestra, de forma compacta,
el gradiente, el Hessiano, la clasificación y el valor en cada punto crítico.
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
COL_ENTRADA = {"xs": 12, "lg": 4}
COL_TABS = {"xs": 12, "lg": 8}

EJEMPLOS = [
    ("Ejemplo 1 (Mínimo)", "f(x1, x2) = 2*x1^2 + 3*x2^2 - 8*x1 - 12*x2"),
    ("Ejemplo 2 (Silla y Mínimo)", "f(x, y) = x^3 - 3*x*y + y^3"),
    ("Ejemplo 3 (Máximo)", "f(x1, x2) = -x1^2 - 2*x2^2 + 4*x1 + 8*x2"),
    ("Ejemplo 4 (Múltiples críticos)", "f(x1, x2) = x1^3 + x2^3 - 3*x1 - 12*x2 + 2"),
]

PASOS_METODO = [
    "Calcular el gradiente ∇f(x, y).",
    "Igualar a cero y encontrar los puntos críticos.",
    "Obtener el Hessiano y analizar su definitud.",
    "Determinar si el punto es un mínimo, máximo o punto de silla.",
]


_estado_guardado = {
    "funcion": "",
    "resultado": None,
}


def build_gradiente_view(page: ft.Page, precarga=None):
    # Alto de las pestañas de resultado: se calcula a partir del alto real
    # de la ventana (en vez de un número fijo) para que no quede "cortado"
    # con espacio vacío debajo cuando la ventana está maximizada, ni tan
    # alto que no entre en una ventana chica.
    reservado = 300  # breadcrumbs + encabezado + paddings, aprox.
    if page is not None and page.height:
        altura_tabs = max(page.height - reservado, 480)
    else:
        altura_tabs = 580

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

    campo_variables = ft.TextField(
        label="Variables (se detectan solas)",
        hint_text="Aparecen al resolver",
        read_only=True,
        bgcolor=tema.AZUL_CLARO,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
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
            campo_variables.value = _estado_guardado["resultado"].variables_str
        except Exception:
            _estado_guardado["resultado"] = None

    def _pagina_pestania(controles):
        """Contenido de una pestaña: llena el alto disponible (ver
        `ft.Container(expand=True)` en `_construir_tabs`) con scroll propio."""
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

    # ---------------------------------------------------------------- PESTAÑA RESULTADO
    def _banner_estado(resultado):
        if resultado.puntos:
            texto = (
                "Se ha encontrado el punto crítico y su clasificación."
                if len(resultado.puntos) == 1
                else f"Se encontraron {len(resultado.puntos)} puntos críticos y se clasificaron."
            )
            return ft.Container(
                bgcolor=tema.TARJETA_VERDE,
                border=ft.Border.all(1, tema.VERDE),
                border_radius=10,
                padding=ft.Padding.all(14),
                content=ft.Row(
                    controls=[
                        insignia_circular(iconos.CLASIFICACION, tema.VERDE, size=30),
                        ft.Column(
                            controls=[
                                ft.Text("Proceso completado", size=14, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                                ft.Text(texto, size=12.5, color=tema.TEXTO_SUAVE),
                            ],
                            spacing=1,
                        ),
                    ],
                    spacing=12,
                ),
            )
        return ft.Container(
            bgcolor=tema.TARJETA_AMBAR,
            border=ft.Border.all(1, tema.AMBAR),
            border_radius=10,
            padding=ft.Padding.all(14),
            content=ft.Row(
                controls=[
                    insignia_circular(iconos.IDEA, tema.AMBAR, size=30),
                    ft.Column(
                        controls=[
                            ft.Text("Sin puntos críticos reales", size=14, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                            ft.Text(resultado.mensaje, size=12.5, color=tema.TEXTO_SUAVE),
                        ],
                        spacing=1,
                    ),
                ],
                spacing=12,
            ),
        )

    def _bloque_numerado(numero, titulo, contenido):
        return ft.Column(
            controls=[
                ft.Text(f"{numero}. {titulo}", size=13.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                contenido,
            ],
            spacing=8,
        )

    def _analisis_punto_compacto(resultado, punto, mostrar_numero):
        """Los 4 bloques (gradiente, Hessiano, clasificación, valor) para un
        único punto crítico, en el formato compacto de la pestaña Resultado."""
        color_t, fondo_t = _color_de_tipo(punto.tipo)

        bloque_gradiente = _bloque_numerado(
            1, "Gradiente e igualación a cero",
            ft.Row(
                controls=[
                    imagen_formula(resultado.gradiente_vector_img, height=56),
                    ft.Column(
                        controls=[
                            ft.Text("Punto crítico:", size=12, color=tema.TEXTO_SUAVE),
                            imagen_formula(punto.coordenadas_img, height=30),
                        ],
                        spacing=2,
                    ),
                ],
                spacing=24,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

        bloque_hessiano = _bloque_numerado(
            2, "Hessiano",
            ft.Row(
                controls=[
                    imagen_formula(resultado.hessiano_img, height=56),
                    imagen_formula(punto.hessiano_evaluado_img, height=56),
                    ft.Row(
                        controls=[
                            icono(iconos.FLECHA_DERECHA, size=13, color=color_t),
                            ft.Text(punto.definitud, size=12.5, weight=ft.FontWeight.BOLD, color=color_t),
                        ],
                        spacing=4,
                        tight=True,
                    ),
                ],
                spacing=20,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

        bloque_clasificacion = _bloque_numerado(
            3, "Clasificación del punto",
            ft.Container(
                bgcolor=fondo_t,
                border=ft.Border.all(1, color_t),
                border_radius=10,
                padding=ft.Padding.all(12),
                content=ft.Row(
                    controls=[
                        insignia_circular(iconos.CLASIFICACION, color_t, size=30),
                        ft.Column(
                            controls=[
                                ft.Text(punto.clasificacion, size=13.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                                ft.Text(punto.detalle_clasificacion, size=12, color=tema.TEXTO_SUAVE),
                            ],
                            spacing=1,
                            expand=True,
                        ),
                    ],
                    spacing=10,
                ),
            ),
        )

        bloque_valor = _bloque_numerado(
            4, "Valor de la función en el punto",
            ft.Row(
                controls=[
                    imagen_formula(punto.valor_funcion_img, height=30),
                    ft.Container(
                        bgcolor=tema.AZUL_CLARO,
                        border_radius=8,
                        padding=ft.Padding.symmetric(vertical=8, horizontal=12),
                        content=ft.Column(
                            controls=[
                                ft.Text(f"{punto.clasificacion}:  {punto.coordenadas_str}", size=11.5, color=tema.TEXTO_SUAVE),
                                ft.Text(f"Valor: {punto.valor_funcion}", size=13, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
                            ],
                            spacing=1,
                        ),
                    ),
                ],
                spacing=16,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
        )

        contenido = ft.Column(
            controls=[bloque_gradiente, bloque_hessiano, bloque_clasificacion, bloque_valor],
            spacing=16,
        )

        if not mostrar_numero:
            return contenido

        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(f"Punto crítico P_{punto.indice}", size=14, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
                        insignia(punto.clasificacion.upper(), color_t),
                    ],
                    spacing=10,
                ),
                contenido,
            ],
            spacing=10,
        )

    def _grafica_miniatura(resultado):
        if resultado.redibujar_superficie is None:
            return None
        try:
            imagen = ft.Image(src=resultado.redibujar_superficie(), fit=ft.BoxFit.CONTAIN)
        except Exception:
            return None
        leyenda = ft.Row(
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(width=14, height=3, bgcolor=tema.ACENTO, border_radius=2),
                        ft.Text("Superficie f(x, y)", size=11.5, color=tema.TEXTO_SUAVE),
                    ],
                    spacing=6,
                ),
                ft.Row(
                    controls=[
                        ft.Container(width=8, height=8, bgcolor=tema.VERDE, border_radius=999),
                        ft.Text("Punto óptimo", size=11.5, color=tema.TEXTO_SUAVE),
                    ],
                    spacing=6,
                ),
            ],
            spacing=18,
            wrap=True,
        )
        return tarjeta_resultado(
            "GRÁFICA DE LA FUNCIÓN",
            ft.Column(
                controls=[ft.Container(content=imagen, aspect_ratio=ASPECTO_FIGURA_2V), leyenda],
                spacing=8,
            ),
            col=COL_MITAD,
        )

    def _conclusion(resultado):
        if not resultado.puntos:
            return None
        p = resultado.puntos[0]
        texto = (
            f"El punto {p.coordenadas_str} es un {p.tipo} de la función {resultado.funcion_str}."
        )
        if len(resultado.puntos) == 1 and not resultado.hessiano.free_symbols:
            if p.tipo == "mínimo local":
                texto += " Como el Hessiano es constante y definido positivo en todo el dominio, la función es convexa y el mínimo local es también mínimo global."
            elif p.tipo == "máximo local":
                texto += " Como el Hessiano es constante y definido negativo en todo el dominio, la función es cóncava y el máximo local es también máximo global."
        return tarjeta_resultado(
            "CONCLUSIÓN",
            ft.Row(
                controls=[
                    icono(iconos.IDEA, size=20, color=tema.ACENTO),
                    ft.Text(texto, size=13, color=tema.TEXTO, expand=True),
                ],
                spacing=10,
            ),
            col=COL_MITAD,
            bgcolor=tema.AZUL_CLARO,
        )

    def _pestania_resultado(resultado):
        controles = [_banner_estado(resultado)]

        if resultado.puntos:
            varios = len(resultado.puntos) > 1
            for punto in resultado.puntos:
                color_t, fondo_t = _color_de_tipo(punto.tipo)
                controles.append(tarjeta_resultado(
                    "ANÁLISIS DEL PUNTO CRÍTICO" if not varios else f"ANÁLISIS DE P_{punto.indice}",
                    _analisis_punto_compacto(resultado, punto, mostrar_numero=False),
                    col=COL_COMPLETA,
                    bgcolor=fondo_t if varios else None,
                ))

            fila_final = []
            miniatura = _grafica_miniatura(resultado)
            if miniatura:
                fila_final.append(miniatura)
            conclusion = _conclusion(resultado)
            if conclusion:
                fila_final.append(conclusion)
            if fila_final:
                controles.append(ft.ResponsiveRow(controls=fila_final, spacing=16, run_spacing=16))

        return _pagina_pestania(controles)

    # ---------------------------------------------------------------- PESTAÑA SOLUCIÓN
    def _pestania_solucion(resultado):
        if not resultado.puntos:
            return _pagina_pestania([
                tarjeta_resultado(
                    "SOLUCIÓN",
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
                    ],
                    spacing=4,
                ),
                bgcolor=fondo_t,
                col=COL_MITAD,
            ))

        return _pagina_pestania([
            ft.ResponsiveRow(controls=tarjetas_puntos, spacing=16, run_spacing=16)
        ])

    # ---------------------------------------------------------------- PESTAÑA EXPLICACIÓN DEL MÉTODO
    def _pestania_explicacion(resultado):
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
                            ft.Tab(label="Resultado"),
                            ft.Tab(label="Solución"),
                            ft.Tab(label="Explicación del método"),
                            ft.Tab(label="Gráfica"),
                        ],
                        label_color=tema.PRIMARIO,
                        unselected_label_color=tema.TEXTO_SUAVE,
                        indicator_color=tema.PRIMARIO,
                    ),
                    ft.Container(
                        height=altura_tabs,
                        content=ft.TabBarView(
                            controls=[
                                _pestania_resultado(resultado),
                                _pestania_solucion(resultado),
                                _pestania_explicacion(resultado),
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
            campo_variables.value = ""
            resultado_slot.content = marcador_vacio
            page.update()
            return

        mensaje_error.visible = False
        try:
            resultado = resolver_gradiente(txt)
            _estado_guardado["resultado"] = resultado
            campo_variables.value = resultado.variables_str
            resultado_slot.content = _construir_tabs(resultado)
        except Exception as ex:
            _estado_guardado["resultado"] = None
            campo_variables.value = ""
            mensaje_error.value = f"Error al procesar la función: {ex}"
            mensaje_error.visible = True
        page.update()

    def on_limpiar(e=None):
        input_funcion.value = ""
        campo_variables.value = ""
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
        expand=True,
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

    # ---------------------------------------------------------------- COLUMNA IZQUIERDA
    tarjeta_datos = tarjeta_resultado(
        "DATOS DEL PROBLEMA",
        ft.Column(
            controls=[
                ft.Text("Función objetivo  f(x, y)", size=12.5, color=tema.TEXTO_SUAVE),
                input_funcion,
                campo_variables,
                ft.Container(height=4),
                boton_resolver,
                boton_limpiar,
                ft.Container(height=4),
                ft.Text("Ejemplos rápidos:", size=11.5, color=tema.TEXTO_SUAVE, weight=ft.FontWeight.BOLD),
                ft.Row(controls=chips_ejemplos, spacing=8, wrap=True),
                mensaje_error,
            ],
            spacing=10,
        ),
        col=COL_COMPLETA,
        esquina=icono(iconos.CALCULADORA, size=22, color=tema.ACENTO),
    )

    pasos_metodo = ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Text(str(i), size=12, weight=ft.FontWeight.BOLD, color=tema.TEXTO_INVERSO),
                        width=22,
                        height=22,
                        bgcolor=tema.PRIMARIO,
                        border_radius=999,
                        alignment=ft.Alignment(0, 0),
                    ),
                    ft.Text(paso, size=12.5, color=tema.TEXTO, expand=True),
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.START,
            )
            for i, paso in enumerate(PASOS_METODO, start=1)
        ],
        spacing=10,
    )

    consejo = ft.Container(
        bgcolor=tema.AZUL_CLARO,
        border_radius=10,
        padding=ft.Padding.all(12),
        content=ft.Row(
            controls=[
                icono(iconos.IDEA, size=18, color=tema.ACENTO),
                ft.Text(
                    "Para funciones convexas, el punto crítico es el mínimo global. "
                    "Para funciones cóncavas, es el máximo global.",
                    size=12,
                    color=tema.TEXTO,
                    expand=True,
                ),
            ],
            spacing=10,
        ),
    )

    tarjeta_info_metodo = tarjeta_resultado(
        "INFORMACIÓN DEL MÉTODO",
        ft.Column(
            controls=[
                ft.Text(
                    "El método de la gradiente se basa en:",
                    size=12.5,
                    color=tema.TEXTO_SUAVE,
                ),
                pasos_metodo,
                consejo,
            ],
            spacing=12,
        ),
        col=COL_COMPLETA,
        esquina=icono(iconos.INFORMACION, size=20, color=tema.ACENTO),
    )

    columna_izquierda = ft.Container(
        col=COL_ENTRADA,
        content=ft.Column(controls=[tarjeta_datos, tarjeta_info_metodo], spacing=16),
    )
    columna_derecha = ft.Container(col=COL_TABS, content=resultado_slot)

    # Si había precarga, resolver automáticamente
    if precarga and input_funcion.value:
        on_resolver()

    encabezado = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(18),
        content=ft.Row(
            controls=[
                ft.Container(
                    content=icono(iconos.LOGO, size=26, color=tema.ACENTO),
                    bgcolor=tema.AZUL_CLARO,
                    padding=ft.Padding.all(12),
                    border_radius=12,
                ),
                ft.Column(
                    controls=[
                        ft.Text("Método de la gradiente", size=20, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                        ft.Text(
                            "Encuentra puntos óptimos de funciones de varias variables sin restricciones, "
                            "utilizando la dirección del gradiente.",
                            size=13,
                            color=tema.TEXTO_SUAVE,
                        ),
                    ],
                    spacing=3,
                    expand=True,
                ),
            ],
            spacing=16,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    return [
        encabezado,
        ft.ResponsiveRow(controls=[columna_izquierda, columna_derecha], spacing=16, run_spacing=16),
    ]
