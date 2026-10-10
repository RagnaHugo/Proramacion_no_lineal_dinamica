"""Widgets reutilizables entre vistas (inicio, módulos, etc.)."""

import asyncio
import math

import libreria_grafica_hugo as ft

from logica.graficador import (
    ASPECTO_FIGURA, ASPECTO_FIGURA_2V, EJES_ANCHO, EJES_IZQUIERDA, graficar_funcion, rango_visible,
)
from logica.parser import interpretar_funcion

from . import iconos, tema

BORDE_RECTO = ft.RoundedRectangleBorder(radius=0)

FACTOR_BOTON_ZOOM = 0.5
FRACCION_DESPLAZAMIENTO = 0.25
SENSIBILIDAD_RUEDA = 0.0015
ANCHO_MINIMO_VENTANA = 1e-7
ANCHO_MAXIMO_VENTANA = 1e7
MAX_IMAGENES_EN_CACHE = 40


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
        padding=ft.Padding.all(24),
        content=ft.Column(
            controls=controles,
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
    )


def leer_numero(campo, etiqueta):
    """Lee el número escrito en un TextField; si está vacío o no es un
    número, lanza un ValueError con un mensaje claro para el usuario."""
    texto = campo.value.strip()
    if not texto:
        raise ValueError(f"Ingresa un valor para «{etiqueta}».")
    try:
        return float(texto)
    except ValueError:
        raise ValueError(f"«{etiqueta}» debe ser un número (ingresaste: {texto}).")


def _texto_numero(valor):
    """Número para mostrar en un campo de la gráfica (sin decimales de sobra)."""
    return f"{valor:.6g}"


def _boton_de_texto(texto, on_click):
    return ft.TextButton(
        content=ft.Text(texto, color=tema.ACENTO, size=13),
        style=ft.ButtonStyle(shape=BORDE_RECTO),
        on_click=on_click,
    )


def _boton_pequeno(simbolo, ayuda, on_click):
    """Botón cuadrado chico con un símbolo (+, −, ◀, ▶)."""
    return ft.Container(
        content=ft.Text(simbolo, size=16, weight=ft.FontWeight.BOLD, color=tema.ACENTO),
        width=34,
        height=34,
        alignment=ft.Alignment(0, 0),
        bgcolor=tema.TARJETA,
        border=ft.Border.all(1, tema.BORDE),
        border_radius=6,
        ink=True,
        tooltip=ayuda,
        on_click=on_click,
    )


def grafica_con_zoom(page, redibujar, x_min, x_max, ancho_completo=False):
    """Gráfica con zoom: rueda del mouse (acerca en el punto del cursor), botones
    o intervalo escrito. `redibujar(x_min, x_max)` devuelve la imagen para esa
    ventana. Como dibujarla tarda ~0.2 s, se muestra al instante la imagen
    actual estirada, se dibuja en segundo plano solo la última ventana pedida
    y se guardan en caché las ya dibujadas."""
    inicial = (x_min, x_max)
    estado = {
        "objetivo": inicial,
        "mostrada": inicial,
        "renderizando": False,
        "ancho_px": 0.0,
    }
    cache = {}

    def clave_de(ventana):
        return (f"{ventana[0]:.10g}", f"{ventana[1]:.10g}")

    def guardar_en_cache(ventana, imagen_dibujada):
        if len(cache) >= MAX_IMAGENES_EN_CACHE:
            cache.pop(next(iter(cache)))
        cache[clave_de(ventana)] = imagen_dibujada

    imagen = ft.Image(src=redibujar(x_min, x_max), fit=ft.BoxFit.FILL, gapless_playback=True)
    guardar_en_cache(inicial, imagen.src)
    lienzo = ft.Container(content=imagen)
    visor = ft.Container(content=lienzo, aspect_ratio=ASPECTO_FIGURA, clip_behavior=ft.ClipBehavior.HARD_EDGE)

    campo_x_min = ft.TextField(label="x mínimo", value=_texto_numero(x_min), width=130, height=46,
                               content_padding=ft.Padding.symmetric(vertical=6, horizontal=10), text_size=13)
    campo_x_max = ft.TextField(label="x máximo", value=_texto_numero(x_max), width=130, height=46,
                               content_padding=ft.Padding.symmetric(vertical=6, horizontal=10), text_size=13)
    mensaje = ft.Text("", size=12, color=tema.ERROR)

    def aplicar_vista_previa():
        """Estira la imagen mostrada para aparentar la ventana objetivo. Un x se
        dibuja en la fracción L + A·(x - inicio)/ancho de la imagen; pasar de una
        ventana a otra es  nueva = k·vieja + c, o sea escalar k veces respecto a
        un pivote p = c/(1 - k)."""
        mostrada_min, mostrada_max = estado["mostrada"]
        objetivo_min, objetivo_max = estado["objetivo"]
        ancho_mostrada = mostrada_max - mostrada_min
        ancho_objetivo = objetivo_max - objetivo_min

        k = ancho_mostrada / ancho_objetivo
        c = (EJES_IZQUIERDA - EJES_ANCHO * objetivo_min / ancho_objetivo) \
            - k * (EJES_IZQUIERDA - EJES_ANCHO * mostrada_min / ancho_mostrada)

        lienzo.scale = None
        lienzo.offset = None
        if abs(1 - k) < 1e-6:
            if abs(c) > 1e-9:
                lienzo.offset = ft.Offset(c, 0)
        else:
            pivote = c / (1 - k)
            lienzo.scale = ft.Scale(scale_x=k, scale_y=1.0, alignment=ft.Alignment(2 * pivote - 1, 0))

    async def dibujar_en_segundo_plano():
        """Dibuja la ventana objetivo y repite mientras aparezca una más reciente."""
        try:
            while estado["objetivo"] != estado["mostrada"]:
                ventana = estado["objetivo"]
                if clave_de(ventana) in cache:
                    nueva_imagen = cache[clave_de(ventana)]
                else:
                    nueva_imagen = await asyncio.to_thread(redibujar, ventana[0], ventana[1])
                    guardar_en_cache(ventana, nueva_imagen)
                imagen.src = nueva_imagen
                estado["mostrada"] = ventana
                aplicar_vista_previa()
                page.update()
        except Exception as ex:
            estado["objetivo"] = estado["mostrada"]
            campo_x_min.value = _texto_numero(estado["mostrada"][0])
            campo_x_max.value = _texto_numero(estado["mostrada"][1])
            aplicar_vista_previa()
            mensaje.value = f"No se pudo dibujar esa ventana: {ex}"
            page.update()
        finally:
            estado["renderizando"] = False

    def pedir_ventana(nuevo_min, nuevo_max):
        ancho = nuevo_max - nuevo_min
        if not (math.isfinite(nuevo_min) and math.isfinite(nuevo_max)):
            return
        if not ANCHO_MINIMO_VENTANA < ancho < ANCHO_MAXIMO_VENTANA:
            return
        estado["objetivo"] = (nuevo_min, nuevo_max)
        campo_x_min.value = _texto_numero(nuevo_min)
        campo_x_max.value = _texto_numero(nuevo_max)
        mensaje.value = ""
        aplicar_vista_previa()
        page.update()
        if not estado["renderizando"]:
            estado["renderizando"] = True
            page.run_task(dibujar_en_segundo_plano)

    def escalar_ventana(factor, fraccion_fija=0.5):
        """Multiplica el ancho de la ventana por `factor` dejando fijo el punto
        que está a `fraccion_fija` de ella (0.5 = centro)."""
        objetivo_min, objetivo_max = estado["objetivo"]
        punto_fijo = objetivo_min + fraccion_fija * (objetivo_max - objetivo_min)
        pedir_ventana(
            punto_fijo - (punto_fijo - objetivo_min) * factor,
            punto_fijo + (objetivo_max - punto_fijo) * factor,
        )

    def mover_ventana(fraccion):
        objetivo_min, objetivo_max = estado["objetivo"]
        desplazamiento = (objetivo_max - objetivo_min) * fraccion
        pedir_ventana(objetivo_min + desplazamiento, objetivo_max + desplazamiento)

    def al_girar_rueda(e):
        factor = math.exp(e.scroll_delta.y * SENSIBILIDAD_RUEDA)
        factor = min(max(factor, 0.5), 2.0)
        fraccion_fija = 0.5
        if estado["ancho_px"] > 0:
            fraccion_imagen = e.local_position.x / estado["ancho_px"]
            fraccion_fija = (fraccion_imagen - EJES_IZQUIERDA) / EJES_ANCHO
            fraccion_fija = min(max(fraccion_fija, 0.0), 1.0)
        escalar_ventana(factor, fraccion_fija)

    def al_cambiar_tamano(e):
        estado["ancho_px"] = e.width

    def al_aplicar(e):
        try:
            nuevo_min = leer_numero(campo_x_min, "x mínimo")
            nuevo_max = leer_numero(campo_x_max, "x máximo")
        except ValueError as ex:
            mensaje.value = str(ex)
            page.update()
            return
        if not nuevo_min < nuevo_max:
            mensaje.value = "x mínimo debe ser menor que x máximo."
            page.update()
            return
        pedir_ventana(nuevo_min, nuevo_max)

    columnas = {"xs": 12} if ancho_completo else {"xs": 12, "lg": 8}
    detector = ft.GestureDetector(content=visor, on_scroll=al_girar_rueda, on_size_change=al_cambiar_tamano)

    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    _boton_pequeno("+", "Acercar", lambda e: escalar_ventana(FACTOR_BOTON_ZOOM)),
                    _boton_pequeno("−", "Alejar", lambda e: escalar_ventana(1 / FACTOR_BOTON_ZOOM)),
                    _boton_pequeno("◀", "Mover a la izquierda", lambda e: mover_ventana(-FRACCION_DESPLAZAMIENTO)),
                    _boton_pequeno("▶", "Mover a la derecha", lambda e: mover_ventana(FRACCION_DESPLAZAMIENTO)),
                    _boton_de_texto("Restablecer", lambda e: pedir_ventana(inicial[0], inicial[1])),
                ],
                spacing=6,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.Row(
                controls=[campo_x_min, campo_x_max, _boton_de_texto("Aplicar intervalo", al_aplicar)],
                spacing=8,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            mensaje,
            ft.ResponsiveRow(controls=[ft.Container(col=columnas, content=detector)]),
            ft.Text(
                "Botones + − ◀ ▶, o la rueda del mouse sobre la gráfica (acerca justo en el punto del cursor).",
                size=11,
                color=tema.TEXTO_SUAVE,
            ),
        ],
        spacing=8,
    )


def grafica_3d_rotable(page, redibujar, azimut=-60, elevacion=28):
    """Superficie 3D con botones para girar la cámara. `redibujar(azimut,
    elevacion)` devuelve la imagen; se dibuja en segundo plano y, si se pide
    otro ángulo mientras tanto, se dibuja solo el último."""
    inicial = (azimut, elevacion)
    estado = {"objetivo": inicial, "mostrada": inicial, "renderizando": False}

    imagen = ft.Image(src=redibujar(*inicial), fit=ft.BoxFit.CONTAIN, gapless_playback=True)
    visor = ft.Container(content=imagen, aspect_ratio=ASPECTO_FIGURA_2V)
    mensaje = ft.Text("", size=12, color=tema.ERROR)

    async def dibujar_en_segundo_plano():
        try:
            while estado["objetivo"] != estado["mostrada"]:
                angulos = estado["objetivo"]
                imagen.src = await asyncio.to_thread(redibujar, *angulos)
                estado["mostrada"] = angulos
                page.update()
        except Exception as ex:
            estado["objetivo"] = estado["mostrada"]
            mensaje.value = f"No se pudo dibujar la superficie: {ex}"
            page.update()
        finally:
            estado["renderizando"] = False

    def pedir_angulos(nuevo_azimut, nueva_elevacion):
        estado["objetivo"] = (nuevo_azimut % 360, min(max(nueva_elevacion, 0), 90))
        if not estado["renderizando"]:
            estado["renderizando"] = True
            page.run_task(dibujar_en_segundo_plano)

    def girar(delta_azimut, delta_elevacion):
        def handler(e):
            azimut_actual, elevacion_actual = estado["objetivo"]
            pedir_angulos(azimut_actual + delta_azimut, elevacion_actual + delta_elevacion)
        return handler

    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    _boton_pequeno("⟲", "Girar a la izquierda", girar(-30, 0)),
                    _boton_pequeno("⟳", "Girar a la derecha", girar(30, 0)),
                    _boton_pequeno("▲", "Ver más desde arriba", girar(0, 15)),
                    _boton_pequeno("▼", "Ver más de costado", girar(0, -15)),
                    _boton_de_texto("Restablecer", lambda e: pedir_angulos(*inicial)),
                ],
                spacing=6,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            mensaje,
            visor,
        ],
        spacing=8,
    )


def _dialogo_cerrable(page, titulo, contenido):
    """Ventana emergente (AlertDialog) con un botón "Cerrar"."""
    dialogo = ft.AlertDialog(
        title=ft.Text(titulo),
        content=contenido,
        actions=[ft.TextButton("Cerrar", on_click=lambda e: page.pop_dialog())],
        scrollable=True,
    )
    page.show_dialog(dialogo)


def _intervalo_de_campos(campo_a, campo_b):
    """(a, b) si los dos campos tienen un intervalo válido; si no, None."""
    if campo_a is None or campo_b is None:
        return None
    try:
        a = float(campo_a.value.strip())
        b = float(campo_b.value.strip())
    except ValueError:
        return None
    if a < b:
        return (a, b)
    return None


def boton_graficar_funcion(page, campo_funcion, texto="Graficar función", campo_a=None, campo_b=None):
    """Botón "Graficar función": lee `campo_funcion.value` al hacer clic,
    la grafica con nuestro propio graficador (logica/graficador.py) y
    muestra el resultado en una ventana emergente, con zoom.

    Sirve para "probar" la función antes de resolver — por ejemplo, para
    elegir un buen punto inicial (Newton-Raphson) o un buen intervalo
    (razón dorada, criterio de la 2ª derivada). Si se pasan `campo_a` y
    `campo_b` y tienen un intervalo válido, la gráfica empieza en él.
    """

    def on_click(e):
        texto_funcion = campo_funcion.value.strip()
        if not texto_funcion:
            _dialogo_cerrable(page, "Graficar función", ft.Text("Ingresa una función primero."))
            return
        try:
            nombre, x, f = interpretar_funcion(texto_funcion)
            intervalo = _intervalo_de_campos(campo_a, campo_b)
            if intervalo is None:
                x_min, x_max = rango_visible(f, x, [])
            else:
                x_min, x_max = intervalo

            def redibujar(nuevo_x_min, nuevo_x_max):
                return graficar_funcion(f, x, nuevo_x_min, nuevo_x_max)

            grafica = grafica_con_zoom(page, redibujar, x_min, x_max, ancho_completo=True)
        except Exception as ex:
            _dialogo_cerrable(page, "No se pudo graficar", ft.Text(str(ex)))
            return

        _dialogo_cerrable(
            page,
            f"Gráfica de {nombre}({x})",
            ft.Container(width=680, content=grafica),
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


def imagen_formula(b64, height=30):
    """Imagen de una fórmula (tinta oscura). En modo oscuro se apoya sobre un
    fondo claro para que se lea."""
    imagen = ft.Image(src=b64, height=height, fit=ft.BoxFit.CONTAIN)
    if tema.FONDO_FORMULA is None:
        return imagen
    return ft.Container(
        content=imagen,
        bgcolor=tema.FONDO_FORMULA,
        border_radius=8,
        padding=ft.Padding.symmetric(vertical=2, horizontal=8),
    )


def sombra_suave():
    return ft.BoxShadow(blur_radius=8, offset=ft.Offset(0, 2), color=ft.Colors.with_opacity(0.10, tema.TEXTO))


def boton_con_iconos(texto, on_click, fondo, color_texto, icono_izquierdo=None, icono_derecho=None,
                     color_borde=None, alto=34, con_sombra=False):
    """Botón de ancho completo: ícono a la izquierda, texto al centro e ícono a la derecha."""
    extremo_izquierdo = ft.Container(width=16)
    if icono_izquierdo:
        extremo_izquierdo = icono(icono_izquierdo, size=15, color=color_texto)
    extremo_derecho = ft.Container(width=16)
    if icono_derecho:
        extremo_derecho = icono(icono_derecho, size=15, color=color_texto)

    return ft.Container(
        content=ft.Row(
            controls=[
                extremo_izquierdo,
                ft.Text(texto, size=13, weight=ft.FontWeight.BOLD, color=color_texto),
                extremo_derecho,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        height=alto,
        padding=ft.Padding.symmetric(horizontal=14),
        bgcolor=fondo,
        border=ft.Border.all(1, color_borde) if color_borde else None,
        border_radius=6,
        shadow=sombra_suave() if con_sombra else None,
        ink=True,
        on_click=on_click,
    )


def pestanas_subrayadas(page, pestanas, fondo_activa=None):
    """Pestañas con texto azul y subrayado en la activa. `pestanas` es una lista
    de (etiqueta, funcion) donde la función devuelve el contenido de la pestaña
    (se llama al abrirla, así lo costoso solo se calcula si se pide)."""
    fila = ft.Row(spacing=4)
    contenedor = ft.Container()

    def dibujar_botones(indice_activo):
        botones = []
        for indice in range(len(pestanas)):
            etiqueta = pestanas[indice][0]
            activa = indice == indice_activo
            botones.append(ft.Container(
                content=ft.Text(
                    etiqueta,
                    size=13.5,
                    weight=ft.FontWeight.BOLD if activa else ft.FontWeight.NORMAL,
                    color=tema.ACENTO if activa else tema.TEXTO_SUAVE,
                ),
                padding=ft.Padding.symmetric(vertical=9, horizontal=14),
                bgcolor=fondo_activa if activa else None,
                border=ft.Border(bottom=ft.BorderSide(2, tema.ACENTO if activa else "#00000000")),
                border_radius=ft.BorderRadius.only(top_left=6, top_right=6),
                ink=True,
                on_click=selector(indice),
            ))
        fila.controls = botones

    def seleccionar(indice):
        dibujar_botones(indice)
        contenedor.content = pestanas[indice][1]()
        page.update()

    def selector(indice):
        def al_hacer_clic(e):
            seleccionar(indice)
        return al_hacer_clic

    dibujar_botones(0)
    contenedor.content = pestanas[0][1]()
    return ft.Column(
        controls=[
            fila,
            ft.Container(height=1, bgcolor=tema.BORDE),
            ft.Container(height=6),
            contenedor,
        ],
        spacing=0,
    )
