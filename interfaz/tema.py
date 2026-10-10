"""Paleta de colores compartida por toda la interfaz.

Hay dos paletas (claro y oscuro). Al cambiar de modo con `aplicar_modo`, los
colores de este archivo se reemplazan y la interfaz se vuelve a armar leyendo
`tema.NOMBRE` en el momento de construir cada control.

Cambiar el look de la app implica tocar solo este archivo, no cada vista.
"""

from logica.graficador import usar_modo_oscuro

_CLARO = {
    # Barra lateral
    "SIDEBAR": "#0A1A3F",
    "SIDEBAR_BORDE": "#1E3160",
    "SIDEBAR_TEXTO": "#FFFFFF",
    "SIDEBAR_TEXTO_SUAVE": "#B8C4E0",
    "SIDEBAR_ACTIVO": "#2563EB",
    "SIDEBAR_ICONO": "#8DB4FF",
    # Contenido principal
    "FONDO": "#F3F7FD",
    "TARJETA": "#FFFFFF",
    "BORDE": "#E1E8F5",
    "TEXTO": "#0F1E4A",
    "TEXTO_SUAVE": "#4B5A7A",
    "PRIMARIO": "#1D5FD8",
    "ACENTO": "#1D5FD8",
    "AZUL_CLARO": "#EAF2FE",
    "MORADO": "#7C4DDB",
    "MORADO_CLARO": "#F3EDFE",
    "VERDE": "#1FA463",
    "VERDE_CLARO": "#E8F8EF",
    "ERROR": "#DC2626",
    "AMBAR": "#D97706",
    "EJES": "#94A3B8",
    # Portada de cada sección y avisos
    "HERO": "#DDEAFB",
    "HERO_ICONO": "#CFE0F8",
    "AVATAR": "#173C94",
    "BANNER_INFO": "#E3EEFC",
    "BANNER_INFO_BORDE": "#CFE0F8",
    # Tarjetas de resultado con un leve tinte de color
    "TARJETA_MORADA": "#EEF2FF",
    "TARJETA_AMBAR": "#FFFBEB",
    "TARJETA_VERDE": "#F0FDF4",
    # Fondo de las fórmulas (sus imágenes son de tinta oscura)
    "FONDO_FORMULA": None,
}

_OSCURO = {
    "SIDEBAR": "#07112B",
    "SIDEBAR_BORDE": "#16244A",
    "SIDEBAR_TEXTO": "#FFFFFF",
    "SIDEBAR_TEXTO_SUAVE": "#A9B7D9",
    "SIDEBAR_ACTIVO": "#2563EB",
    "SIDEBAR_ICONO": "#8DB4FF",
    "FONDO": "#0C1430",
    "TARJETA": "#131D3B",
    "BORDE": "#243256",
    "TEXTO": "#E8EEFF",
    "TEXTO_SUAVE": "#9DAECF",
    "PRIMARIO": "#4C86F0",
    "ACENTO": "#6EA0FF",
    "AZUL_CLARO": "#1A2A55",
    "MORADO": "#9B7BEA",
    "MORADO_CLARO": "#241C48",
    "VERDE": "#34C77F",
    "VERDE_CLARO": "#14302A",
    "ERROR": "#F87171",
    "AMBAR": "#F5A524",
    "EJES": "#94A3B8",
    "HERO": "#16264F",
    "HERO_ICONO": "#22376F",
    "AVATAR": "#2A4FA8",
    "BANNER_INFO": "#15234A",
    "BANNER_INFO_BORDE": "#2A3E75",
    "TARJETA_MORADA": "#1B2350",
    "TARJETA_AMBAR": "#2B2410",
    "TARJETA_VERDE": "#12291F",
    "FONDO_FORMULA": "#EEF3FF",
}

TEXTO_INVERSO = "#FFFFFF"  # texto sobre superficies de color sólido (botones, tiles activos)

# --- Tipografía y medidas ---
# Fuente descargada en recursos/fuentes/ y registrada en main.py.
FUENTE = "Inter"
FUENTE_MATEMATICA = "Cambria Math"
ALTURA_CONTROL = 52  # alto de botones/campos principales (ej. "Resolver función")

MODO = "claro"


def aplicar_modo(modo):
    """Cambia la paleta a "claro" u "oscuro": reemplaza los colores de este archivo."""
    global MODO
    MODO = modo
    paleta = _OSCURO if modo == "oscuro" else _CLARO
    globals().update(paleta)
    usar_modo_oscuro(modo == "oscuro")


aplicar_modo("claro")
