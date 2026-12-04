"""Vista: Multiplicadores de Lagrange — funciones de varias variables con
una restricción de igualdad.

Mismo layout que gradiente_view.py: columna izquierda fija ("Datos del
problema" + "Información del método") y columna derecha con pestañas
(Resultado / Solución / Explicación del método / Gráfica).
"""

import libreria_grafica_hugo as ft

from logica.exportador import exportar_lagrange_docx
from logica.graficador import ASPECTO_FIGURA_2V
from logica.metodos.lagrange import resolver_lagrange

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
    ("Ejemplo 1 (Máximo)", "f(x, y) = x*y", ["x + y = 10"]),
    ("Ejemplo 2 (Mínimo)", "f(x, y) = x**2 + y**2", ["x + y = 10"]),
    ("Ejemplo 3 (Círculo)", "f(x, y) = x + y", ["x**2 + y**2 = 8"]),
    ("Ejemplo 4 (Tres variables)", "f(x, y, z) = x + y + z", ["x**2 + y**2 + z**2 = 1"]),
    ("Ejemplo 5 (Dos restricciones)", "f(x, y, z) = x**2 + y**2 + z**2", ["x + y + z = 1", "x - y = 0"]),
]

MAX_RESTRICCIONES = 4

PASOS_METODO = [
    "Construir el Lagrangiano L = f − Σ λᵢ·gᵢ (un multiplicador por restricción).",
    "Igualar ∇L = 0 (incluye cada restricción gᵢ = 0) y resolver el sistema.",
    "Construir la Hessiana orlada, bordeada por los gradientes de las restricciones.",
    "Clasificar cada punto: mínimo, máximo o punto de silla.",
]


_estado_guardado = {
    "funcion": "",
    "restricciones": [""],
    "contexto": "",
    "objetivo": "analizar",
    "resultado": None,
    "historial": [],
}

MAX_HISTORIAL = 8

_OBJETIVOS = [
    ("analizar", "Analizar (clasificar todo)"),
    ("maximizar", "Maximizar f"),
    ("minimizar", "Minimizar f"),
]


def _icono_lambda(size=26, color=None):
    """Ícono "λ" (no hay un .svg de Lagrange en recursos/iconos; se dibuja
    directo como texto, más simple que agregar un archivo nuevo)."""
    return ft.Container(
        content=ft.Text("λ", size=size, weight=ft.FontWeight.BOLD, color=color or tema.ACENTO),
        tooltip="λ (lambda) es el multiplicador de Lagrange: mide cuánto cambiaría el óptimo de f "
                "si se relajara un poco la restricción (su \"precio sombra\").",
    )


def build_lagrange_view(page: ft.Page, precarga=None):
    reservado = 300  # breadcrumbs + encabezado + paddings, aprox.
    if page is not None and page.height:
        altura_tabs = max(page.height - reservado, 480)
    else:
        altura_tabs = 580

    def _guardar_campos(e=None):
        _estado_guardado["funcion"] = input_funcion.value
        _estado_guardado["restricciones"] = [c.value for c in campos_restriccion]
        _estado_guardado["contexto"] = campo_contexto.value
        _estado_guardado["objetivo"] = campo_objetivo.value or "analizar"

    input_funcion = ft.TextField(
        hint_text="Ej: f(x, y) = x*y",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        expand=True,
        on_change=_guardar_campos,
    )

    # Lista dinámica de restricciones: arranca con un campo y se pueden
    # agregar más (hasta MAX_RESTRICCIONES), cada una con su botón de quitar.
    campos_restriccion = []
    filas_restriccion = ft.Column(spacing=8)
    boton_agregar_restriccion = ft.TextButton(
        content=ft.Row(
            [icono(iconos.IDEA, size=14, color=tema.MORADO), ft.Text("Agregar restricción", size=12.5)],
            spacing=6, tight=True,
        ),
    )

    def _reconstruir_filas_restriccion():
        filas = []
        for i, campo in enumerate(campos_restriccion):
            fila_controles = [campo]
            if len(campos_restriccion) > 1:
                fila_controles.append(
                    ft.Container(
                        content=icono(iconos.LIMPIAR, size=15, color=tema.TEXTO_SUAVE),
                        width=tema.ALTURA_CONTROL,
                        height=tema.ALTURA_CONTROL,
                        border_radius=8,
                        bgcolor=tema.FONDO,
                        alignment=ft.Alignment(0, 0),
                        ink=True,
                        tooltip="Quitar esta restricción",
                        on_click=_quitar_restriccion(campo),
                    )
                )
            filas.append(ft.Row(controls=fila_controles, spacing=4))
        filas_restriccion.controls = filas
        boton_agregar_restriccion.visible = len(campos_restriccion) < MAX_RESTRICCIONES

    def _nuevo_campo_restriccion(valor=""):
        indice = len(campos_restriccion) + 1
        hint = "Ej: x + y = 10" if indice == 1 else f"Restricción {indice}, ej: x - z = 0"
        campo = ft.TextField(
            value=valor,
            hint_text=hint,
            bgcolor=tema.TARJETA,
            border_color=tema.BORDE,
            color=tema.TEXTO,
            border_radius=10,
            height=tema.ALTURA_CONTROL,
            content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
            expand=True,
            on_change=_guardar_campos,
        )
        campos_restriccion.append(campo)
        return campo

    def _quitar_restriccion(campo):
        def handler(e):
            if len(campos_restriccion) > 1 and campo in campos_restriccion:
                campos_restriccion.remove(campo)
                _reconstruir_filas_restriccion()
                _guardar_campos()
                page.update()
        return handler

    def on_agregar_restriccion(e=None):
        if len(campos_restriccion) >= MAX_RESTRICCIONES:
            return
        _nuevo_campo_restriccion()
        _reconstruir_filas_restriccion()
        page.update()

    boton_agregar_restriccion.on_click = on_agregar_restriccion

    def _fijar_restricciones(valores):
        campos_restriccion.clear()
        for valor in (valores or [""]):
            _nuevo_campo_restriccion(valor)
        _reconstruir_filas_restriccion()

    campo_objetivo = ft.Dropdown(
        value=_estado_guardado.get("objetivo", "analizar"),
        options=[ft.dropdown.Option(key=clave, text=texto) for clave, texto in _OBJETIVOS],
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        expand=True,
        tooltip="Maximizar/Minimizar responde directamente si f tiene ese extremo; Analizar clasifica todos los puntos.",
        on_select=_guardar_campos,
    )

    campo_contexto = ft.TextField(
        hint_text="Opcional: qué representan las variables y en qué unidades (ej. x = horas, y = unidades producidas)",
        bgcolor=tema.TARJETA,
        border_color=tema.BORDE,
        color=tema.TEXTO,
        border_radius=10,
        height=tema.ALTURA_CONTROL,
        content_padding=ft.Padding.symmetric(vertical=10, horizontal=14),
        expand=True,
        tooltip="Si lo llenas, la interpretación de λ al final usa estas unidades en vez de un texto genérico.",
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
        valores_restriccion = precarga.get("restricciones") or [precarga.get("restriccion", "")]
        _fijar_restricciones(valores_restriccion)
        _estado_guardado["funcion"] = input_funcion.value
        _estado_guardado["restricciones"] = valores_restriccion
        _estado_guardado["resultado"] = None
    else:
        if _estado_guardado["funcion"]:
            input_funcion.value = _estado_guardado["funcion"]
        _fijar_restricciones(_estado_guardado.get("restricciones") or [""])
    campo_contexto.value = _estado_guardado.get("contexto", "")

    mensaje_error = ft.Text("", size=13, color=tema.ERROR, visible=False)

    marcador_vacio = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(28),
        content=ft.Row(
            controls=[
                insignia_circular(iconos.LOGO, tema.ACENTO, size=36),
                ft.Column(
                    controls=[
                        ft.Text(
                            "Listo para optimizar con restricciones",
                            size=15,
                            weight=ft.FontWeight.BOLD,
                            color=tema.TEXTO,
                        ),
                        ft.Text(
                            'Ingresa una función y una o más restricciones de igualdad (ej. f(x,y) = x*y, '
                            'x + y = 10) o elige un ejemplo rápido y presiona "Resolver".',
                            size=13,
                            color=tema.TEXTO_SUAVE,
                        ),
                    ],
                    spacing=2,
                ),
            ],
            spacing=14,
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
        return ft.Container(
            padding=ft.Padding.only(top=16, bottom=16, right=10),
            content=ft.Column(controles, spacing=16, scroll=ft.ScrollMode.AUTO, expand=True),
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

    # ---------------------------------------------------------------- PESTAÑA RESULTADO
    def _banner_estado(resultado):
        # Si se pidió un objetivo puntual (Maximizar/Minimizar), el mensaje ya
        # responde directamente eso (sección 5.e): se usa tal cual, en vez del
        # genérico "se encontraron N puntos", y el color sigue si se cumplió o no.
        if "f SÍ tiene" in resultado.mensaje or "f NO tiene" in resultado.mensaje:
            cumplido = "f SÍ tiene" in resultado.mensaje
            bg, borde, ic = (
                (tema.TARJETA_VERDE, tema.VERDE, iconos.CLASIFICACION) if cumplido
                else (tema.TARJETA_AMBAR, tema.AMBAR, iconos.IDEA)
            )
            return ft.Container(
                bgcolor=bg, border=ft.Border.all(1, borde), border_radius=10, padding=ft.Padding.all(14),
                content=ft.Row(
                    controls=[
                        insignia_circular(ic, borde, size=30),
                        ft.Column(
                            controls=[
                                ft.Text("Objetivo cumplido" if cumplido else "Objetivo no cumplido", size=14, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                                ft.Text(resultado.mensaje, size=12.5, color=tema.TEXTO_SUAVE),
                            ],
                            spacing=1,
                        ),
                    ],
                    spacing=12,
                ),
            )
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

    def _analisis_punto_compacto(resultado, punto):
        color_t, _ = _color_de_tipo(punto.tipo)

        bloque_lagrangiano = _bloque_numerado(
            1, "Lagrangiano y punto crítico",
            ft.Column(
                controls=[
                    imagen_formula(resultado.lagrangiano_img, height=30),
                    ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text("Punto crítico:", size=12, color=tema.TEXTO_SUAVE),
                                    imagen_formula(punto.coordenadas_img, height=28),
                                ],
                                spacing=2,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "Multiplicador:" if len(punto.lambdas_imgs) == 1 else "Multiplicadores:",
                                        size=12, color=tema.TEXTO_SUAVE,
                                    ),
                                    ft.Row(
                                        controls=[imagen_formula(img, height=28) for img in punto.lambdas_imgs],
                                        spacing=12, wrap=True,
                                    ),
                                ],
                                spacing=2,
                            ),
                        ],
                        spacing=28,
                        wrap=True,
                    ),
                ],
                spacing=8,
            ),
        )

        bloque_hessiana_f = _bloque_numerado(
            2, "Hessiana de f y sus menores △ₖ",
            ft.Column(
                controls=[
                    imagen_formula(punto.hessiana_f_img, height=60),
                    ft.Row(
                        controls=[imagen_formula(img, height=26) for img in punto.menores_f_imgs],
                        spacing=16, wrap=True,
                    ),
                ],
                spacing=8,
            ),
        )

        bloque_hessiana = _bloque_numerado(
            3, "Hessiana orlada",
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            imagen_formula(punto.hessiana_orlada_img, height=70),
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
                    ft.Text(f"Menores usados: {punto.menores_orlada_str}", size=11.5, color=tema.TEXTO_SUAVE),
                ],
                spacing=6,
            ),
        )

        bloque_clasificacion = _bloque_numerado(
            4, "Clasificación del punto",
            ft.Container(
                bgcolor=_color_de_tipo(punto.tipo)[1],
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
            5, "Valor de la función en el punto",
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

        return ft.Column(
            controls=[bloque_lagrangiano, bloque_hessiana_f, bloque_hessiana, bloque_clasificacion, bloque_valor],
            spacing=16,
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

    def _interpretacion(resultado, punto):
        """Texto de interpretación propio de cada caso (sección 7): distingue
        óptimo global (teorema de convexidad) de local (Hessiana orlada), avisa
        cuando es un punto de silla, y explica λ con las unidades del contexto
        si el usuario las dio."""
        textos = []
        if "global" in punto.tipo:
            textos.append(
                f"Como la(s) restricción(es) son lineales y f es "
                f"{'convexa' if resultado.convexidad_f == 'convexa' else 'cóncava'} en todo su dominio, este "
                f"resultado es un óptimo GLOBAL (teorema de convexidad): ningún otro punto que cumpla "
                f"la(s) restricción(es) da un valor mejor de f, no solo los puntos cercanos."
            )
        elif "silla" in punto.tipo:
            textos.append(
                "Este punto NO es un extremo de f: es un punto de silla. Cerca de él, f crece en "
                "alguna dirección factible y decrece en otra, así que no es ni el mejor ni el peor valor."
            )
        else:
            textos.append(
                "Este resultado es un óptimo LOCAL (Hessiana orlada): es el mejor valor de f entre los "
                "puntos cercanos que cumplen la(s) restricción(es), pero sin más información no se puede "
                "asegurar que sea el mejor de todos los puntos factibles posibles."
            )

        contexto = (_estado_guardado.get("contexto") or "").strip()
        for lt_img, lv in zip(punto.lambdas_imgs, punto.lambdas_valores):
            if contexto:
                textos.append(
                    f"Interpretación de λ = {lv}: por cada unidad que se relaje esa restricción, el valor "
                    f"óptimo de f cambiaría aproximadamente en {lv} (contexto: {contexto})."
                )
            else:
                textos.append(
                    f"λ = {lv} mide la sensibilidad del óptimo ante un cambio marginal en esa restricción "
                    "(\"precio sombra\": cuánto mejoraría f si se relajara un poco el recurso limitado)."
                )

        return ft.Column(
            controls=[ft.Text(t, size=12.5, color=tema.TEXTO_SUAVE) for t in textos],
            spacing=6,
        )

    def _conclusion(resultado):
        if not resultado.puntos:
            return None
        p = resultado.puntos[0]
        plural = len(resultado.restricciones) > 1
        intro = (
            f"El punto {p.coordenadas_str} es un {p.tipo} de f, sujeta a "
            f"{'las restricciones' if plural else 'la restricción'}:"
        )
        # Todo lo matemático (f, restricciones, valor) se renderiza en LaTeX;
        # nunca se interpola la expresión sympy como texto plano (eso saldría
        # como código Python, p. ej. "2*x**2 + x*y").
        return tarjeta_resultado(
            "CONCLUSIÓN",
            ft.Row(
                controls=[
                    icono(iconos.IDEA, size=20, color=tema.ACENTO),
                    ft.Column(
                        controls=[
                            ft.Text(intro, size=13, color=tema.TEXTO),
                            ft.Row(
                                controls=[imagen_formula(img, height=24) for img in resultado.restricciones_imgs],
                                spacing=12, wrap=True,
                            ),
                            imagen_formula(p.valor_funcion_img, height=28),
                            ft.Container(height=4),
                            _interpretacion(resultado, p),
                        ],
                        spacing=6, expand=True,
                    ),
                ],
                spacing=10,
            ),
            col=COL_COMPLETA,
            bgcolor=tema.AZUL_CLARO,
        )

    def _boton_exportar(resultado):
        texto_estado = ft.Text("", size=11.5, color=tema.TEXTO_SUAVE)

        def on_exportar(e):
            try:
                ruta = exportar_lagrange_docx(resultado)
                texto_estado.value = f"Guardado en {ruta}"
                texto_estado.color = tema.VERDE
            except Exception as ex:
                texto_estado.value = f"No se pudo exportar: {ex}"
                texto_estado.color = tema.ERROR
            page.update()

        boton = ft.TextButton(
            content=ft.Row(
                [icono(iconos.RESULTADO, size=14, color=tema.ACENTO), ft.Text("Exportar a Word", size=12)],
                spacing=6, tight=True,
            ),
            on_click=on_exportar,
        )
        return ft.Row(controls=[boton, texto_estado], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER, wrap=True)

    def _pestania_resultado(resultado):
        # Sección 6: lo primero que se ve es el resumen con la respuesta final
        # (banner + conclusión), antes de la derivación completa paso a paso
        # — así no hace falta bajar/cambiar de pestaña para saber el resultado.
        controles = [_banner_estado(resultado), _boton_exportar(resultado)]

        if resultado.puntos:
            conclusion = _conclusion(resultado)
            if conclusion:
                controles.append(conclusion)

            miniatura = _grafica_miniatura(resultado)
            if miniatura:
                controles.append(ft.ResponsiveRow(controls=[miniatura], spacing=16, run_spacing=16))

            varios = len(resultado.puntos) > 1
            for punto in resultado.puntos:
                _, fondo_t = _color_de_tipo(punto.tipo)
                controles.append(tarjeta_resultado(
                    "ANÁLISIS DEL PUNTO CRÍTICO" if not varios else f"ANÁLISIS DE X*_{punto.indice}",
                    _analisis_punto_compacto(resultado, punto),
                    col=COL_COMPLETA,
                    bgcolor=fondo_t if varios else None,
                ))

        return _pagina_pestania(controles)

    # ---------------------------------------------------------------- PESTAÑA SOLUCIÓN
    def _pestania_solucion(resultado):
        if not resultado.puntos:
            tarjetas = [
                tarjeta_resultado("SOLUCIÓN", ft.Text(resultado.mensaje, size=13, color=tema.TEXTO_SUAVE), col=COL_COMPLETA)
            ]
            for p in resultado.puntos_no_regulares:
                tarjetas.append(tarjeta_resultado(
                    "PUNTO NO REGULAR (candidato a óptimo)",
                    ft.Column(
                        controls=[
                            imagen_formula(p.coords_img, height=28),
                            imagen_formula(p.valor_funcion_img, height=28),
                            ft.Text(
                                "Ahí los gradientes de las restricciones no son independientes: "
                                "Lagrange no lo ve en el sistema ∇L = 0, pero igual puede ser el óptimo.",
                                size=12, color=tema.TEXTO_SUAVE,
                            ),
                        ],
                        spacing=6,
                    ),
                    col=COL_COMPLETA,
                ))
            return _pagina_pestania(tarjetas)

        tarjetas_puntos = []
        for p in resultado.puntos:
            color_t, fondo_t = _color_de_tipo(p.tipo)
            tarjetas_puntos.append(tarjeta_resultado(
                f"PUNTO CRÍTICO X*_{p.indice} ({p.clasificacion.upper()})",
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
                        ft.Text(
                            "Multiplicador λ:" if len(p.lambdas_imgs) == 1 else "Multiplicadores λᵢ:",
                            size=11, color=tema.TEXTO_SUAVE, weight=ft.FontWeight.BOLD,
                        ),
                        ft.Row(controls=[imagen_formula(img, height=26) for img in p.lambdas_imgs], spacing=10, wrap=True),
                        ft.Text("Hessiana de f:", size=11, color=tema.TEXTO_SUAVE, weight=ft.FontWeight.BOLD),
                        imagen_formula(p.hessiana_f_img, height=50),
                        ft.Row(controls=[imagen_formula(img, height=24) for img in p.menores_f_imgs], spacing=10, wrap=True),
                        ft.Container(
                            content=ft.Text("Hessiana orlada evaluada:", size=11, color=tema.TEXTO_SUAVE, weight=ft.FontWeight.BOLD),
                            tooltip="Hessiana de L bordeada por los gradientes de las restricciones. Sus menores "
                                    "principales (de orden 2m+1 en adelante) dicen si el punto es mínimo, máximo o silla.",
                        ),
                        imagen_formula(p.hessiana_orlada_img, height=60),
                        ft.Text(f"Menores de la orlada: {p.menores_orlada_str}", size=11, color=tema.TEXTO_SUAVE),
                        ft.Container(height=4),
                        insignia(p.clasificacion.upper(), color_t),
                    ],
                    spacing=4,
                ),
                bgcolor=fondo_t,
                col=COL_MITAD,
            ))

        return _pagina_pestania([ft.ResponsiveRow(controls=tarjetas_puntos, spacing=16, run_spacing=16)])

    # ---------------------------------------------------------------- PESTAÑA EXPLICACIÓN DEL MÉTODO
    def _pestania_explicacion(resultado):
        lineas = [
            ft.Text("PROCEDIMIENTO ANALÍTICO DETALLADO", size=16, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
            ft.Text(
                "Resolución paso a paso siguiendo el método de los multiplicadores de Lagrange.",
                size=12.5, color=tema.TEXTO_SUAVE,
            ),
            ft.Container(height=6),
        ]

        titulo_paso1 = "Paso 1. Identificar la función y la restricción" if len(resultado.restricciones) == 1 else "Paso 1. Identificar la función y las restricciones"
        lineas.append(ft.Text(titulo_paso1, size=14.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO))
        lineas.append(imagen_formula(resultado.funcion_img, height=32))
        for img in resultado.restricciones_imgs:
            lineas.append(imagen_formula(img, height=28))
        lineas.append(ft.Text(
            f"Variables independientes detectadas: {resultado.variables_str} (dimensión n = {len(resultado.variables)}, "
            f"con {len(resultado.restricciones)} restricción(es)).",
            size=13, color=tema.TEXTO_SUAVE,
        ))
        lineas.append(ft.Container(height=8))

        titulo_paso2 = "Paso 2. Construir el Lagrangiano L = f − λ·g" if len(resultado.restricciones) == 1 else "Paso 2. Construir el Lagrangiano L = f − Σ λᵢ·gᵢ"
        lineas.append(ft.Text(titulo_paso2, size=14.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO))
        lineas.append(ft.Text(
            "Cada multiplicador λᵢ convierte una restricción en una copia «ponderada» que se resta "
            "de la función objetivo, transformando el problema con restricciones en uno sin ellas:"
            if len(resultado.restricciones) > 1 else
            "El multiplicador λ convierte el problema con restricción en uno sin restricciones, "
            "sumando una copia «ponderada» de la restricción a la función objetivo:",
            size=12.5, color=tema.TEXTO_SUAVE,
        ))
        lineas.append(imagen_formula(resultado.lagrangiano_img, height=32))
        lineas.append(ft.Container(height=8))

        plural_restricciones = len(resultado.restricciones) > 1
        lineas.append(ft.Text("Paso 3. Plantear la condición ∇L = 0 y resolver", size=14.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO))
        lineas.append(ft.Text(
            ("Las derivadas parciales de L respecto a cada variable y a cada λᵢ deben anularse "
             "(las últimas ecuaciones son, en realidad, las restricciones originales):")
            if plural_restricciones else
            ("Las derivadas parciales de L respecto a cada variable y a λ deben anularse "
             "(la última ecuación es, en realidad, la restricción original):"),
            size=12.5, color=tema.TEXTO_SUAVE,
        ))
        for img in resultado.sistema_imgs:
            lineas.append(imagen_formula(img, height=28))

        if resultado.pasos_gauss_jordan:
            lineas.append(ft.Container(height=6))
            lineas.append(ft.Text(
                "El sistema es lineal: se resuelve con Gauss-Jordan, mostrando cada operación de fila "
                "sobre la matriz aumentada [A | b] hasta llegar a la forma escalonada reducida:",
                size=12.5, color=tema.TEXTO_SUAVE,
            ))
            for descripcion, imagen in resultado.pasos_gauss_jordan:
                lineas.append(ft.Column(
                    controls=[
                        ft.Text(descripcion, size=11.5, color=tema.TEXTO_SUAVE),
                        imagen_formula(imagen, height=50),
                    ],
                    spacing=2,
                ))
            lineas.append(ft.Container(height=6))

        if resultado.puntos:
            texto_hallazgo = (
                "Al resolver el sistema se halló 1 punto crítico real:" if len(resultado.puntos) == 1
                else f"Al resolver el sistema se hallaron {len(resultado.puntos)} puntos críticos reales:"
            )
            lineas.append(ft.Text(texto_hallazgo, size=13, color=tema.TEXTO, weight=ft.FontWeight.BOLD))
            for p in resultado.puntos:
                lineas.append(ft.Row(
                    controls=[
                        ft.Text(f"• X*_{p.indice}:", size=13, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
                        imagen_formula(p.coordenadas_img, height=26),
                        *[imagen_formula(img, height=26) for img in p.lambdas_imgs],
                        ft.Text("→", size=13, color=tema.TEXTO_SUAVE),
                        imagen_formula(p.valor_funcion_img, height=26),
                    ],
                    spacing=8, vertical_alignment=ft.CrossAxisAlignment.CENTER, wrap=True,
                ))
        else:
            lineas.append(ft.Text(resultado.mensaje, size=13, color=tema.AMBAR))
        lineas.append(ft.Container(height=8))

        lineas.append(ft.Text("Paso 4. Hessiana de f y teorema de convexidad", size=14.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO))
        lineas.append(ft.Text(
            "Antes de usar la Hessiana orlada se intenta primero el teorema de convexidad "
            "(da resultados globales, no solo locales): se calcula la Hessiana de f (no de L) "
            "y se miran los signos de sus menores principales △ₖ.",
            size=12.5, color=tema.TEXTO_SUAVE,
        ))
        lineas.append(imagen_formula(resultado.hessiana_f_img, height=60))
        if resultado.restricciones_lineales and resultado.convexidad_f in ("convexa", "concava"):
            texto_teorema = (
                "Las restricciones son lineales y f es "
                f"{'convexa' if resultado.convexidad_f == 'convexa' else 'cóncava'} en todo su dominio "
                "(Hessiana constante, menores con signo uniforme): el teorema aplica, así que todo "
                f"punto crítico será un {'mínimo' if resultado.convexidad_f == 'convexa' else 'máximo'} global."
            )
        else:
            motivo = (
                "alguna restricción no es lineal" if not resultado.restricciones_lineales
                else "f no es convexa ni cóncava en todo su dominio (o su Hessiana no es constante)"
            )
            texto_teorema = f"El teorema de convexidad no aplica aquí porque {motivo}: se pasa a la Hessiana orlada (local)."
        lineas.append(ft.Text(texto_teorema, size=12.5, color=tema.TEXTO, weight=ft.FontWeight.W_500))
        lineas.append(ft.Container(height=8))

        lineas.append(ft.Text("Paso 5. Construir la Hessiana orlada", size=14.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO))
        lineas.append(ft.Text(
            ("Se usa cuando el teorema de convexidad no aplica. Se bordea la Hessiana de L (respecto a "
             "las variables) con los gradientes de todas las restricciones, en las primeras filas y columnas:")
            if plural_restricciones else
            ("Se usa cuando el teorema de convexidad no aplica. Se bordea la Hessiana de L (respecto a "
             "las variables) con el gradiente de la restricción, en la primera fila y columna:"),
            size=12.5, color=tema.TEXTO_SUAVE,
        ))
        lineas.append(imagen_formula(resultado.hessiana_orlada_img, height=70))
        lineas.append(ft.Container(height=8))

        lineas.append(ft.Text(
            "Paso 6. Evaluar en cada punto crítico y clasificar", size=14.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO,
        ))
        lineas.append(ft.Text(
            "Se miran los signos de los últimos n − m menores principales de la Hessiana orlada "
            "(los de orden 2m+1, 2m+2, ..., m+n): si todos tienen el signo de (−1)ᵐ, es un mínimo local; "
            "si alternan empezando por el signo de (−1)ᵐ⁺¹, es un máximo local; si no siguen ninguno de "
            "los dos patrones, es un punto de silla.",
            size=12.5, color=tema.TEXTO_SUAVE,
        ))

        if resultado.puntos:
            for p in resultado.puntos:
                color_t, _ = _color_de_tipo(p.tipo)
                lineas.append(ft.Container(
                    bgcolor=tema.TARJETA, border=ft.Border.all(1, tema.BORDE), border_radius=10,
                    padding=ft.Padding.all(14),
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(f"Evaluación en X*_{p.indice} {p.coordenadas_str}:", size=13.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                                    insignia(p.clasificacion.upper(), color_t),
                                ],
                                spacing=10,
                            ),
                            ft.Text(p.detalle_clasificacion, size=12.5, color=tema.TEXTO_SUAVE),
                            ft.Text(f"Menores de la Hessiana orlada: {p.menores_orlada_str}", size=12, color=tema.TEXTO_SUAVE),
                        ],
                        spacing=6,
                    ),
                ))
        else:
            lineas.append(ft.Text("No hay puntos críticos para clasificar.", size=13, color=tema.TEXTO_SUAVE))

        if resultado.comparacion_sustitucion:
            comp = resultado.comparacion_sustitucion
            lineas.append(ft.Container(height=10))
            lineas.append(ft.Text(
                "Modo de estudio: comprobación por sustitución (sin Lagrange)",
                size=14.5, weight=ft.FontWeight.BOLD, color=tema.TEXTO,
            ))
            lineas.append(ft.Text(
                f"Como hay una sola restricción, se puede despejar {comp['variable_despejada']} de ella y "
                "sustituirla en f, convirtiendo el problema en uno sin restricciones (una variable menos). "
                "Este es un camino alternativo para comprobar el resultado, no lo que usa Lagrange:",
                size=12.5, color=tema.TEXTO_SUAVE,
            ))
            lineas.append(imagen_formula(comp["despeje_img"], height=28))
            lineas.append(imagen_formula(comp["f_sustituida_img"], height=30))
            lineas.append(ft.Text("Puntos críticos de la función sustituida (sin restricción):", size=12.5, color=tema.TEXTO, weight=ft.FontWeight.W_500))
            for pto in comp["puntos"]:
                color_t, _ = _color_de_tipo(pto["tipo"])
                lineas.append(ft.Row(
                    controls=[
                        imagen_formula(pto["coords_img"], height=26),
                        insignia(pto["tipo"].upper(), color_t),
                        imagen_formula(pto["valor_img"], height=26),
                    ],
                    spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER, wrap=True,
                ))
            lineas.append(ft.Text(
                "Esto debería coincidir con los puntos que dio Lagrange (salvo la rama de la raíz elegida "
                "al despejar, si la restricción tenía más de una).",
                size=11.5, color=tema.TEXTO_SUAVE,
            ))

        return _pagina_pestania(lineas)

    # ---------------------------------------------------------------- PESTAÑA GRÁFICA
    def _pestania_grafica(resultado):
        if resultado.redibujar_superficie_3v is not None:
            try:
                superficie_3v = grafica_3d_rotable(page, resultado.redibujar_superficie_3v, azimut=-60, elevacion=22)
            except Exception as ex:
                return _pagina_pestania([
                    tarjeta_resultado("GRÁFICA", ft.Text(f"No se pudo graficar: {ex}", color=tema.ERROR), col=COL_COMPLETA)
                ])
            return _pagina_pestania([
                tarjeta_resultado(
                    "SUPERFICIE DE LA RESTRICCIÓN, COLOREADA POR f",
                    ft.Column(
                        controls=[
                            ft.Text(
                                "Con 3 variables y 1 restricción no hay un z = f(x, y) simple para graficar; "
                                "en cambio, se muestra la superficie que define la restricción (ej. una esfera) "
                                "con el color indicando el valor de f en cada punto de ella.",
                                size=12, color=tema.TEXTO_SUAVE,
                            ),
                            superficie_3v,
                        ],
                        spacing=8,
                    ),
                    col=COL_COMPLETA,
                )
            ])

        if resultado.redibujar_superficie is None:
            return _pagina_pestania([
                tarjeta_resultado(
                    "GRÁFICA",
                    ft.Text(
                        f"La gráfica está disponible para funciones de 2 variables, o de 3 variables con 1 "
                        f"restricción (esta tiene {len(resultado.variables)}: {resultado.variables_str}, "
                        f"con {len(resultado.restricciones)} restricción(es)).",
                        size=13, color=tema.TEXTO_SUAVE,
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
                        "CURVAS DE NIVEL Y RESTRICCIÓN",
                        ft.Column(
                            controls=[
                                ft.Text(
                                    "La línea marca g(x, y) = 0; el óptimo está donde una curva de "
                                    "nivel de f es tangente a esa línea.",
                                    size=12, color=tema.TEXTO_SUAVE,
                                ),
                                curvas,
                            ],
                            spacing=8,
                        ),
                        col=COL_MITAD,
                    ),
                ],
                spacing=16, run_spacing=16,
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
        txt_funcion = input_funcion.value.strip()
        txts_restricciones = [c.value.strip() for c in campos_restriccion if c.value and c.value.strip()]
        _guardar_campos()
        if not txt_funcion or not txts_restricciones:
            mensaje_error.value = "Ingresa la función objetivo y al menos una restricción antes de resolver."
            mensaje_error.visible = True
            campo_variables.value = ""
            resultado_slot.content = marcador_vacio
            page.update()
            return

        mensaje_error.visible = False
        try:
            resultado = resolver_lagrange(txt_funcion, txts_restricciones, objetivo=campo_objetivo.value or "analizar")
            _estado_guardado["resultado"] = resultado
            campo_variables.value = resultado.variables_str
            resultado_slot.content = _construir_tabs(resultado)

            entrada_historial = {
                "funcion": txt_funcion,
                "restricciones": list(txts_restricciones),
                "contexto": campo_contexto.value,
                "objetivo": campo_objetivo.value or "analizar",
            }
            historial = _estado_guardado["historial"]
            historial = [h for h in historial if not (h["funcion"] == entrada_historial["funcion"] and h["restricciones"] == entrada_historial["restricciones"])]
            historial.insert(0, entrada_historial)
            _estado_guardado["historial"] = historial[:MAX_HISTORIAL]
            _reconstruir_historial()
        except Exception as ex:
            _estado_guardado["resultado"] = None
            campo_variables.value = ""
            mensaje_error.value = f"Error al procesar la función: {ex}"
            mensaje_error.visible = True
        page.update()

    def on_limpiar(e=None):
        input_funcion.value = ""
        _fijar_restricciones([""])
        campo_contexto.value = ""
        campo_objetivo.value = "analizar"
        campo_variables.value = ""
        _estado_guardado["funcion"] = ""
        _estado_guardado["restricciones"] = [""]
        _estado_guardado["contexto"] = ""
        _estado_guardado["objetivo"] = "analizar"
        _estado_guardado["resultado"] = None
        mensaje_error.visible = False
        resultado_slot.content = marcador_vacio
        page.update()

    def cargar_ejemplo(funcion_ejemplo, restricciones_ejemplo):
        def handler(e):
            input_funcion.value = funcion_ejemplo
            _fijar_restricciones(list(restricciones_ejemplo))
            _estado_guardado["funcion"] = funcion_ejemplo
            _estado_guardado["restricciones"] = list(restricciones_ejemplo)
            _estado_guardado["resultado"] = None
            on_resolver()
        return handler

    estilo_boton_recto = ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8))

    boton_resolver = ft.Button(
        content=ft.Row(
            [icono(iconos.RESOLVER, size=16, color=tema.TEXTO_INVERSO), ft.Text("Resolver", weight=ft.FontWeight.BOLD)],
            spacing=6, tight=True, alignment=ft.MainAxisAlignment.CENTER,
        ),
        bgcolor=tema.PRIMARIO, color=tema.TEXTO_INVERSO, height=tema.ALTURA_CONTROL,
        style=estilo_boton_recto, on_click=on_resolver, expand=True,
    )

    boton_limpiar = ft.TextButton(
        content=ft.Row(
            [icono(iconos.LIMPIAR, size=15, color=tema.TEXTO_SUAVE), ft.Text("Limpiar")],
            spacing=6, tight=True,
        ),
        on_click=on_limpiar,
    )

    chips_ejemplos = []
    for titulo, funcion_ej, restricciones_ej in EJEMPLOS:
        chips_ejemplos.append(
            ft.Container(
                content=ft.Text(titulo, size=11.5, color=tema.ACENTO, weight=ft.FontWeight.W_500),
                bgcolor=tema.AZUL_CLARO,
                padding=ft.Padding.symmetric(vertical=5, horizontal=10),
                border_radius=16,
                ink=True,
                tooltip=f"{funcion_ej}   ·   {' ; '.join(restricciones_ej)}",
                on_click=cargar_ejemplo(funcion_ej, restricciones_ej),
            )
        )

    tarjeta_datos = tarjeta_resultado(
        "DATOS DEL PROBLEMA",
        ft.Column(
            controls=[
                ft.Text("Función objetivo  f(x₁, x₂, ...)", size=12.5, color=tema.TEXTO_SUAVE),
                input_funcion,
                ft.Row(
                    controls=[
                        ft.Text("Restricción(es)  gᵢ(x) = 0", size=12.5, color=tema.TEXTO_SUAVE, expand=True),
                        boton_agregar_restriccion,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                filas_restriccion,
                campo_variables,
                ft.Text("¿Qué querés hacer?", size=12.5, color=tema.TEXTO_SUAVE),
                campo_objetivo,
                ft.Text("Contexto de las variables (opcional)", size=12.5, color=tema.TEXTO_SUAVE),
                campo_contexto,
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
        esquina=_icono_lambda(),
    )

    pasos_metodo = ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Text(str(i), size=12, weight=ft.FontWeight.BOLD, color=tema.TEXTO_INVERSO),
                        width=22, height=22, bgcolor=tema.MORADO, border_radius=999,
                        alignment=ft.Alignment(0, 0),
                    ),
                    ft.Text(paso, size=12.5, color=tema.TEXTO, expand=True),
                ],
                spacing=10, vertical_alignment=ft.CrossAxisAlignment.START,
            )
            for i, paso in enumerate(PASOS_METODO, start=1)
        ],
        spacing=10,
    )

    consejo = ft.Container(
        bgcolor=tema.MORADO_CLARO,
        border_radius=10,
        padding=ft.Padding.all(12),
        content=ft.Row(
            controls=[
                icono(iconos.IDEA, size=18, color=tema.MORADO),
                ft.Text(
                    "λ (el multiplicador) mide cuánto cambiaría el valor óptimo de f si se relajara "
                    "un poco la restricción: es la \"tasa de cambio\" del óptimo respecto al recurso limitado.",
                    size=12, color=tema.TEXTO, expand=True,
                ),
            ],
            spacing=10,
        ),
    )

    tarjeta_info_metodo = tarjeta_resultado(
        "INFORMACIÓN DEL MÉTODO",
        ft.Column(
            controls=[
                ft.Text("El método de Lagrange se basa en:", size=12.5, color=tema.TEXTO_SUAVE),
                pasos_metodo,
                consejo,
            ],
            spacing=12,
        ),
        col=COL_COMPLETA,
        esquina=icono(iconos.INFORMACION, size=20, color=tema.MORADO),
    )

    historial_lista = ft.Column(spacing=6)

    def _resumen_historial(entrada):
        restr = " ; ".join(entrada["restricciones"])
        return f"{entrada['funcion']}   |   {restr}"

    def cargar_historial(entrada):
        def handler(e):
            input_funcion.value = entrada["funcion"]
            _fijar_restricciones(list(entrada["restricciones"]))
            campo_contexto.value = entrada.get("contexto", "")
            campo_objetivo.value = entrada.get("objetivo", "analizar")
            _estado_guardado["funcion"] = entrada["funcion"]
            _estado_guardado["restricciones"] = list(entrada["restricciones"])
            _estado_guardado["contexto"] = entrada.get("contexto", "")
            _estado_guardado["objetivo"] = entrada.get("objetivo", "analizar")
            _estado_guardado["resultado"] = None
            on_resolver()
        return handler

    def _reconstruir_historial():
        filas = []
        for entrada in _estado_guardado["historial"]:
            filas.append(ft.Container(
                content=ft.Text(_resumen_historial(entrada), size=11.5, color=tema.TEXTO, no_wrap=True),
                bgcolor=tema.FONDO,
                padding=ft.Padding.symmetric(vertical=6, horizontal=10),
                border_radius=8,
                ink=True,
                tooltip="Volver a resolver este ejercicio",
                on_click=cargar_historial(entrada),
            ))
        historial_lista.controls = filas
        tarjeta_historial.visible = bool(filas)

    tarjeta_historial = tarjeta_resultado(
        "HISTORIAL",
        ft.Column(
            controls=[
                ft.Text(
                    "Últimos ejercicios resueltos en esta sesión (clic para volver a verlos):",
                    size=12, color=tema.TEXTO_SUAVE,
                ),
                historial_lista,
            ],
            spacing=8,
        ),
        col=COL_COMPLETA,
    )
    _reconstruir_historial()

    columna_izquierda = ft.Container(
        col=COL_ENTRADA,
        content=ft.Column(controls=[tarjeta_datos, tarjeta_info_metodo, tarjeta_historial], spacing=16),
    )
    columna_derecha = ft.Container(col=COL_TABS, content=resultado_slot)

    if precarga and input_funcion.value and any(c.value for c in campos_restriccion):
        on_resolver()

    encabezado = ft.Container(
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=12,
        padding=ft.Padding.all(18),
        content=ft.Row(
            controls=[
                ft.Container(
                    content=_icono_lambda(size=28),
                    bgcolor=tema.MORADO_CLARO,
                    padding=ft.Padding.all(12),
                    border_radius=12,
                ),
                ft.Column(
                    controls=[
                        ft.Text("Multiplicadores de Lagrange", size=20, weight=ft.FontWeight.BOLD, color=tema.TEXTO),
                        ft.Text(
                            "Optimiza funciones de varias variables sujetas a una o más restricciones de "
                            "igualdad, transformando el problema con el Lagrangiano.",
                            size=13, color=tema.TEXTO_SUAVE,
                        ),
                    ],
                    spacing=3, expand=True,
                ),
            ],
            spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    return [
        encabezado,
        ft.ResponsiveRow(controls=[columna_izquierda, columna_derecha], spacing=16, run_spacing=16),
    ]
