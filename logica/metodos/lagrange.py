"""Método de los multiplicadores de Lagrange para funciones de varias
variables sujetas a una o varias restricciones de igualdad.

Procedimiento (con m restricciones g_1, ..., g_m):
1. Interpretar f(x1, x2, ...) y cada restricción g_i(x1, x2, ...) = 0.
2. Construir el Lagrangiano L = f - Σ λ_i·g_i (un multiplicador por cada
   restricción).
3. Plantear ∇L = 0 (las derivadas respecto a cada xi, más la derivada
   respecto a cada λ_i, que reproduce la propia restricción g_i = 0) y
   resolver el sistema para hallar los puntos críticos (x*, λ*).
4. Construir la Hessiana orlada (bordeada por los gradientes de todas las
   restricciones) y clasificar cada punto proyectando la Hessiana de L
   sobre el espacio tangente común a todas las restricciones (los vectores
   v tales que ∇g_i · v = 0 para todo i) y mirando el signo de sus valores
   propios: es el mismo criterio que los menores de la Hessiana orlada,
   pero sin depender de una convención de signos distinta para cada n y m.
"""

import random
from concurrent.futures import ThreadPoolExecutor, TimeoutError as _TimeoutError
from dataclasses import dataclass, field
from itertools import combinations
import sympy as sp

from logica.formula import renderizar_formula, renderizar_matriz
from logica.graficador import (
    graficar_curvas_nivel_restriccion,
    graficar_superficie,
    graficar_superficie_restriccion_3v,
)
from logica.parser import interpretar_funcion_multivariable, interpretar_restriccion, ordenar_variables

_LAMBDA = sp.Symbol("lambda")
_TIEMPO_LIMITE_SOLVE = 10  # segundos; si sp.solve se cuelga, se pasa a la vía numérica (4.3)
_TOLERANCIA_RESIDUO = 1e-6

_DEFINITUD_POR_TIPO = {
    "mínimo global": "Definido positivo",
    "máximo global": "Definido negativo",
    "mínimo local": "Definido positivo",
    "máximo local": "Definido negativo",
    "punto silla": "Indefinido",
    "inconcluso": "Semidefinido",
}

_X_ESTRELLA = r"\mathbf{X}"  # notación del punto crítico: 𝕏* (en vez de "P_i")


def _x_estrella(idx):
    """LaTeX de 𝕏ᵢ* para el punto crítico i."""
    return rf"{_X_ESTRELLA}_{{{idx}}}^{{*}}"


def _tex(nombre):
    """Escapa un nombre de función o variable para mathtext."""
    return nombre.replace("_", r"\_")


@dataclass
class PuntoCriticoLagrange:
    """Información completa y formateada de un punto crítico."""
    indice: int
    punto: dict                        # {variable: valor}
    coordenadas_str: str
    coordenadas_img: str
    valor_funcion: object
    valor_funcion_str: str
    valor_funcion_img: str
    hessiana_orlada_img: str           # Hessiana orlada evaluada en el punto
    menores_orlada_str: str            # menores de la Hessiana orlada usados para clasificar (criterio del docente)
    tipo: str                          # "mínimo global/local", "máximo global/local", "punto silla", "inconcluso"
    clasificacion: str                 # "Mínimo global", "Máximo local", "Punto silla", "Inconcluso", ...
    definitud: str                     # "Definido positivo" / "Definido negativo" / "Indefinido" / "Semidefinido"
    detalle_clasificacion: str         # Justificación del criterio
    hessiana_f_img: str = ""           # Hessiana de f (no de L) evaluada en el punto
    menores_f_imgs: list = field(default_factory=list)      # ["△_1 = det(...) = valor", ...]
    lambda_valor: object = None         # primer multiplicador (compatibilidad, 1 restricción)
    lambda_img: str = ""               # "λ = valor" (del primer/único multiplicador)
    lambdas_valores: list = field(default_factory=list)    # [valor_1, ..., valor_m]
    lambdas_imgs: list = field(default_factory=list)       # ["λ_1 = valor_1", ...]


@dataclass
class PuntoNoRegular:
    """Punto de la restricción donde los gradientes no son independientes
    (no regular): Lagrange puede no verlo en el sistema ∇L=0, pero puede ser
    el óptimo real (sección 1.5 / 4.5)."""
    coords_str: str
    coords_img: str
    valor_funcion: object
    valor_funcion_img: str


@dataclass
class ResultadoLagrange:
    """Resultado estructurado para la interfaz gráfica."""
    nombre: str
    variables: list
    variables_str: str
    funcion: object
    funcion_str: str
    funcion_img: str
    restricciones: list                 # [g_1(x), ..., g_m(x)] tales que g_i(x) = 0
    restricciones_str: list             # ["g_1(x) = 0", ...]
    restricciones_imgs: list            # imágenes renderizadas, una por restricción
    lagrangiano_img: str                # "L(x, y, λ) = f - Σ λ_i·g_i"
    gradiente_lagrangiano_imgs: list = field(default_factory=list)
    sistema_imgs: list = field(default_factory=list)
    hessiana_orlada_img: str = ""
    hessiana_f_img: str = ""            # Hessiana de f (simbólica, sin evaluar)
    restricciones_lineales: bool = False
    convexidad_f: str = "ninguna"        # "convexa", "concava" o "ninguna" (teorema 1.4-A)
    puntos: list = field(default_factory=list)
    puntos_no_regulares: list = field(default_factory=list)   # [PuntoNoRegular, ...]
    pasos_gauss_jordan: list = field(default_factory=list)     # [(descripcion, imagen_base64), ...]
    avisos: list = field(default_factory=list)                 # restricciones repetidas quitadas, etc.
    metodo_resolucion: str = "exacto"    # "exacto" o "numérico (aproximado)"
    mensaje: str = ""
    # Solo para 2 variables (si no, None): devuelven la imagen PNG (base64).
    redibujar_superficie: object = None
    redibujar_curvas: object = None
    redibujar_superficie_3v: object = None    # n=3, m=1 (sección 8): superficie de la restricción, coloreada por f
    comparacion_sustitucion: object = None    # dict con el camino alternativo por sustitución (sección 8), o None

    @property
    def puntos_criticos(self):
        """Alias para compatibilidad con vistas al estilo gradiente."""
        return self.puntos

    @property
    def restriccion_str(self):
        """Compatibilidad: descripción conjunta de todas las restricciones."""
        return " ; ".join(self.restricciones_str)


def _signo_latex(valor):
    """'> 0', '< 0' o '= 0' según el signo de un valor sympy."""
    v = float(sp.N(valor))
    if abs(v) < 1e-12:
        return "= 0"
    return "> 0" if v > 0 else "< 0"


_EPS_MENOR = 1e-9


def _menores_principales(matriz):
    """Menores principales △₁, △₂, ..., △ₖ (esquina superior izquierda de
    tamaño k × k) de una matriz cuadrada simbólica, en orden."""
    return [sp.simplify(matriz[:k, :k].det()) for k in range(1, matriz.shape[0] + 1)]


def _todos_los_menores_principales(matriz, orden):
    """Todos los menores principales de un orden dado (no solo el de la
    esquina superior izquierda): el determinante de cada submatriz que se
    forma eligiendo las mismas 'orden' filas y columnas (sección 5.b — hace
    falta revisar todos cuando algún △ₖ de la esquina sale 0, porque eso solo
    descarta definitud estricta, no semidefinitud: ej. diag(1, 0) es
    semidefinida positiva aunque su △₂ = 0)."""
    n = matriz.shape[0]
    return [sp.simplify(matriz[list(c), list(c)].det()) for c in combinations(range(n), orden)]


def _es_semidefinida_por_menores(matriz, buscar):
    """`buscar` es 'positiva' o 'negativa'. True si TODOS los menores
    principales (de cualquier orden, no solo los de la esquina) cumplen el
    signo que exige la semidefinitud: positiva → todos ≥ 0; negativa → el de
    orden k tiene signo (−1)^k o es 0."""
    n = matriz.shape[0]
    for k in range(1, n + 1):
        for menor in _todos_los_menores_principales(matriz, k):
            s = _signo_numerico(menor)
            if buscar == "positiva" and s < 0:
                return False
            if buscar == "negativa" and s not in (0, (-1) ** k):
                return False
    return True


def _signo_numerico(valor, eps=_EPS_MENOR):
    """+1, -1 o 0 (con tolerancia) según el signo numérico de un valor sympy."""
    v = float(sp.N(valor))
    if abs(v) < eps:
        return 0
    return 1 if v > 0 else -1


def _tipo_convexidad(menores_f, hessiana_f=None):
    """A partir de los menores principales △ₖ de la Hessiana de f (constante,
    f cuadrática), decide si f es convexa, cóncava o ninguna de las dos
    (criterio de los signos de los menores, 1.4-A).

    Si algún △ₖ de la esquina sale 0, el criterio estricto no decide, pero
    todavía puede ser convexa/cóncava "no estricta" (Hessiana semidefinida):
    para eso hace falta revisar TODOS los menores principales, no solo los
    de la esquina (sección 5.b). Alcanza con pasar `hessiana_f` para que se
    intente esa revisión; sigue siendo válida para el teorema de convexidad
    global, que solo necesita convexidad (no estricta)."""
    signos = [_signo_numerico(m) for m in menores_f]
    if all(s > 0 for s in signos):
        return "convexa"
    if all(s == (-1) ** (k + 1) for k, s in enumerate(signos)):
        return "concava"

    if hessiana_f is not None and any(s == 0 for s in signos):
        if all(s >= 0 for s in signos) and _es_semidefinida_por_menores(hessiana_f, "positiva"):
            return "convexa"
        if _es_semidefinida_por_menores(hessiana_f, "negativa"):
            return "concava"
    return "ninguna"


def _clasificar_por_menores_orlada(hessiana_orlada_punto, m, n):
    """Clasifica un punto crítico con el criterio clásico de los signos de
    los últimos n−m menores principales de la Hessiana orlada (orden
    2m+1, 2m+2, ..., m+n): el mismo que usa el docente.

    Devuelve (tipo, clasificacion, menores, detalle_texto), donde `menores`
    es la lista de esos n−m determinantes (valores sympy, sin evaluar).
    """
    if n - m < 1:
        return (
            "inconcluso", "Inconcluso", [],
            "El número de restricciones es igual o mayor al de variables: el punto "
            "queda totalmente determinado por las restricciones y no hay direcciones "
            "libres que analizar."
        )

    menores = [
        sp.simplify(hessiana_orlada_punto[:k, :k].det())
        for k in range(2 * m + 1, m + n + 1)
    ]
    signos = [_signo_numerico(d) for d in menores]

    if any(s == 0 for s in signos):
        return (
            "inconcluso", "Inconcluso", menores,
            "Alguno de los menores de la Hessiana orlada es 0: el criterio no concluye "
            "(se recomienda una comprobación numérica cerca del punto)."
        )

    signo_esperado_min = (-1) ** m
    if all(s == signo_esperado_min for s in signos):
        return (
            "mínimo local", "Mínimo local", menores,
            f"Los {len(menores)} menores de la Hessiana orlada (de orden {2*m+1} a {m+n}) "
            f"tienen todos el signo de (−1)^{m} → mínimo local."
        )

    signo_esperado_max = [(-1) ** (m + 1 + j) for j in range(len(menores))]
    if signos == signo_esperado_max:
        return (
            "máximo local", "Máximo local", menores,
            f"Los menores de la Hessiana orlada alternan de signo empezando por el "
            f"signo de (−1)^{m+1} → máximo local."
        )

    return (
        "punto silla", "Punto silla", menores,
        "Los menores de la Hessiana orlada no siguen el patrón de mínimo ni el de "
        "máximo → punto de silla (no es óptimo)."
    )


def _verificar_inconcluso_numericamente(funcion, variables, jacobiano_g_punto, punto_coords, paso=1e-3):
    """Cuando la Hessiana orlada no concluye (algún menor es 0), se mueve el
    punto un poco en cada dirección tangente a las restricciones (el espacio
    nulo de la Jacobiana de las restricciones en ese punto) y se compara f:
    si crece en todas, indicio de mínimo; si decrece en todas, de máximo; si
    es mixto, de silla. No es una demostración, es una comprobación numérica
    (sección 5.c). Devuelve (tipo, clasificacion) o None si no se puede decidir.
    """
    try:
        tangentes = jacobiano_g_punto.nullspace()
    except Exception:
        return None
    if not tangentes:
        return None

    try:
        f0 = float(sp.N(funcion.subs(punto_coords)))
        valores = {v: float(sp.N(punto_coords[v])) for v in variables}
    except Exception:
        return None

    signos = []
    for t in tangentes:
        try:
            t_norm = t.normalized()
            comps = [float(sp.N(t_norm[i])) for i in range(len(variables))]
        except Exception:
            return None
        for signo_paso in (1, -1):
            try:
                desplazado = {v: valores[v] + signo_paso * paso * c for v, c in zip(variables, comps)}
                f_desplazado = float(sp.N(funcion.subs(desplazado)))
            except Exception:
                return None
            signos.append(_signo_numerico(f_desplazado - f0, eps=1e-12))

    if all(s >= 0 for s in signos) and any(s > 0 for s in signos):
        return "mínimo local", "Mínimo local"
    if all(s <= 0 for s in signos) and any(s < 0 for s in signos):
        return "máximo local", "Máximo local"
    if any(s > 0 for s in signos) and any(s < 0 for s in signos):
        return "punto silla", "Punto silla"
    return None


def _restriccion_es_acotada(g, variables):
    """True si la restricción g = 0 por sí sola ya define un conjunto acotado
    (una esfera/elipse: g = suma de c_i·xᵢ² − c, con todos los c_i > 0 y c > 0).
    Sirve para aplicar Weierstrass (sección 5d): si CUALQUIER restricción del
    problema es de este tipo, la región factible completa es cerrada y
    acotada (está metida dentro de esa esfera/elipse), así que f alcanza su
    máximo y mínimo global ahí, y el teorema garantiza que están entre los
    puntos críticos hallados.
    """
    vars_g = [v for v in variables if v in g.free_symbols]
    if not vars_g:
        return False
    try:
        poly = sp.Poly(g, *vars_g)
    except Exception:
        return False
    if poly.total_degree() != 2:
        return False

    hessiana_g = sp.hessian(g, vars_g)
    if hessiana_g.free_symbols:
        return False  # no debería pasar si el grado es 2, pero por si acaso

    origen = {v: 0 for v in vars_g}
    if any(sp.diff(g, v).subs(origen) != 0 for v in vars_g):
        return False  # hay términos lineales: no es necesariamente acotado (ej. x² − y = 0)

    constante = g.subs(origen)
    if not (constante.is_number and constante < 0):
        return False  # hace falta c = −constante > 0

    menores = _menores_principales(hessiana_g)
    return all(_signo_numerico(m) > 0 for m in menores)


def _comparacion_sustitucion(funcion, restricciones, variables):
    """Modo de estudio (sección 8): si hay una sola restricción, intenta
    despejar una variable de g = 0 y sustituirla en f, para resolver el
    mismo problema sin Lagrange (como un problema de optimización libre de
    una variable menos) y poder comparar. Devuelve un dict con los datos del
    camino alternativo, o None si no se pudo despejar ninguna variable (o
    había más de una restricción)."""
    if len(restricciones) != 1:
        return None
    g = restricciones[0]

    for var_despejada in reversed(variables):
        if var_despejada not in g.free_symbols:
            continue
        try:
            ramas = sp.solve(g, var_despejada)
        except Exception:
            continue
        if not ramas:
            continue

        expr_despejada = ramas[0]  # un solo ramal representativo (ej. la raíz +)
        restantes = [v for v in variables if v != var_despejada]
        if not restantes:
            continue

        try:
            f_sustituida = sp.simplify(funcion.subs({var_despejada: expr_despejada}))
            ecuaciones = [sp.diff(f_sustituida, v) for v in restantes]
            soluciones = sp.solve(ecuaciones, restantes, dict=True)
        except Exception:
            continue

        puntos = []
        for sol in soluciones:
            if not all(v in sol for v in restantes):
                continue
            try:
                coords = {v: sp.simplify(sol[v]) for v in restantes}
                if any(not sp.N(c).is_real for c in coords.values()):
                    continue
                valor_z = sp.simplify(expr_despejada.subs(coords))
                if not sp.N(valor_z).is_real:
                    continue
            except Exception:
                continue
            coords_completas = dict(coords)
            coords_completas[var_despejada] = valor_z

            try:
                hess = sp.hessian(f_sustituida, restantes).subs(sol)
                menores = _menores_principales(hess)
                signos = [_signo_numerico(m) for m in menores]
            except Exception:
                signos = []
            if signos and all(s > 0 for s in signos):
                tipo = "mínimo local"
            elif signos and all(s == (-1) ** (k + 1) for k, s in enumerate(signos)):
                tipo = "máximo local"
            elif signos and any(s == 0 for s in signos):
                tipo = "inconcluso"
            elif signos:
                tipo = "punto silla"
            else:
                tipo = "inconcluso"

            puntos.append({
                "coords": coords_completas,
                "tipo": tipo,
                "valor": sp.simplify(funcion.subs(coords_completas)),
            })

        if puntos:
            return {
                "variable_despejada": var_despejada,
                "expr_despejada": expr_despejada,
                "f_sustituida": f_sustituida,
                "variables_restantes": restantes,
                "puntos": puntos,
            }

    return None


def _filtrar_restricciones_lineales(restricciones, restricciones_txt, variables):
    """Si todas las restricciones son lineales, detecta repetidas/proporcionales
    (se quitan, con aviso) e incompatibles (se corta con error) comparando
    rango(A) y rango([A | b]) de la matriz del sistema (sección 3.4/4.2).

    Devuelve (restricciones_filtradas, restricciones_txt_filtradas, avisos).
    Si alguna restricción no es lineal, no se puede armar la matriz: se
    devuelve todo sin cambios.
    """
    try:
        A, b = sp.linear_eq_to_matrix(restricciones, variables)
    except Exception:
        return restricciones, restricciones_txt, []

    avisos = []
    indices_usados = []
    rango_actual = 0
    for i in range(len(restricciones)):
        filas = indices_usados + [i]
        sub_A = A[filas, :]
        if sub_A.rank() > rango_actual:
            indices_usados.append(i)
            rango_actual = sub_A.rank()
        else:
            avisos.append(f"La restricción {i+1} es la misma que (o combinación de) otra ya puesta: se quitó.")

    aug = A.row_join(b)
    if A.rank() < aug.rank():
        raise ValueError("Las restricciones se contradicen: no hay ningún punto que las cumpla.")

    restricciones_f = [restricciones[i] for i in indices_usados]
    restricciones_txt_f = [restricciones_txt[i] for i in indices_usados]
    return restricciones_f, restricciones_txt_f, avisos


def _gauss_jordan_pasos(ecuaciones, incognitas):
    """Si el sistema ∇L = 0 es lineal en las incógnitas (variables + λᵢ —
    pasa seguido aunque f sea cuadrática, porque λ entra linealmente y su
    coeficiente es constante cuando la restricción también es lineal),
    devuelve la lista de pasos de Gauss-Jordan sobre la matriz aumentada
    [A | b], cada uno como (descripción, matriz) (sección 4.2). Si no es
    lineal, devuelve [] (no hay Gauss-Jordan que mostrar)."""
    try:
        A, b = sp.linear_eq_to_matrix(ecuaciones, incognitas)
    except Exception:
        return []

    M = A.row_join(b)
    pasos = [("Sistema ∇L = 0 en forma matricial [A | b]:", M.copy())]
    filas, cols_A = A.shape
    fila_pivote = 0

    for col in range(cols_A):
        if fila_pivote >= filas:
            break
        pivote_fila = next((r for r in range(fila_pivote, filas) if M[r, col] != 0), None)
        if pivote_fila is None:
            continue
        if pivote_fila != fila_pivote:
            M.row_swap(fila_pivote, pivote_fila)
            pasos.append((f"R{fila_pivote+1} ↔ R{pivote_fila+1}  (subir un pivote no nulo a la fila {fila_pivote+1})", M.copy()))
        pivote = M[fila_pivote, col]
        if pivote != 1:
            M[fila_pivote, :] = M[fila_pivote, :] / pivote
            pasos.append((f"R{fila_pivote+1} → R{fila_pivote+1} ÷ ({sp.nsimplify(pivote)})  (normalizar el pivote a 1)", M.copy()))
        for r in range(filas):
            if r != fila_pivote and M[r, col] != 0:
                factor = M[r, col]
                M[r, :] = M[r, :] - factor * M[fila_pivote, :]
                pasos.append((f"R{r+1} → R{r+1} − ({sp.nsimplify(factor)})·R{fila_pivote+1}  (anular el resto de la columna)", M.copy()))
        fila_pivote += 1

    pasos.append(("Forma escalonada reducida final:", M.copy()))
    return pasos


def _residuo_maximo(ecuaciones, punto_coords):
    """Máximo |valor| de cada ecuación evaluada en el punto — sirve para
    descartar soluciones basura (numéricas o simbólicas con errores de
    redondeo). Sección 4.6."""
    peor = 0.0
    for eq in ecuaciones:
        try:
            val = abs(complex(eq.subs(punto_coords).evalf()))
        except Exception:
            return float("inf")
        peor = max(peor, val)
    return peor


def _resolver_simbolico_con_limite(ecuaciones, incognitas, segundos=_TIEMPO_LIMITE_SOLVE):
    """sp.solve puede colgarse con sistemas no lineales difíciles; se corre
    en un hilo aparte con límite de tiempo (sección 4.3). Si se agota el
    tiempo o falla, devuelve None (el llamador pasa al plan numérico).

    No se usa 'with' porque el __exit__ del executor espera a que el hilo
    termine aunque ya hayamos abandonado por timeout — eso anularía el
    límite de tiempo. Se deja el hilo corriendo en segundo plano (si termina,
    su resultado simplemente se descarta) y no se bloquea más sobre él.
    """
    ejecutor = ThreadPoolExecutor(max_workers=1)
    futuro = ejecutor.submit(sp.solve, ecuaciones, incognitas, dict=True)
    try:
        resultado = futuro.result(timeout=segundos)
        ejecutor.shutdown(wait=False)
        return resultado
    except Exception:
        ejecutor.shutdown(wait=False)
        return None


def _resolver_numerico(ecuaciones, incognitas, intentos=40, rango=10):
    """Plan B cuando sp.solve no da nada útil: arranca sp.nsolve desde varios
    puntos iniciales al azar y junta las soluciones reales que converjan,
    sin duplicados (sección 4.3). Devuelve una lista de dicts {incognita: valor}."""
    n = len(incognitas)
    encontrados = []

    for _ in range(intentos):
        x0 = [random.uniform(-rango, rango) for _ in range(n)]
        try:
            sol = sp.nsolve(ecuaciones, incognitas, x0, tol=1e-10, maxsteps=100)
        except Exception:
            continue
        valores = [sp.Float(v) for v in sol]
        if any(not v.is_real for v in valores):
            continue
        es_nuevo = True
        for ya in encontrados:
            if all(abs(float(a) - float(b)) < 1e-6 for a, b in zip(ya.values(), valores)):
                es_nuevo = False
                break
        if es_nuevo:
            encontrados.append(dict(zip(incognitas, valores)))

    return encontrados


def _puntos_no_regulares(restricciones, variables, funcion, nombre):
    """Puntos de las restricciones donde los gradientes dejan de ser
    linealmente independientes (regularidad, sección 1.5/4.5): ahí Lagrange
    puede no ver el óptimo porque el sistema ∇L=0 no tiene solución, pero el
    extremo real puede estar justo en ese punto (ejemplo clásico: min x
    sujeto a y² − x³ = 0, óptimo en (0,0), no regular).

    Solo cubre el caso de una restricción (m=1), el más común; con m > 1 se
    omite (revisar todos los menores m×m de la Jacobiana es mucho más caro).
    Devuelve una lista de dicts {variable: valor} con soluciones reales.
    """
    if len(restricciones) != 1:
        return []

    g = restricciones[0]
    grad_g = [sp.diff(g, v) for v in variables]
    ecuaciones = grad_g + [g]
    try:
        soluciones = sp.solve(ecuaciones, variables, dict=True)
    except Exception:
        return []

    resultado = []
    for sol in soluciones:
        if not all(v in sol for v in variables):
            continue
        try:
            valores = {v: sp.simplify(sol[v]) for v in variables}
            if any(not sp.N(val).is_real for val in valores.values()):
                continue
        except Exception:
            continue
        resultado.append(valores)
    return resultado


def resolver_lagrange(funcion_txt, restricciones_txt, objetivo="analizar", max_soluciones=50):
    """
    Optimiza f sujeta a una o varias restricciones de igualdad g_i(x) = 0
    con el método de los multiplicadores de Lagrange.

    `restricciones_txt` puede ser un solo texto ("x + y = 10") o una lista
    de textos, uno por restricción (ej. ["x + y = 10", "x - z = 0"]).

    `objetivo` (sección 5.e) es "maximizar", "minimizar" o "analizar" (por
    defecto): no cambia el álgebra, solo filtra el mensaje final para decir
    directamente si el objetivo pedido se cumple o no ("f no tiene máximo
    sujeto a estas restricciones", por ejemplo) en vez de obligar a leer la
    clasificación de cada punto para darse cuenta.

    Devuelve un ResultadoLagrange con todas las fórmulas renderizadas.
    """
    if objetivo not in ("maximizar", "minimizar", "analizar"):
        raise ValueError('El objetivo debe ser "maximizar", "minimizar" o "analizar".')

    if isinstance(restricciones_txt, str):
        restricciones_txt = [restricciones_txt]
    restricciones_txt = [r for r in restricciones_txt if r and r.strip()]
    if not restricciones_txt:
        raise ValueError("Ingresa al menos una restricción.")

    nombre, variables, funcion = interpretar_funcion_multivariable(funcion_txt)
    restricciones = [interpretar_restriccion(txt, variables) for txt in restricciones_txt]

    # Una variable que aparece en alguna restricción pero no en f es válida:
    # se agrega al conjunto total de variables (sección 3.4).
    variables_extra = set()
    for g in restricciones:
        variables_extra |= (g.free_symbols - set(variables))
    if variables_extra:
        variables = variables + ordenar_variables(variables_extra)

    n = len(variables)
    m = len(restricciones_txt)

    if n < 2:
        raise ValueError(
            "El método de Lagrange necesita al menos 2 variables (si no, la "
            "restricción ya determina el valor de la única variable)."
        )
    if m >= n:
        raise ValueError(
            f"Hay {m} restricción(es) para solo {n} variable(s): deben ser menos "
            "restricciones que variables, si no, no quedan direcciones libres que optimizar."
        )

    avisos = []
    if m > 1:
        restricciones, restricciones_txt, avisos = _filtrar_restricciones_lineales(
            restricciones, restricciones_txt, variables,
        )
        m = len(restricciones)

    nombre_tex = _tex(nombre)
    vars_tex = ", ".join(sp.latex(v) for v in variables)
    vars_str = ", ".join(str(v) for v in variables)

    # Un multiplicador por restricción: λ si hay una sola, λ_1, λ_2, ... si hay varias.
    if m == 1:
        lambdas = [_LAMBDA]
    else:
        lambdas = [sp.Symbol(f"lambda_{i+1}") for i in range(m)]
    lambdas_tex = [sp.latex(lam) for lam in lambdas]

    # 1. Imágenes de la función y cada restricción
    funcion_img = renderizar_formula(f"{nombre_tex}({vars_tex}) = {sp.latex(funcion)}")
    restricciones_imgs = [renderizar_formula(f"{sp.latex(g)} = 0") for g in restricciones]
    restricciones_str = [f"{g} = 0" for g in restricciones]

    # 2. Lagrangiano L = f - Σ λ_i·g_i
    lagrangiano = funcion - sum(lam * g for lam, g in zip(lambdas, restricciones))
    terminos_resta = " - ".join(
        rf"{lt}\left({sp.latex(g)}\right)" for lt, g in zip(lambdas_tex, restricciones)
    )
    lagrangiano_img = renderizar_formula(
        rf"L({vars_tex}, {', '.join(lambdas_tex)}) = {sp.latex(funcion)} - {terminos_resta}"
    )

    # 3. Gradiente de L: una ecuación por variable, más ∂L/∂λ_i = -g_i por cada restricción
    gradiente_L = [sp.diff(lagrangiano, v) for v in variables]
    gradiente_lagrangiano_imgs = []
    sistema_imgs = []
    for var in variables:
        # El LaTeX se arma a mano (no con sp.latex(sp.simplify(...))) para que
        # los términos de f vayan siempre primero y los de cada λᵢ al final,
        # en el orden en que los escribiría una persona — SymPy, al
        # simplificar, puede reordenarlos como quiera.
        df_dvar = sp.simplify(sp.diff(funcion, var))
        partes = [sp.latex(df_dvar)] if df_dvar != 0 else []
        for lt, g in zip(lambdas_tex, restricciones):
            dg_dvar = sp.simplify(sp.diff(g, var))
            if dg_dvar == 0:
                continue
            partes.append(rf"- {lt}\left({sp.latex(dg_dvar)}\right)")
        lado_izq = " ".join(partes) if partes else "0"
        gradiente_lagrangiano_imgs.append(renderizar_formula(
            rf"\frac{{\partial L}}{{\partial {sp.latex(var)}}} = {lado_izq}"
        ))
        sistema_imgs.append(renderizar_formula(
            rf"\frac{{\partial L}}{{\partial {sp.latex(var)}}} = {lado_izq} = 0"
        ))
    for lt, g in zip(lambdas_tex, restricciones):
        sistema_imgs.append(renderizar_formula(
            rf"\frac{{\partial L}}{{\partial {lt}}} = -\left({sp.latex(g)}\right) = 0 "
            rf"\;\Longrightarrow\; {sp.latex(g)} = 0"
        ))

    # 4. Hessiana orlada: bordeada por los gradientes de todas las restricciones
    # (m filas/columnas de borde), con la Hessiana de L adentro.
    grads_g = [[sp.diff(g, v) for v in variables] for g in restricciones]
    hessiana_L = sp.hessian(lagrangiano, variables)
    jacobiano_g = sp.Matrix(grads_g)                      # m x n
    bloque_cero = sp.zeros(m, m)
    fila_superior = bloque_cero.row_join(jacobiano_g)
    filas_inferiores = jacobiano_g.T.row_join(hessiana_L)
    hessiana_orlada = fila_superior.col_join(filas_inferiores)
    hessiana_orlada_img = renderizar_matriz(hessiana_orlada, prefijo=r"\bar{H} = ")

    # 4b. Hessiana de f (no de L): es el primer paso del criterio de
    # clasificación del docente (1.4-A, teorema de convexidad) y se muestra
    # siempre, aunque al final se termine usando la Hessiana orlada (1.4-B).
    hessiana_f = sp.hessian(funcion, variables)
    hessiana_f_img = renderizar_matriz(hessiana_f, prefijo=r"H_f = ")

    restricciones_lineales = all(
        sp.diff(g, v1, v2) == 0 for g in restricciones for v1 in variables for v2 in variables
    )
    hessiana_f_es_constante = not (hessiana_f.free_symbols & set(variables))
    convexidad_f = "ninguna"
    if hessiana_f_es_constante:
        convexidad_f = _tipo_convexidad(_menores_principales(hessiana_f), hessiana_f)

    # 5. Resolver el sistema ∇L = 0: las derivadas respecto a cada variable
    # más ∂L/∂λ_i = -g_i, que son las propias restricciones — sin estas
    # ecuaciones el sistema queda subdeterminado (los λ_i no se pueden despejar).
    # Con límite de tiempo (sp.solve se puede colgar en sistemas no lineales
    # difíciles) y, si no da nada útil, un plan B numérico (sección 4.3).
    ecuaciones = list(gradiente_L) + list(restricciones)
    incognitas = list(variables) + lambdas

    pasos_gj = _gauss_jordan_pasos(ecuaciones, incognitas)
    pasos_gauss_jordan = [
        (desc, renderizar_matriz(M, prefijo="")) for desc, M in pasos_gj
    ] if pasos_gj else []

    soluciones = _resolver_simbolico_con_limite(ecuaciones, incognitas) or []
    soluciones_completas = [s for s in soluciones if all(v in s for v in incognitas)]
    soluciones_incompletas = [s for s in soluciones if not all(v in s for v in incognitas)]
    metodo_resolucion = "exacto"

    # Infinitas soluciones: sp.solve deja alguna incógnita libre en vez de
    # asignarle un valor (sección 4.4). Se revisa si f es constante en esa
    # familia de puntos factibles o no, y se corta acá (no hay un único punto).
    if not soluciones_completas and soluciones_incompletas:
        sol_libre = soluciones_incompletas[0]
        conocidas = {k: v for k, v in sol_libre.items() if k in variables}
        funcion_familia = sp.simplify(funcion.subs(conocidas))
        faltantes = set(incognitas) - set(sol_libre.keys())
        if not (funcion_familia.free_symbols & faltantes):
            mensaje_infinitas = (
                "Hay infinitos puntos críticos: el sistema deja una variable libre, pero "
                f"en todos esos puntos f vale {funcion_familia}."
            )
        else:
            mensaje_infinitas = (
                "El sistema tiene infinitas soluciones (queda una variable libre) y el valor "
                "de f cambia a lo largo de esa familia: no hay un único punto óptimo aislado."
            )
        return ResultadoLagrange(
            nombre=nombre, variables=variables, variables_str=vars_str,
            funcion=funcion, funcion_str=f"{nombre}({vars_str}) = {funcion}", funcion_img=funcion_img,
            restricciones=restricciones, restricciones_str=restricciones_str, restricciones_imgs=restricciones_imgs,
            lagrangiano_img=lagrangiano_img, gradiente_lagrangiano_imgs=gradiente_lagrangiano_imgs,
            sistema_imgs=sistema_imgs, hessiana_orlada_img=hessiana_orlada_img, hessiana_f_img=hessiana_f_img,
            restricciones_lineales=restricciones_lineales, convexidad_f=convexidad_f,
            puntos=[], avisos=avisos, pasos_gauss_jordan=pasos_gauss_jordan, mensaje=mensaje_infinitas,
        )

    if not soluciones_completas:
        numericas = _resolver_numerico(ecuaciones, incognitas)
        if numericas:
            soluciones_completas = numericas
            metodo_resolucion = "numérico (aproximado)"

    # 6. Clasificar cada punto crítico real
    puntos = []
    idx = 1

    for solucion in soluciones_completas[:max_soluciones]:
        if _residuo_maximo(ecuaciones, solucion) > _TOLERANCIA_RESIDUO:
            continue  # solución basura (residuo numérico demasiado grande, sección 4.6)

        punto_coords = {}
        es_real = True

        for v in incognitas:
            val_sim = sp.simplify(solucion[v])
            val_n = sp.N(val_sim)
            if val_n.is_complex and not val_n.is_real:
                try:
                    c = complex(val_n)
                    if abs(c.imag) > 1e-8:
                        es_real = False
                        break
                    val_sim = sp.re(val_sim)
                except Exception:
                    es_real = False
                    break
            punto_coords[v] = val_sim

        if not es_real:
            continue

        coords_variables = {v: punto_coords[v] for v in variables}
        lambdas_valores = [punto_coords[lam] for lam in lambdas]
        x_estrella = _x_estrella(idx)

        # Hessiana orlada evaluada en el punto, y su criterio de menores (1.4-B)
        hessiana_orlada_punto = hessiana_orlada.subs(punto_coords)
        hessiana_orlada_punto_img = renderizar_matriz(hessiana_orlada_punto, prefijo=rf"\bar{{H}}({x_estrella}) = ")
        tipo_orlada, clasif_orlada, menores_orlada, detalle_orlada = _clasificar_por_menores_orlada(
            hessiana_orlada_punto, m, n,
        )
        if tipo_orlada == "inconcluso":
            resultado_numerico = _verificar_inconcluso_numericamente(
                funcion, variables, jacobiano_g.subs(punto_coords), coords_variables,
            )
            if resultado_numerico:
                tipo_orlada, clasif_orlada = resultado_numerico
                detalle_orlada += (
                    " El criterio de los menores no concluía (alguno es 0); se probó numéricamente "
                    "moviendo el punto un poco en las direcciones tangentes a las restricciones — esto "
                    "no es una demostración formal, pero es un indicio fuerte."
                )

        # Teorema de convexidad (1.4-A): si aplica, da un resultado GLOBAL y
        # tiene prioridad sobre la Hessiana orlada, que solo da resultados locales.
        if restricciones_lineales and convexidad_f == "convexa":
            tipo, clasificacion = "mínimo global", "Mínimo global"
            detalle = (
                "Las restricciones son lineales y f es convexa (todos los △ₖ de su Hessiana "
                "son positivos): por el teorema de convexidad, todo punto crítico es un "
                f"mínimo global. (Comprobación con la Hessiana orlada: {detalle_orlada})"
            )
        elif restricciones_lineales and convexidad_f == "concava":
            tipo, clasificacion = "máximo global", "Máximo global"
            detalle = (
                "Las restricciones son lineales y f es cóncava (los △ₖ de su Hessiana "
                "alternan de signo empezando en negativo): por el teorema de convexidad, "
                f"todo punto crítico es un máximo global. (Comprobación con la Hessiana orlada: {detalle_orlada})"
            )
        else:
            motivo = (
                "alguna restricción no es lineal" if not restricciones_lineales
                else "f no es convexa ni cóncava en todo su dominio"
            )
            tipo, clasificacion, detalle = (
                tipo_orlada, clasif_orlada,
                f"No se puede usar el teorema de convexidad porque {motivo}. {detalle_orlada}",
            )

        if menores_orlada:
            menores_orlada_str = ", ".join(
                f"menor orden {2*m+1+i} ≈ {float(sp.N(v)):.4g}" for i, v in enumerate(menores_orlada)
            )
        else:
            menores_orlada_str = "No se pudieron calcular."

        # Hessiana de f y sus menores △ₖ evaluados en el punto (siempre se muestran)
        hessiana_f_punto = hessiana_f.subs(coords_variables)
        hessiana_f_punto_img = renderizar_matriz(hessiana_f_punto, prefijo=rf"H_f({x_estrella}) = ")
        menores_f_imgs = [
            renderizar_formula(rf"\Delta_{{{k}}} = {sp.latex(mk)}")
            for k, mk in enumerate(_menores_principales(hessiana_f_punto), start=1)
        ]

        # Evaluar función f(P)
        valor_f = sp.simplify(funcion.subs(coords_variables))

        # Strings y LaTeX
        coords_partes = [f"{v} = {coords_variables[v]}" for v in variables]
        coords_str = ", ".join(coords_partes)
        valores_coords_latex = ", ".join(sp.latex(coords_variables[v]) for v in variables)
        coords_img = renderizar_formula(rf"{x_estrella} = \left({valores_coords_latex}\right)")

        valor_f_str = f"{nombre}({coords_str}) = {valor_f}"
        valor_f_img = renderizar_formula(
            rf"{nombre_tex}\left({valores_coords_latex}\right) = {sp.latex(valor_f)}"
        )
        lambdas_imgs = [
            renderizar_formula(rf"{lt} = {sp.latex(lv)}") for lt, lv in zip(lambdas_tex, lambdas_valores)
        ]

        puntos.append(PuntoCriticoLagrange(
            indice=idx,
            punto=coords_variables,
            lambda_valor=lambdas_valores[0],
            lambda_img=lambdas_imgs[0],
            lambdas_valores=lambdas_valores,
            lambdas_imgs=lambdas_imgs,
            coordenadas_str=coords_str,
            coordenadas_img=coords_img,
            valor_funcion=valor_f,
            valor_funcion_str=valor_f_str,
            valor_funcion_img=valor_f_img,
            hessiana_orlada_img=hessiana_orlada_punto_img,
            menores_orlada_str=menores_orlada_str,
            hessiana_f_img=hessiana_f_punto_img,
            menores_f_imgs=menores_f_imgs,
            tipo=tipo,
            clasificacion=clasificacion,
            definitud=_DEFINITUD_POR_TIPO.get(tipo, "Semidefinido"),
            detalle_clasificacion=detalle,
        ))
        idx += 1

    # Weierstrass (sección 5.d): si alguna restricción por sí sola ya define
    # un conjunto acotado (esfera/elipse), la región factible completa es
    # cerrada y acotada → f alcanza su máximo y mínimo global ahí, y el
    # teorema garantiza que están entre los puntos críticos ya hallados
    # (siempre que se hayan resuelto exactamente, no por el plan numérico,
    # que podría no haber encontrado todos). Se usa solo para promover
    # puntos que siguen en "local" — si el teorema de convexidad ya dio uno
    # global, se deja como está.
    if metodo_resolucion == "exacto" and puntos and any(_restriccion_es_acotada(g, variables) for g in restricciones):
        try:
            candidatos_max = [p for p in puntos if p.tipo == "máximo local"]
            candidatos_min = [p for p in puntos if p.tipo == "mínimo local"]
            if candidatos_max:
                mejor_max = max(candidatos_max, key=lambda p: float(sp.N(p.valor_funcion)))
                mejor_max.tipo = "máximo global"
                mejor_max.clasificacion = "Máximo global"
                mejor_max.detalle_clasificacion += (
                    " Además, la región factible es cerrada y acotada (alguna restricción define una "
                    "esfera/elipse): por el teorema de Weierstrass f alcanza su máximo ahí, y este punto "
                    "tiene el mayor valor de f entre los críticos hallados → máximo global."
                )
            if candidatos_min:
                mejor_min = min(candidatos_min, key=lambda p: float(sp.N(p.valor_funcion)))
                mejor_min.tipo = "mínimo global"
                mejor_min.clasificacion = "Mínimo global"
                mejor_min.detalle_clasificacion += (
                    " Además, la región factible es cerrada y acotada (alguna restricción define una "
                    "esfera/elipse): por el teorema de Weierstrass f alcanza su mínimo ahí, y este punto "
                    "tiene el menor valor de f entre los críticos hallados → mínimo global."
                )
        except Exception:
            pass

    # Puntos no regulares (sección 1.5/4.5): el sistema de Lagrange no los ve
    # porque ahí los gradientes de las restricciones son dependientes, pero
    # pueden ser el óptimo real (ejemplo clásico: min x s.a. y² − x³ = 0).
    puntos_no_regulares = []
    for coords in _puntos_no_regulares(restricciones, variables, funcion, nombre):
        ya_esta = any(
            all(abs(float(sp.N(coords[v])) - float(sp.N(p.punto[v]))) < 1e-6 for v in variables)
            for p in puntos
        )
        if ya_esta:
            continue
        valor_f = sp.simplify(funcion.subs(coords))
        coords_latex = ", ".join(sp.latex(coords[v]) for v in variables)
        puntos_no_regulares.append(PuntoNoRegular(
            coords_str=", ".join(f"{v} = {coords[v]}" for v in variables),
            coords_img=renderizar_formula(rf"\left({coords_latex}\right)"),
            valor_funcion=valor_f,
            valor_funcion_img=renderizar_formula(
                rf"{nombre_tex}\left({coords_latex}\right) = {sp.latex(valor_f)}"
            ),
        ))

    # Modo de estudio / comparación con sustitución (sección 8): solo tiene
    # sentido mostrarlo si de verdad hubo puntos críticos que comparar.
    comparacion_sustitucion = None
    if puntos:
        comp = _comparacion_sustitucion(funcion, restricciones, variables)
        if comp:
            despeje_img = renderizar_formula(
                rf"{sp.latex(comp['variable_despejada'])} = {sp.latex(comp['expr_despejada'])}"
            )
            f_sustituida_img = renderizar_formula(
                rf"{nombre_tex}_{{sust}}\left({', '.join(sp.latex(v) for v in comp['variables_restantes'])}\right) = "
                rf"{sp.latex(comp['f_sustituida'])}"
            )
            puntos_comp_imgs = []
            for pto in comp["puntos"]:
                coords_latex = ", ".join(f"{sp.latex(v)} = {sp.latex(c)}" for v, c in pto["coords"].items())
                puntos_comp_imgs.append({
                    "coords_img": renderizar_formula(rf"\left({coords_latex}\right)"),
                    "tipo": pto["tipo"],
                    "valor_img": renderizar_formula(rf"{nombre_tex} = {sp.latex(pto['valor'])}"),
                })
            comparacion_sustitucion = {
                "variable_despejada": str(comp["variable_despejada"]),
                "despeje_img": despeje_img,
                "f_sustituida_img": f_sustituida_img,
                "puntos": puntos_comp_imgs,
            }

    if not soluciones_completas and not puntos_no_regulares:
        mensaje = (
            "No se encontraron soluciones al sistema ∇L = 0. La función y la(s) "
            "restricción(es) no tienen puntos críticos reales aislados."
        )
    elif not puntos and not puntos_no_regulares:
        mensaje = (
            "El sistema produjo soluciones pero no se obtuvieron puntos críticos "
            "reales definidos para todas las variables."
        )
    elif not puntos and puntos_no_regulares:
        mensaje = (
            "El sistema de Lagrange no tiene puntos críticos regulares, pero se encontró "
            f"{'un punto no regular' if len(puntos_no_regulares) == 1 else f'{len(puntos_no_regulares)} puntos no regulares'} "
            "que podría(n) ser el óptimo (ver más abajo)."
        )
    elif len(puntos) == 1:
        mensaje = "Se encontró 1 punto crítico y se clasificó con éxito."
    else:
        mensaje = f"Se encontraron {len(puntos)} puntos críticos y se clasificaron con éxito."

    if metodo_resolucion != "exacto":
        mensaje += " Valores aproximados (método numérico); podría haber otros puntos críticos que no se encontraron."
    if avisos:
        mensaje += " " + " ".join(avisos)

    # Selector de objetivo (sección 5.e): responde directamente lo que se
    # pidió en vez de obligar a leer la clasificación de cada punto.
    palabra_tipo = "máximo" if objetivo == "maximizar" else "mínimo" if objetivo == "minimizar" else None
    if palabra_tipo:
        candidatos = [p for p in puntos if palabra_tipo in p.tipo]
        if candidatos:
            mejor = max(candidatos, key=lambda p: float(sp.N(p.valor_funcion))) if objetivo == "maximizar" else \
                min(candidatos, key=lambda p: float(sp.N(p.valor_funcion)))
            calificativo = "global" if "global" in mejor.tipo else "local (no se pudo probar que sea global)"
            mensaje = (
                f"f SÍ tiene {palabra_tipo} sujeta a {'la restricción' if len(restricciones) == 1 else 'las restricciones'}: "
                f"es {calificativo}, en {mejor.coordenadas_str}, con valor {mejor.valor_funcion}."
            )
        else:
            mensaje = (
                f"f NO tiene {palabra_tipo} sujeta a {'la restricción' if len(restricciones) == 1 else 'las restricciones'} "
                "(los puntos críticos hallados son de otro tipo, o no se halló ninguno)."
            )

    redibujar_superficie = None
    redibujar_curvas = None
    redibujar_superficie_3v = None
    if n == 2:
        puntos_grafica = []
        for p in puntos:
            try:
                puntos_grafica.append((
                    float(p.punto[variables[0]]), float(p.punto[variables[1]]),
                    float(p.valor_funcion), p.tipo,
                ))
            except (TypeError, ValueError):
                pass

        def redibujar_superficie(azimut=-60, elevacion=28):
            return graficar_superficie(funcion, variables[0], variables[1], puntos_grafica, azimut, elevacion)

        def redibujar_curvas():
            return graficar_curvas_nivel_restriccion(funcion, restricciones, variables[0], variables[1], puntos_grafica)

    elif n == 3 and m == 1:
        # Sección 8: con 3 variables y 1 restricción no hay un z=f(x,y) que
        # graficar directo, pero sí se puede mostrar la superficie que define
        # la restricción (ej. una esfera) coloreada según el valor de f.
        puntos_grafica_3v = []
        for p in puntos:
            try:
                puntos_grafica_3v.append((
                    float(p.punto[variables[0]]), float(p.punto[variables[1]]),
                    float(p.punto[variables[2]]), p.tipo,
                ))
            except (TypeError, ValueError):
                pass
        g_unica = restricciones[0]

        def redibujar_superficie_3v(azimut=-60, elevacion=22):
            return graficar_superficie_restriccion_3v(
                funcion, g_unica, variables[0], variables[1], variables[2],
                puntos_grafica_3v, azimut, elevacion,
            )

    return ResultadoLagrange(
        nombre=nombre,
        variables=variables,
        variables_str=vars_str,
        funcion=funcion,
        funcion_str=f"{nombre}({vars_str}) = {funcion}",
        funcion_img=funcion_img,
        restricciones=restricciones,
        restricciones_str=restricciones_str,
        restricciones_imgs=restricciones_imgs,
        lagrangiano_img=lagrangiano_img,
        gradiente_lagrangiano_imgs=gradiente_lagrangiano_imgs,
        sistema_imgs=sistema_imgs,
        hessiana_orlada_img=hessiana_orlada_img,
        hessiana_f_img=hessiana_f_img,
        restricciones_lineales=restricciones_lineales,
        convexidad_f=convexidad_f,
        puntos=puntos,
        puntos_no_regulares=puntos_no_regulares,
        pasos_gauss_jordan=pasos_gauss_jordan,
        avisos=avisos,
        metodo_resolucion=metodo_resolucion,
        mensaje=mensaje,
        redibujar_superficie=redibujar_superficie,
        redibujar_curvas=redibujar_curvas,
        redibujar_superficie_3v=redibujar_superficie_3v,
        comparacion_sustitucion=comparacion_sustitucion,
    )
