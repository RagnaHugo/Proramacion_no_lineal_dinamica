"""Método de los multiplicadores de Lagrange para funciones de varias
variables sujetas a una restricción de igualdad.

Procedimiento:
1. Interpretar f(x1, x2, ...) y la restricción g(x1, x2, ...) = 0.
2. Construir el Lagrangiano L = f - λ·g.
3. Plantear ∇L = 0 (las derivadas respecto a cada xi, más la derivada
   respecto a λ, que reproduce la propia restricción g = 0) y resolver el
   sistema para hallar los puntos críticos (x*, λ*).
4. Construir la Hessiana orlada (bordeada por ∇g) y clasificar cada punto
   proyectando la Hessiana de L sobre el espacio tangente a la restricción
   (los vectores v tales que ∇g · v = 0) y mirando el signo de sus valores
   propios: es el mismo criterio que los menores de la Hessiana orlada,
   pero sin depender de una convención de signos distinta para cada n.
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
    lambda_valor: object
    lambda_img: str                    # "λ = valor"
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


@dataclass
class ResultadoLagrange:
    """Resultado estructurado para la interfaz gráfica."""
    nombre: str
    variables: list
    variables_str: str
    funcion: object
    funcion_str: str
    funcion_img: str
    restriccion: object                 # g(x) tal que la restricción es g(x) = 0
    restriccion_str: str
    restriccion_img: str                # "g(x, y) = 0"
    lagrangiano_img: str                # "L(x, y, λ) = f - λ·g"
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


def _signo_latex(valor):
    """'> 0', '< 0' o '= 0' según el signo de un valor sympy."""
    v = float(sp.N(valor))
    if abs(v) < 1e-12:
        return "= 0"
    return "> 0" if v > 0 else "< 0"


def _clasificar_por_hessiana_restringida(grad_g_punto, hessiana_L_punto, n):
    """Clasifica un punto crítico proyectando la Hessiana de L sobre el
    espacio tangente a la restricción (los vectores v con ∇g · v = 0).

    Esto es matemáticamente equivalente al criterio clásico de los signos
    de los menores de la Hessiana orlada, pero evita tener que recordar una
    convención de signos distinta para cada número de variables: alcanza
    con mirar si la matriz proyectada (de tamaño (n-1)x(n-1)) es definida
    positiva, definida negativa o indefinida.

    Devuelve (tipo, clasificacion, valores_propios, detalle_texto).
    """
    if n < 2:
        return (
            "inconcluso", "Inconcluso", [],
            "Con una sola variable y una restricción, el punto queda totalmente "
            "determinado por la restricción: no hay direcciones libres que analizar."
        )

    fila_grad_g = sp.Matrix([list(grad_g_punto)])  # 1 x n
    base_tangente = fila_grad_g.nullspace()         # (n-1) vectores columna, n x 1 cada uno

    if not base_tangente:
        return (
            "inconcluso", "Inconcluso", [],
            "El gradiente de la restricción se anula en este punto: la restricción "
            "no es regular ahí y el criterio no se puede aplicar."
        )

    base = sp.Matrix.hstack(*base_tangente)         # n x (n-1)
    proyectada = sp.simplify(base.T * hessiana_L_punto * base)  # (n-1) x (n-1), simétrica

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


def resolver_lagrange(funcion_txt, restriccion_txt, max_soluciones=50):
    """
    Optimiza f sujeta a la restricción de igualdad g(x) = 0 con el método
    de los multiplicadores de Lagrange.

    Devuelve un ResultadoLagrange con todas las fórmulas renderizadas.
    """
    nombre, variables, funcion = interpretar_funcion_multivariable(funcion_txt)

    if len(variables) < 2:
        raise ValueError(
            "El método de Lagrange necesita al menos 2 variables (si no, la "
            "restricción ya determina el valor de la única variable)."
        )

    g = interpretar_restriccion(restriccion_txt, variables)

    nombre_tex = _tex(nombre)
    vars_tex = ", ".join(sp.latex(v) for v in variables)
    vars_str = ", ".join(str(v) for v in variables)
    lambda_tex = sp.latex(_LAMBDA)

    # 1. Imágenes de la función y la restricción
    funcion_img = renderizar_formula(f"{nombre_tex}({vars_tex}) = {sp.latex(funcion)}")
    restriccion_img = renderizar_formula(f"{sp.latex(g)} = 0")

    # 2. Lagrangiano L = f - λ·g
    lagrangiano = funcion - _LAMBDA * g
    lagrangiano_img = renderizar_formula(
        rf"L({vars_tex}, {lambda_tex}) = {sp.latex(funcion)} - {lambda_tex}\left({sp.latex(g)}\right)"
    )

    # 3. Gradiente de L: una ecuación por variable, más ∂L/∂λ = -g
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
    sistema_imgs.append(renderizar_formula(
        rf"\frac{{\partial L}}{{\partial {lambda_tex}}} = -\left({sp.latex(g)}\right) = 0 "
        rf"\;\Longrightarrow\; {sp.latex(g)} = 0"
    ))

    # 4. Hessiana orlada: bordeada por ∇g, con la Hessiana de L adentro.
    grad_g = [sp.diff(g, v) for v in variables]
    hessiana_L = sp.hessian(lagrangiano, variables)
    grad_g_col = sp.Matrix(grad_g)
    fila_superior = sp.Matrix([[sp.Integer(0)]]).row_join(grad_g_col.T)
    filas_inferiores = grad_g_col.row_join(hessiana_L)
    hessiana_orlada = fila_superior.col_join(filas_inferiores)
    hessiana_orlada_img = renderizar_matriz(hessiana_orlada, prefijo=r"\bar{H} = ")

    # 5. Resolver el sistema ∇L = 0: las derivadas respecto a cada variable
    # más ∂L/∂λ = -g, que es la propia restricción — sin esta última
    # ecuación el sistema queda subdeterminado (λ no se puede despejar).
    ecuaciones = list(gradiente_L) + [g]
    incognitas = list(variables) + [_LAMBDA]
    try:
        soluciones = sp.solve(ecuaciones, incognitas, dict=True)
    except Exception as exc:
        raise ValueError(
            "No se pudo resolver simbólicamente el sistema ∇L = 0. "
            "Revisa la función y la restricción, o prueba con expresiones polinómicas."
        ) from exc

    # 6. Clasificar cada punto crítico real
    puntos = []
    idx = 1
    n = len(variables)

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
        lambda_valor = punto_coords[_LAMBDA]

        # Hessiana orlada y de L evaluadas en el punto
        hessiana_orlada_punto = hessiana_orlada.subs(punto_coords)
        hessiana_orlada_punto_img = renderizar_matriz(hessiana_orlada_punto, prefijo=rf"\bar{{H}}(P_{{{idx}}}) = ")
        hessiana_L_punto = hessiana_L.subs(punto_coords)
        grad_g_punto = [sp.simplify(c.subs(coords_variables)) for c in grad_g]

        tipo, clasificacion, valores_propios, detalle = _clasificar_por_hessiana_restringida(
            grad_g_punto, hessiana_L_punto, n,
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
        lambda_img = renderizar_formula(rf"{lambda_tex} = {sp.latex(lambda_valor)}")

        if valores_propios:
            autov_str = ", ".join(f"λ_{i+1} ≈ {val:.4g}" for i, val in enumerate(valores_propios))
        else:
            autov_str = "No calculables analíticamente"

        puntos.append(PuntoCriticoLagrange(
            indice=idx,
            punto=coords_variables,
            lambda_valor=lambda_valor,
            lambda_img=lambda_img,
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
            "No se encontraron soluciones al sistema ∇L = 0. La función y la "
            "restricción no tienen puntos críticos reales aislados."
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
            return graficar_curvas_nivel_restriccion(funcion, g, variables[0], variables[1], puntos_grafica)

    return ResultadoLagrange(
        nombre=nombre,
        variables=variables,
        variables_str=vars_str,
        funcion=funcion,
        funcion_str=f"{nombre}({vars_str}) = {funcion}",
        funcion_img=funcion_img,
        restriccion=g,
        restriccion_str=f"{g} = 0",
        restriccion_img=restriccion_img,
        lagrangiano_img=lagrangiano_img,
        gradiente_lagrangiano_imgs=gradiente_lagrangiano_imgs,
        sistema_imgs=sistema_imgs,
        hessiana_orlada_img=hessiana_orlada_img,
        puntos=puntos,
        mensaje=mensaje,
        redibujar_superficie=redibujar_superficie,
        redibujar_curvas=redibujar_curvas,
    )
