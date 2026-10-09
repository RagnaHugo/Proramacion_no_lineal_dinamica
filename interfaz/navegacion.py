"""Estructura del menú de la app: de aquí salen la barra lateral y las migas de pan.

Cada nodo es un diccionario con:
  "id"           identificador de la página a la que lleva (solo las hojas).
  "etiqueta"     texto que se muestra.
  "icono"        nombre del ícono (opcional).
  "hijos"        lista de nodos, si es un grupo que se puede abrir y cerrar.
  "destino"      página a la que lleva el grupo en las migas de pan (opcional).
  "proximamente" True si todavía no está implementado (se muestra atenuado).
"""

from . import iconos

ARBOL = [
    {"id": "inicio", "etiqueta": "Inicio", "icono": iconos.INICIO},
    {
        "etiqueta": "Programación No Lineal",
        "icono": iconos.PNL,
        "destino": "concavas",
        "hijos": [
            {
                "etiqueta": "Funciones de una variable",
                "icono": iconos.LOGO,
                "destino": "concavas",
                "hijos": [
                    {"id": "concavas", "etiqueta": "Cóncavas y convexas (1 variable)"},
                    {"id": "criterio", "etiqueta": "Criterio de la 2ª derivada"},
                    {"id": "razon_dorada", "etiqueta": "Método de la razón dorada"},
                    {"id": "newton", "etiqueta": "Newton-Raphson"},
                ],
            },
            {
                "etiqueta": "Funciones de varias variables",
                "icono": iconos.LOGO,
                "destino": "gradiente",
                "hijos": [
                    {
                        "etiqueta": "Sin restricciones",
                        "destino": "gradiente",
                        "hijos": [
                            {"id": "gradiente", "etiqueta": "Gradiente y Hessiano"},
                            {"id": "lagrange_sin", "etiqueta": "Multiplicadores de Lagrange"},
                            {"id": "kkt_sin", "etiqueta": "Teoremas de Karush-Kuhn-Tucker"},
                        ],
                    },
                    {
                        "etiqueta": "Con restricciones",
                        "hijos": [
                            {"id": "lagrange_con", "etiqueta": "Multiplicadores de Lagrange"},
                            {"id": "kkt_con", "etiqueta": "Teoremas de Karush-Kuhn-Tucker"},
                        ],
                    },
                ],
            },
        ],
    },
    {
        "etiqueta": "Programación Dinámica",
        "icono": iconos.DINAMICA,
        "proximamente": True,
        "hijos": [
            {"id": "dinamica_det", "etiqueta": "Modelos determinísticos"},
            {"id": "dinamica_prob", "etiqueta": "Modelos probabilísticos / estocásticos"},
        ],
    },
    {"id": "informacion", "etiqueta": "Información", "icono": iconos.INFORMACION},
]

FRASE_INFERIOR = "“La optimización es el arte de tomar la mejor decisión con los recursos disponibles.”"


def _buscar_camino(nodos, id_buscado, camino_actual):
    """Recorre el árbol y devuelve la lista de nodos desde la raíz hasta la
    página `id_buscado`, o None si no está en esta rama."""
    for nodo in nodos:
        camino = camino_actual + [nodo]
        if nodo.get("id") == id_buscado:
            return camino
        if "hijos" in nodo:
            encontrado = _buscar_camino(nodo["hijos"], id_buscado, camino)
            if encontrado is not None:
                return encontrado
    return None


def contiene_pagina(nodo, id_pagina):
    """True si `id_pagina` es este nodo o está dentro de él."""
    if nodo.get("id") == id_pagina:
        return True
    for hijo in nodo.get("hijos", []):
        if contiene_pagina(hijo, id_pagina):
            return True
    return False


def migas_de_pan(id_pagina):
    """Lista de (etiqueta, destino) para la barra superior. El destino es la
    página a la que lleva esa miga al hacer clic (None si no lleva a ninguna)."""
    if id_pagina == "inicio":
        return [("Inicio", None)]

    migas = [("Inicio", "inicio")]
    camino = _buscar_camino(ARBOL, id_pagina, []) or []
    for nodo in camino:
        migas.append((nodo["etiqueta"], nodo.get("destino")))
    ultima_etiqueta, ultimo_destino = migas[-1]
    migas[-1] = (ultima_etiqueta, None)
    return migas
