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


_EPS_MENOR = 1e-9


def _menores_principales(matriz):
    """Menores principales △₁, △₂, ..., △ₖ (esquina superior izquierda de
    tamaño k × k) de una matriz cuadrada simbólica, en orden."""
    return [sp.simplify(matriz[:k, :k].det()) for k in range(1, matriz.shape[0] + 1)]


def _signo_numerico(valor, eps=_EPS_MENOR):
    """+1, -1 o 0 (con tolerancia) según el signo numérico de un valor sympy."""
    v = float(sp.N(valor))
    if abs(v) < eps:
        return 0
    return 1 if v > 0 else -1


def _tipo_convexidad(menores_f):
    """A partir de los menores principales △ₖ de la Hessiana de f (constante,
    f cuadrática), decide si f es convexa estricta, cóncava estricta o
    ninguna de las dos (criterio de los signos de los menores, 1.4-A)."""
    signos = [_signo_numerico(m) for m in menores_f]
    if all(s > 0 for s in signos):
        return "convexa"
    if all(s == (-1) ** (k + 1) for k, s in enumerate(signos)):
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
        convexidad_f = _tipo_convexidad(_menores_principales(hessiana_f))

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
        x_estrella = _x_estrella(idx)

        # Hessiana orlada evaluada en el punto, y su criterio de menores (1.4-B)
        hessiana_orlada_punto = hessiana_orlada.subs(punto_coords)
        hessiana_orlada_punto_img = renderizar_matriz(hessiana_orlada_punto, prefijo=rf"\bar{{H}}({x_estrella}) = ")
        tipo_orlada, clasif_orlada, menores_orlada, detalle_orlada = _clasificar_por_menores_orlada(
            hessiana_orlada_punto, m, n,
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
    elif len(puntos) == 1:
        mensaje = "Se encontró 1 punto crítico y se clasificó con éxito."
    else:
        mensaje = f"Se encontraron {len(puntos)} puntos críticos y se clasificaron con éxito."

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
        hessiana_f_img=hessiana_f_img,
        restricciones_lineales=restricciones_lineales,
        convexidad_f=convexidad_f,
        puntos=puntos,
        mensaje=mensaje,
        redibujar_superficie=redibujar_superficie,
        redibujar_curvas=redibujar_curvas,
    )
