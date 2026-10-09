"""Vista: Módulo PNL — ingresar función, resolver y ver el análisis.

Se puede indicar un intervalo [a, b] (opcional): entonces solo se buscan y
clasifican los puntos críticos dentro de él y la gráfica muestra ese tramo.

El resultado se organiza en pestañas (Resumen / Procedimiento / Gráfica).
Dentro de "Resumen" las tarjetas van numeradas para que se lea como una
secuencia de pasos. Cada pestaña tiene su propio scroll interno, así nada
se corta ni se solapa si la ventana es angosta o hay varios puntos críticos.
"""

import libreria_grafica_hugo as ft

from logica.formula import renderizar_formula
from logica.metodos.criterio_segunda_derivada import resolver as resolver_pnl

from . import iconos, tema
from .componentes import (
    boton_graficar_funcion, grafica_con_zoom, icono, imagen_formula, insignia, insignia_circular, leer_numero,
    tarjeta_resultado,
)

COL_MITAD = {"xs": 12, "md": 6}
COL_COMPLETA = {"xs": 12}
ALTURA_TABS = 560
ALTURA_TARJETA_RESUMEN = 210  # todas las tarjetas de la grilla "Resumen" miden igual

# Etiquetas de esquina "d/dx" y "d²/dx²": iguales siempre, se renderizan una
# sola vez al importar el módulo (logica.formula ya las cachea igual).
_IMG_DDX = renderizar_formula(r"\frac{d}{dx}", color=tema.TEXTO_SUAVE, fontsize=24)
_IMG_D2DX2 = renderizar_formula(r"\frac{d^2}{dx^2}", color=tema.TEXTO_SUAVE, fontsize=24)


_estado_guardado = {
    "funcion": "",
    "a": "",
    "b": "",
    "resultado": None,
}


def build_pnl_view(page: ft.Page, precarga=None):
    def _guardar_campos(e=None):
        _estado_guardado["funcion"] = input_funcion.value
        _estado_guardado["a"] = input_a.value
        _estado_guardado["b"] = input_b.value

    input_funcion = ft.TextField(
        hint_text="Ej: f(x) = x**2 - 4*x + 3",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        expand=True,
        on_change=_guardar_campos,
    )

    input_a = ft.TextField(
        label="Intervalo: a (opcional)",
        hint_text="Ej: 0",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        on_change=_guardar_campos,
    )

    input_b = ft.TextField(
        label="Intervalo: b (opcional)",
        hint_text="Ej: 10",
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
        input_a.value = precarga.get("a", "")
        input_b.value = precarga.get("b", "")
        _guardar_campos()
        _estado_guardado["resultado"] = None
    else:
        if _estado_guardado["funcion"]:
            input_funcion.value = _estado_guardado["funcion"]
        if _estado_guardado["a"]:
            input_a.value = _estado_guardado["a"]
        if _estado_guardado["b"]:
            input_b.value = _estado_guardado["b"]

    mensaje_error = ft.Text("", size=13, color=tema.ERROR, visible=False)

    marcador_vacio = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(24),
        content=ft.Text(
            "Ingresa una función (y, si quieres, un intervalo [a, b]) y presiona “Resolver función” para ver el análisis.",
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

    def _texto_monoespaciado(valor, size=16, color=None):
        return ft.Text(valor, size=size, color=color or tema.TEXTO, selectable=True, font_family="Consolas")

    def _pagina_pestania(controles):
        """Contenido de una pestaña: alto fijo (ALTURA_TABS) con scroll propio."""
        return ft.Container(
            padding=ft.Padding.only(top=16),
            content=ft.Column(controles, spacing=16, scroll=ft.ScrollMode.AUTO, expand=True),
        )

    def _tarjeta_clasificacion(punto, indice, total, numero=None):
        sufijo = f" (punto {indice})" if total > 1 else ""
        prefijo = f"{numero}. " if numero else ""
        color_condicion = tema.VERDE if punto.tipo == "Mínimo" else (
            tema.ERROR if punto.tipo == "Máximo" else tema.TEXTO_SUAVE
        )
        return tarjeta_resultado(
            f"{prefijo}CLASIFICACIÓN{sufijo}",
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            insignia_circular(iconos.CLASIFICACION, color_condicion, size=32),
                            ft.Text(
                                f"En x = {punto.x_str}: f''(x) {punto.condicion}",
                                size=13,
                                color=tema.TEXTO_SUAVE,
                            ),
                        ],
                        spacing=10,
                    ),
                    ft.Container(height=8),
                    insignia(f"Función {punto.clasificacion}", color_condicion),
                ],
                spacing=4,
            ),
            bgcolor=tema.TARJETA_VERDE,
            col=COL_MITAD,
            height=ALTURA_TARJETA_RESUMEN,
        )

    def _tarjeta_punto(punto, indice, total, numero=None):
        sufijo = f" (punto {indice})" if total > 1 else ""
        prefijo = f"{numero}. " if numero else ""
        if punto.tipo == "Indeterminado":
            cuerpo = ft.Text(
                "La segunda derivada es 0: la prueba no es concluyente "
                "(posible punto de inflexión).",
                size=13,
                color=tema.TEXTO_SUAVE,
            )
        else:
            cuerpo = ft.Row(
                controls=[
                    insignia_circular(iconos.RESULTADO, tema.VERDE, size=40),
                    ft.Column(
                        controls=[
                            ft.Text(f"{punto.tipo.upper()} LOCAL", size=13, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                            imagen_formula(punto.punto_img, height=22),
                        ],
                        spacing=4,
                    ),
                ],
                spacing=12,
            )
        return tarjeta_resultado(
            f"{prefijo}RESULTADO{sufijo}", cuerpo,
            bgcolor=tema.TARJETA_VERDE, col=COL_MITAD, height=ALTURA_TARJETA_RESUMEN,
        )

    def _tarjetas_valores_criticos(resultado):
        """Contenido de la tarjeta 'VALORES CRÍTICOS': una imagen por cada
        punto crítico encontrado, o un texto si no hubo ninguno."""
        if resultado.puntos:
            imagenes_valores = [
                imagen_formula(p.valor_critico_img, height=24) for p in resultado.puntos
            ]
        elif resultado.intervalo_str:
            imagenes_valores = [
                ft.Text(f"No hay puntos críticos dentro de {resultado.intervalo_str}.", size=13, color=tema.TEXTO_SUAVE)
            ]
        else:
            imagenes_valores = [
                ft.Text("No se encontraron valores críticos reales.", size=13, color=tema.TEXTO_SUAVE)
            ]

        if resultado.intervalo_str:
            alcance = f"Solo dentro del intervalo {resultado.intervalo_str}"
        else:
            alcance = "En todos los números reales"

        return ft.Column(
            controls=[
                ft.Text(alcance, size=11, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
                ft.Text("Igualando la primera derivada a cero:", size=12, color=tema.TEXTO_SUAVE),
                imagen_formula(resultado.ecuacion_critica_img, height=26),
                ft.Container(height=6),
                *imagenes_valores,
                ft.Container(height=8),
                insignia(f"{len(resultado.puntos)} punto(s) crítico(s) encontrado(s)", tema.ACENTO),
            ],
            spacing=4,
        )

    def _pestania_resumen(resultado):
        numero_tarjeta = 0

        def siguiente_numero():
            nonlocal numero_tarjeta
            numero_tarjeta += 1
            return numero_tarjeta

        tarjetas = [
            tarjeta_resultado(
                f"{siguiente_numero()}. FUNCIÓN",
                imagen_formula(resultado.funcion_img),
                bgcolor=tema.TARJETA_MORADA,
                col=COL_MITAD,
                height=ALTURA_TARJETA_RESUMEN,
                esquina=icono(iconos.LOGO, size=30, color=tema.PRIMARIO),
            ),
            tarjeta_resultado(
                f"{siguiente_numero()}. PRIMERA DERIVADA",
                imagen_formula(resultado.primera_derivada_img),
                bgcolor=tema.TARJETA_MORADA,
                col=COL_MITAD,
                height=ALTURA_TARJETA_RESUMEN,
                esquina=imagen_formula(_IMG_DDX, height=38),
            ),
            tarjeta_resultado(
                f"{siguiente_numero()}. SEGUNDA DERIVADA",
                imagen_formula(resultado.segunda_derivada_img),
                bgcolor=tema.TARJETA_AMBAR,
                col=COL_MITAD,
                height=ALTURA_TARJETA_RESUMEN,
                esquina=imagen_formula(_IMG_D2DX2, height=38),
            ),
            tarjeta_resultado(
                f"{siguiente_numero()}. VALORES CRÍTICOS",
                _tarjetas_valores_criticos(resultado),
                bgcolor=tema.TARJETA_AMBAR,
                col=COL_MITAD,
                height=ALTURA_TARJETA_RESUMEN,
            ),
        ]

        total = len(resultado.puntos)
        for i, punto in enumerate(resultado.puntos, start=1):
            tarjetas.append(_tarjeta_clasificacion(punto, i, total, numero=siguiente_numero()))
            tarjetas.append(_tarjeta_punto(punto, i, total, numero=siguiente_numero()))

        return _pagina_pestania([ft.ResponsiveRow(controls=tarjetas, run_spacing=16, spacing=16)])

    def _fila_paso_2(resultado):
        """Fila del paso 2: ecuación f'(x) = 0 seguida de sus soluciones,
        o un texto si no hubo valores críticos reales."""
        controles = [
            imagen_formula(resultado.ecuacion_critica_img, height=24),
            ft.Text("→", size=16, color=tema.TEXTO_SUAVE),
        ]
        if resultado.puntos:
            for punto in resultado.puntos:
                controles.append(imagen_formula(punto.valor_critico_img, height=22))
        else:
            controles.append(ft.Text("sin valores críticos reales", size=14, color=tema.TEXTO_SUAVE))

        return ft.Row(controls=controles, spacing=10, wrap=True)

    def _pestania_procedimiento(resultado):
        bloques = [
            ft.Text("Paso 1 — Derivar la función", size=13, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
            imagen_formula(resultado.primera_derivada_img),
            ft.Container(height=4),
            ft.Text("Paso 2 — Igualar la primera derivada a cero", size=13, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
            ft.Text(
                f"Se buscan solo las soluciones dentro del intervalo {resultado.intervalo_str}."
                if resultado.intervalo_str else "Se buscan las soluciones en todos los números reales.",
                size=12, color=tema.TEXTO_SUAVE, italic=True,
            ),
            _fila_paso_2(resultado),
            ft.Container(height=4),
            ft.Text("Paso 3 — Calcular la segunda derivada", size=13, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
            imagen_formula(resultado.segunda_derivada_img),
            ft.Container(height=4),
        ]

        bloques.append(
            ft.Text("Paso 4 — Evaluar la segunda derivada en cada punto crítico",
                    size=13, weight=ft.FontWeight.BOLD, color=tema.ACENTO)
        )
        if not resultado.puntos:
            bloques.append(ft.Text("No hay puntos críticos reales que evaluar.", size=14, color=tema.TEXTO_SUAVE))
        for punto in resultado.puntos:
            if punto.tipo == "Indeterminado":
                explicacion = "la prueba no es concluyente (posible punto de inflexión)."
            else:
                explicacion = f"la función es {punto.clasificacion} → {punto.tipo.lower()} local."
            bloques.append(
                ft.Row(
                    controls=[
                        imagen_formula(punto.valor_critico_img, height=20),
                        ft.Text(f": f''(x) {punto.condicion}  →  {explicacion}", size=14, color=tema.TEXTO_SUAVE),
                    ],
                    spacing=8,
                    wrap=True,
                )
            )

        bloques.append(ft.Container(height=4))
        bloques.append(
            ft.Text("Paso 5 — Reemplazar en la función objetivo para hallar el valor óptimo",
                    size=13, weight=ft.FontWeight.BOLD, color=tema.ACENTO)
        )
        puntos_no_indeterminados = [p for p in resultado.puntos if p.tipo != "Indeterminado"]
        if not puntos_no_indeterminados:
            bloques.append(ft.Text("No hay un punto óptimo que sustituir.", size=14, color=tema.TEXTO_SUAVE))
        for punto in puntos_no_indeterminados:
            bloques.append(
                ft.Row(
                    controls=[
                        _texto_monoespaciado(f"{resultado.nombre}({punto.x_str}) =", size=14, color=tema.TEXTO_SUAVE),
                        _texto_monoespaciado(f"“{punto.y_str}”", size=14, color=tema.VERDE),
                        ft.Text(f"(valor óptimo — {punto.tipo.lower()})", size=12, color=tema.TEXTO_SUAVE, italic=True),
                    ],
                    spacing=6,
                )
            )

        return _pagina_pestania([
            tarjeta_resultado("PROCEDIMIENTO COMPLETO", ft.Column(bloques, spacing=6), col=COL_COMPLETA),
        ])

    def _pestania_grafica(resultado):
        if resultado.intervalo_str:
            titulo = f"GRÁFICA en el intervalo {resultado.intervalo_str} (con el zoom puedes salirte de él)"
        else:
            titulo = "GRÁFICA"
        return _pagina_pestania([
            tarjeta_resultado(
                titulo,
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
                            ft.Tab(label="Procedimiento"),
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
                                _pestania_grafica(resultado),
                            ],
                        ),
                    ),
                ],
            ),
        )

    def _leer_intervalo_opcional():
        """(a, b) si se escribió un intervalo; (None, None) si ambos campos están vacíos."""
        hay_a = bool(input_a.value.strip())
        hay_b = bool(input_b.value.strip())
        if not hay_a and not hay_b:
            return None, None
        if hay_a != hay_b:
            raise ValueError("Ingresa los dos extremos del intervalo, o deja ambos vacíos para buscar en todos los reales.")
        return leer_numero(input_a, "Intervalo: a"), leer_numero(input_b, "Intervalo: b")

    def on_resolver(e):
        txt = input_funcion.value.strip()
        _guardar_campos()
        mensaje_error.visible = False
        if not txt:
            mensaje_error.value = "Ingresa una función."
            mensaje_error.visible = True
            page.update()
            return
        try:
            a, b = _leer_intervalo_opcional()
            resultado = resolver_pnl(txt, a, b)
            _estado_guardado["resultado"] = resultado
            resultado_slot.content = _construir_tabs(resultado)
        except Exception as ex:
            _estado_guardado["resultado"] = None
            mensaje_error.value = f"Error al procesar la función: {ex}"
            mensaje_error.visible = True
        page.update()

    def on_limpiar(e):
        input_funcion.value = ""
        input_a.value = ""
        input_b.value = ""
        _estado_guardado["funcion"] = ""
        _estado_guardado["a"] = ""
        _estado_guardado["b"] = ""
        _estado_guardado["resultado"] = None
        mensaje_error.visible = False
        resultado_slot.content = marcador_vacio
        page.update()

    estilo_boton_recto = ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=0))

    boton_resolver = ft.Button(
        content=ft.Row(
            [icono(iconos.RESOLVER, size=16, color=tema.TEXTO_INVERSO), ft.Text("Resolver función")],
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
                        ft.Text("Ingresa la función", size=14, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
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
                ft.Row(
                    controls=[
                        ft.Text("Con seno o coseno conviene indicar un intervalo. ¿No sabes cuál? Mira la función primero:", size=12, color=tema.TEXTO_SUAVE),
                        boton_graficar_funcion(page, input_funcion, texto="Graficar función", campo_a=input_a, campo_b=input_b),
                    ],
                    spacing=6,
                    wrap=True,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                boton_resolver,
                mensaje_error,
                ft.Text(
                    "Ejemplos:  f(x) = x**2 - 4*x + 3     C(x) = ln(x) + sqrt(x)     f(x) = sin(x)  con intervalo [0, 10]",
                    size=11,
                    color=tema.TEXTO_SUAVE,
                ),
            ],
            spacing=10,
        ),
    )

    return [
        ft.Text("CRITERIO DE LA 2ª DERIVADA", size=18, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
        tarjeta_entrada,
        resultado_slot,
    ]
