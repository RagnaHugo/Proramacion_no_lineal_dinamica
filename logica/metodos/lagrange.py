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

from dataclasses import dataclass, field
import sympy as sp

from logica.formula import renderizar_formula, renderizar_matriz
from logica.graficador import graficar_curvas_nivel_restriccion, graficar_superficie
from logica.parser import interpretar_funcion_multivariable, interpretar_restriccion

_LAMBDA = sp.Symbol("lambda")

_DEFINITUD_POR_TIPO = {
    "mínimo local": "Definido positivo",
    "máximo local": "Definido negativo",
    "punto silla": "Indefinido",
    "inconcluso": "Semidefinido",
}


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
    valores_propios_str: str           # valores propios de la Hessiana restringida al espacio tangente
    tipo: str                          # "mínimo local", "máximo local", "punto silla", "inconcluso"
    clasificacion: str                 # "Mínimo local", "Máximo local", "Punto silla", "Inconcluso"
    definitud: str                     # "Definido positivo" / "Definido negativo" / "Indefinido" / "Semidefinido"
    detalle_clasificacion: str         # Justificación del criterio
    lambda_valor: object = None         # primer multiplicador (compatibilidad, 1 restricción)
    lambda_img: str = ""               # "λ = valor" (del primer/único multiplicador)
    lambdas_valores: list = field(default_factory=list)    # [valor_1, ..., valor_m]
    lambdas_imgs: list = field(default_factory=list)       # ["λ_1 = valor_1", ...]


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
    puntos: list = field(default_factory=list)
    mensaje: str = ""
    # Solo para 2 variables (si no, None): devuelven la imagen PNG (base64).
    redibujar_superficie: object = None
    redibujar_curvas: object = None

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


def _clasificar_por_hessiana_restringida(grads_g_punto, hessiana_L_punto, n):
    """Clasifica un punto crítico proyectando la Hessiana de L sobre el
    espacio tangente común a todas las restricciones (los vectores v con
    ∇g_i · v = 0 para cada restricción i).

    Esto es matemáticamente equivalente al criterio clásico de los signos
    de los menores de la Hessiana orlada, pero evita tener que recordar una
    convención de signos distinta para cada número de variables y
    restricciones: alcanza con mirar si la matriz proyectada (de tamaño
    (n-m)x(n-m), con m restricciones) es definida positiva, definida
    negativa o indefinida.

    `grads_g_punto` es una lista de gradientes (uno por restricción), cada
    uno con n componentes, evaluados en el punto.

    Devuelve (tipo, clasificacion, valores_propios, detalle_texto).
    """
    m = len(grads_g_punto)
    if n - m < 1:
        return (
            "inconcluso", "Inconcluso", [],
            "El número de restricciones es igual o mayor al de variables: el punto "
            "queda totalmente determinado por las restricciones y no hay direcciones "
            "libres que analizar."
        )

    jacobiano_g = sp.Matrix([list(g) for g in grads_g_punto])  # m x n
    base_tangente = jacobiano_g.nullspace()                     # (n-m) vectores columna, n x 1 cada uno

    if not base_tangente or len(base_tangente) != n - m:
        return (
            "inconcluso", "Inconcluso", [],
            "Los gradientes de las restricciones no son linealmente independientes en "
            "este punto: las restricciones no son regulares ahí y el criterio no se "
            "puede aplicar."
        )

    base = sp.Matrix.hstack(*base_tangente)         # n x (n-m)
    proyectada = sp.simplify(base.T * hessiana_L_punto * base)  # (n-m) x (n-m), simétrica

    eps = 1e-7
    lista_valores = []
    try:
        for val, mult in proyectada.evalf().eigenvals().items():
            c = complex(val)
            if abs(c.imag) < 1e-7:
                lista_valores.extend([c.real] * mult)
    except Exception:
        pass

    autov_str = (
        ", ".join(f"λ_{i+1} ≈ {val:.4g}" for i, val in enumerate(lista_valores))
        if lista_valores else "No calculables analíticamente"
    )

    if len(lista_valores) != proyectada.shape[0]:
        return ("inconcluso", "Inconcluso", lista_valores, "No se pudieron calcular todos los valores propios.")

    if all(v > eps for v in lista_valores):
        return (
            "mínimo local", "Mínimo local", lista_valores,
            "La Hessiana de L, restringida al espacio tangente de la restricción, es "
            "definida positiva (todos sus valores propios son positivos) → mínimo local."
        )
    if all(v < -eps for v in lista_valores):
        return (
            "máximo local", "Máximo local", lista_valores,
            "La Hessiana de L, restringida al espacio tangente de la restricción, es "
            "definida negativa (todos sus valores propios son negativos) → máximo local."
        )
    if any(v > eps for v in lista_valores) and any(v < -eps for v in lista_valores):
        return (
            "punto silla", "Punto silla", lista_valores,
            "La Hessiana de L, restringida al espacio tangente de la restricción, es "
            "indefinida (tiene valores propios de ambos signos) → punto silla."
        )
    return (
        "inconcluso", "Inconcluso", lista_valores,
        "Al menos un valor propio de la Hessiana restringida es cero: el criterio no concluye."
    )


def resolver_lagrange(funcion_txt, restricciones_txt, max_soluciones=50):
    """
    Optimiza f sujeta a una o varias restricciones de igualdad g_i(x) = 0
    con el método de los multiplicadores de Lagrange.

    `restricciones_txt` puede ser un solo texto ("x + y = 10") o una lista
    de textos, uno por restricción (ej. ["x + y = 10", "x - z = 0"]).

    Devuelve un ResultadoLagrange con todas las fórmulas renderizadas.
    """
    if isinstance(restricciones_txt, str):
        restricciones_txt = [restricciones_txt]
    restricciones_txt = [r for r in restricciones_txt if r and r.strip()]
    if not restricciones_txt:
        raise ValueError("Ingresa al menos una restricción.")

    nombre, variables, funcion = interpretar_funcion_multivariable(funcion_txt)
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

    restricciones = [interpretar_restriccion(txt, variables) for txt in restricciones_txt]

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
    for var, comp in zip(variables, gradiente_L):
        comp_simplificado = sp.simplify(comp)
        gradiente_lagrangiano_imgs.append(renderizar_formula(
            rf"\frac{{\partial L}}{{\partial {sp.latex(var)}}} = {sp.latex(comp_simplificado)}"
        ))
        sistema_imgs.append(renderizar_formula(
            rf"\frac{{\partial L}}{{\partial {sp.latex(var)}}} = {sp.latex(comp_simplificado)} = 0"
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

    # 5. Resolver el sistema ∇L = 0: las derivadas respecto a cada variable
    # más ∂L/∂λ_i = -g_i, que son las propias restricciones — sin estas
    # ecuaciones el sistema queda subdeterminado (los λ_i no se pueden despejar).
    ecuaciones = list(gradiente_L) + list(restricciones)
    incognitas = list(variables) + lambdas
    try:
        soluciones = sp.solve(ecuaciones, incognitas, dict=True)
    except Exception as exc:
        raise ValueError(
            "No se pudo resolver simbólicamente el sistema ∇L = 0. "
            "Revisa la función y las restricciones, o prueba con expresiones polinómicas."
        ) from exc

    # 6. Clasificar cada punto crítico real
    puntos = []
    idx = 1

    for solucion in soluciones[:max_soluciones]:
        if not all(v in solucion for v in incognitas):
            continue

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

        # Hessiana orlada y de L evaluadas en el punto
        hessiana_orlada_punto = hessiana_orlada.subs(punto_coords)
        hessiana_orlada_punto_img = renderizar_matriz(hessiana_orlada_punto, prefijo=rf"\bar{{H}}(P_{{{idx}}}) = ")
        hessiana_L_punto = hessiana_L.subs(punto_coords)
        grads_g_punto = [
            [sp.simplify(c.subs(coords_variables)) for c in grad_g] for grad_g in grads_g
        ]

        tipo, clasificacion, valores_propios, detalle = _clasificar_por_hessiana_restringida(
            grads_g_punto, hessiana_L_punto, n,
        )

        # Evaluar función f(P)
        valor_f = sp.simplify(funcion.subs(coords_variables))

        # Strings y LaTeX
        coords_partes = [f"{v} = {coords_variables[v]}" for v in variables]
        coords_str = ", ".join(coords_partes)
        valores_coords_latex = ", ".join(sp.latex(coords_variables[v]) for v in variables)
        coords_img = renderizar_formula(rf"P_{{{idx}}} = \left({valores_coords_latex}\right)")

        valor_f_str = f"{nombre}({coords_str}) = {valor_f}"
        valor_f_img = renderizar_formula(
            rf"{nombre_tex}\left({valores_coords_latex}\right) = {sp.latex(valor_f)}"
        )
        lambdas_imgs = [
            renderizar_formula(rf"{lt} = {sp.latex(lv)}") for lt, lv in zip(lambdas_tex, lambdas_valores)
        ]

        if valores_propios:
            autov_str = ", ".join(f"λ_{i+1} ≈ {val:.4g}" for i, val in enumerate(valores_propios))
        else:
            autov_str = "No calculables analíticamente"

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
            valores_propios_str=autov_str,
            tipo=tipo,
            clasificacion=clasificacion,
            definitud=_DEFINITUD_POR_TIPO.get(tipo, "Semidefinido"),
            detalle_clasificacion=detalle,
        ))
        idx += 1

    if not soluciones:
        mensaje = (
            "No se encontraron soluciones al sistema ∇L = 0. La función y la(s) "
            "restricción(es) no tienen puntos críticos reales aislados."
        )
    elif not puntos:
        mensaje = (
            "El sistema produjo soluciones pero no se obtuvieron puntos críticos "
            "reales definidos para todas las variables."
        )
    else:
        mensaje = f"Se encontraron {len(puntos)} punto(s) crítico(s) y se clasificaron con éxito."

    redibujar_superficie = None
    redibujar_curvas = None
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
        puntos=puntos,
        mensaje=mensaje,
        redibujar_superficie=redibujar_superficie,
        redibujar_curvas=redibujar_curvas,
    )
