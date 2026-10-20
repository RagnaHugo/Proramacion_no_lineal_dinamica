import re
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr, standard_transformations,
    implicit_multiplication_application, convert_xor,
)

_TRANSFORMACIONES = standard_transformations + (
    implicit_multiplication_application,  # permite "2x" en vez de "2*x"
    convert_xor,                          # convierte "^" en "**"
)

_FUNCIONES_PERMITIDAS = {
    "sqrt": sp.sqrt, "raiz": sp.sqrt,
    "ln": sp.log, "log": sp.log,
    "sin": sp.sin, "sen": sp.sin,
    "cos": sp.cos, "tan": sp.tan,
    "abs": sp.Abs,
    "e": sp.E, "pi": sp.pi,
}

# OJO: este diccionario reemplaza por completo el entorno de eval.
# Sin esto, sympify/parse_expr inyectan TODAS las funciones nativas
# de Python (incluido __import__, open, etc.) y permiten ejecutar
# código arbitrario. Solo incluimos lo mínimo necesario para que
# los números y símbolos se construyan correctamente.
_GLOBAL_DICT_SEGURO = {
    "__builtins__": {},
    "Integer": sp.Integer,
    "Float": sp.Float,
    "Rational": sp.Rational,
    "Symbol": sp.Symbol,
}


def interpretar_funcion(entrada):
    patron = r'^\s*([A-Za-z]\w*)\s*\(\s*([A-Za-z]\w*)\s*\)\s*=\s*(.+)$'
    match = re.match(patron, entrada)

    if not match:
        raise ValueError("Formato incorrecto. Ejemplo: f(x) = x^2 + 3*x / 2")

    nombre = match.group(1)
    variable = sp.Symbol(match.group(2))
    expresion_txt = match.group(3).strip()

    if not expresion_txt:
        raise ValueError("Falta la expresión después del '='.")

    local_dict = dict(_FUNCIONES_PERMITIDAS)
    local_dict[str(variable)] = variable

    try:
        funcion = parse_expr(
            expresion_txt,
            local_dict=local_dict,
            global_dict=_GLOBAL_DICT_SEGURO,
            transformations=_TRANSFORMACIONES,
        )
    except Exception:
        raise ValueError(f"No se pudo interpretar la expresión: '{expresion_txt}'")

    extra = funcion.free_symbols - {variable}
    if extra:
        raise ValueError(
            f"La expresión usa símbolos no declarados: {', '.join(str(s) for s in extra)}"
        )

    return nombre, variable, funcion


def interpretar_funcion_multivariable(entrada):
    """Interpreta una función de varias variables.

    Acepta formatos como:
        f(x1, x2) = 2*x1^2 + 3*x2^2 - 8*x1 - 12*x2
        g(x, y, z) = x^2 + y^2 + z^2

    Si no se detecta el formato nombre(vars) = expr, intenta parsear la
    expresión sola (sin nombre) y detecta las variables automáticamente.

    Devuelve (nombre, [variables], funcion_sympy).
    """
    import re as _re

    # Intenta el formato con nombre: f(x1, x2, ...) = expr
    patron = r'^\s*([A-Za-z]\w*)\s*\(\s*([A-Za-z]\w*(?:\s*,\s*[A-Za-z]\w*)*)\s*\)\s*=\s*(.+)$'
    match = _re.match(patron, entrada)

    if match:
        nombre = match.group(1)
        vars_txt = match.group(2)
        expresion_txt = match.group(3).strip()

        nombres_vars = [v.strip() for v in vars_txt.split(",")]
        variables = [sp.Symbol(v) for v in nombres_vars]
    else:
        # Sin formato: intenta parsear la expresión sola y detectar variables.
        nombre = "f"
        expresion_txt = entrada.strip()
        if "=" in expresion_txt:
            expresion_txt = expresion_txt.split("=", 1)[1].strip()
        variables = None  # se detectarán después del parseo

    if not expresion_txt:
        raise ValueError("Falta la expresión después del '='.")

    local_dict = dict(_FUNCIONES_PERMITIDAS)
    if variables is not None:
        for v in variables:
            local_dict[str(v)] = v
    else:
        # Pre-poblar identificadores que no sean funciones conocidas
        tokens = _re.findall(r'\b[A-Za-z]\w*\b', expresion_txt)
        for t in tokens:
            if t not in _FUNCIONES_PERMITIDAS:
                local_dict[t] = sp.Symbol(t)

    try:
        funcion = parse_expr(
            expresion_txt,
            local_dict=local_dict,
            global_dict=_GLOBAL_DICT_SEGURO,
            transformations=_TRANSFORMACIONES,
        )
    except Exception:
        raise ValueError(f"No se pudo interpretar la expresión: '{expresion_txt}'")

    if variables is None:
        # Detección automática de variables, ordenadas naturalmente
        def _orden_variable(simbolo):
            nombre_s = str(simbolo)
            coincidencia = _re.fullmatch(r"([A-Za-z_]+)(\d+)", nombre_s)
            if coincidencia:
                return (coincidencia.group(1).lower(), 0, int(coincidencia.group(2)))
            return (nombre_s.lower(), 1, nombre_s.lower())
        variables = sorted(funcion.free_symbols, key=_orden_variable)

    if not funcion.free_symbols:
        raise ValueError("La función debe contener al menos una variable.")

    extra = funcion.free_symbols - set(variables)
    if extra:
        raise ValueError(
            f"La expresión usa símbolos no declarados: {', '.join(str(s) for s in extra)}"
        )

    return nombre, variables, funcion


def interpretar_restriccion(entrada, variables):
    """Interpreta una restricción de igualdad para multiplicadores de
    Lagrange, usando las variables ya detectadas en la función objetivo.

    Acepta varios formatos, todos equivalentes a una restricción g(x) = 0:
        x + y = 10
        g(x, y) = x + y - 10
        x**2 + y**2 = 25

    Devuelve la expresión g (tal que la restricción es "g = 0").
    """
    texto = entrada.strip()
    if not texto:
        raise ValueError("Ingresa una restricción.")

    local_dict = dict(_FUNCIONES_PERMITIDAS)
    for v in variables:
        local_dict[str(v)] = v

    def _parsear(expr_txt):
        try:
            return parse_expr(
                expr_txt,
                local_dict=local_dict,
                global_dict=_GLOBAL_DICT_SEGURO,
                transformations=_TRANSFORMACIONES,
            )
        except Exception:
            raise ValueError(f"No se pudo interpretar la restricción: '{expr_txt}'")

    # Si viene con nombre de función (ej. "g(x, y) = ..."), se usa solo la
    # expresión del lado derecho — ya se espera que sea la forma g(x) = 0.
    patron_nombre = r'^\s*[A-Za-z]\w*\s*\([^)]*\)\s*=\s*(.+)$'
    coincidencia = re.match(patron_nombre, texto)

    if coincidencia:
        g = _parsear(coincidencia.group(1).strip())
    elif "=" in texto:
        izquierda, derecha = texto.split("=", 1)
        g = _parsear(izquierda.strip()) - _parsear(derecha.strip())
    else:
        g = _parsear(texto)

    extra = g.free_symbols - set(variables)
    if extra:
        raise ValueError(
            "La restricción usa símbolos que no están en la función objetivo: "
            f"{', '.join(str(s) for s in extra)}"
        )

    return g
