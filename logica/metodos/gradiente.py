"""Método del gradiente y Hessiano para funciones de varias variables.

Procedimiento:
1. Interpretar f(x1, x2, ...) e identificar automáticamente las variables.
2. Calcular el gradiente ∇f (vector de derivadas parciales).
3. Plantear el sistema ∇f = 0 para hallar los puntos críticos.
4. Resolver el sistema simbólicamente para obtener los puntos críticos reales.
5. Calcular la matriz Hessiana H de segundas derivadas parciales.
6. Evaluar el Hessiano en cada punto crítico y clasificarlo mediante
   valores propios y determinante (mínimo local, máximo local, punto silla o inconcluso).
"""

from dataclasses import dataclass, field
import sympy as sp

from logica.formula import renderizar_formula, renderizar_matriz
from logica.parser import interpretar_funcion_multivariable


def _tex(nombre):
    """Escapa un nombre de función o variable para mathtext."""
    return nombre.replace("_", r"\_")


@dataclass
class PuntoCriticoGradiente:
    """Información completa y formateada de un punto crítico."""
    indice: int
    punto: dict
    coordenadas_str: str
    coordenadas_img: str
    valor_funcion: object
    valor_funcion_str: str
    valor_funcion_img: str
    hessiano_evaluado: object
    hessiano_evaluado_str: str
    hessiano_evaluado_img: str
    valores_propios: list
    valores_propios_str: str
    determinante: object
    determinante_str: str
    menores_str: str                 # Menores principales Δ1, Δ2, ... de H(P)
    tipo: str                       # "mínimo local", "máximo local", "punto silla", "inconcluso"
    clasificacion: str               # "Mínimo local", "Máximo local", "Punto silla", "Inconcluso"
    detalle_clasificacion: str       # Justificación detallada del criterio

    def __getitem__(self, key):
        """Compatibilidad con acceso estilo diccionario."""
        if key == "punto":
            return self.punto
        if key == "valor_funcion":
            return self.valor_funcion_str
        if key == "hessiano_evaluado":
            return self.hessiano_evaluado
        if key == "valores_propios_aprox":
            return self.valores_propios
        raise KeyError(key)


@dataclass
class ResultadoGradiente:
    """Resultado estructurado para la interfaz gráfica."""
    nombre: str
    variables: list
    variables_str: str
    funcion: object
    funcion_str: str
    funcion_img: str
    gradiente: list
    gradiente_strs: list = field(default_factory=list)
    gradiente_imgs: list = field(default_factory=list)
    sistema_critico: list = field(default_factory=list)
    sistema_imgs: list = field(default_factory=list)
    hessiano: object = None
    hessiano_img: str = ""
    puntos: list = field(default_factory=list)
    mensaje: str = ""

    @property
    def puntos_criticos(self):
        """Alias para compatibilidad con vistas existentes."""
        return self.puntos

    @property
    def clasificaciones(self):
        """Alias para compatibilidad con vistas existentes."""
        return [p.tipo for p in self.puntos]


def _clasificar_hessiano(matriz_hessiano, variables):
    """
    Clasifica un Hessiano evaluado numéricamente.
    Devuelve (tipo, clasificacion, lista_autovalores, det_valor, detalle_texto).
    """
    try:
        matriz = sp.Matrix(matriz_hessiano)
        n = len(variables)

        # Cálculo del determinante
        det_val = None
        try:
            det_val = float(matriz.det().evalf())
        except Exception:
            pass

        # Autovalores
        lista_valores = []
        try:
            valores = matriz.evalf().eigenvals()
            for val, mult in valores.items():
                c = complex(val)
                if abs(c.imag) < 1e-7:
                    lista_valores.extend([c.real] * mult)
        except Exception:
            pass

        eps = 1e-7

        # 1. Criterio general por autovalores cuando están todos disponibles
        if len(lista_valores) == n:
            if all(v > eps for v in lista_valores):
                return (
                    "mínimo local",
                    "Mínimo local",
                    lista_valores,
                    det_val,
                    "Matriz definida positiva: todos los autovalores son estrictamente positivos (λ > 0)."
                )
            if all(v < -eps for v in lista_valores):
                return (
                    "máximo local",
                    "Máximo local",
                    lista_valores,
                    det_val,
                    "Matriz definida negativa: todos los autovalores son estrictamente negativos (λ < 0)."
                )
            if any(v > eps for v in lista_valores) and any(v < -eps for v in lista_valores):
                return (
                    "punto silla",
                    "Punto silla",
                    lista_valores,
                    det_val,
                    "Matriz indefinida: existen autovalores de signos opuestos (positivos y negativos)."
                )
            return (
                "inconcluso",
                "Inconcluso",
                lista_valores,
                det_val,
                "Matriz semidefinida: al menos un autovalor es cero. El criterio no concluye."
            )

        # 2. Criterio del determinante clásico para 2 variables
        if n == 2 and det_val is not None:
            f_xx = float(matriz[0, 0].evalf())
            if det_val > eps and f_xx > eps:
                return (
                    "mínimo local",
                    "Mínimo local",
                    lista_valores,
                    det_val,
                    f"D = det(H) = {det_val:.4g} > 0 y f_xx = {f_xx:.4g} > 0 → Mínimo local."
                )
            if det_val > eps and f_xx < -eps:
                return (
                    "máximo local",
                    "Máximo local",
                    lista_valores,
                    det_val,
                    f"D = det(H) = {det_val:.4g} > 0 y f_xx = {f_xx:.4g} < 0 → Máximo local."
                )
            if det_val < -eps:
                return (
                    "punto silla",
                    "Punto silla",
                    lista_valores,
                    det_val,
                    f"D = det(H) = {det_val:.4g} < 0 → Punto silla."
                )
            return (
                "inconcluso",
                "Inconcluso",
                lista_valores,
                det_val,
                f"D = det(H) = 0 → Criterio no concluyente."
            )

        return ("inconcluso", "Inconcluso", lista_valores, det_val, "No se pudo clasificar analíticamente.")
    except Exception:
        return ("inconcluso", "Inconcluso", [], None, "Error al clasificar.")


def resolver_gradiente(funcion_txt, max_soluciones=50):
    """
    Resuelve ∇f = 0 y analiza el Hessiano en cada punto crítico.

    Acepta:
        f(x1, x2) = 2*x1^2 + 3*x2^2 - 8*x1 - 12*x2
        f(x, y) = x^3 - 3*x*y + y^3
        2*x1^2 + 3*x2^2 - 8*x1 - 12*x2  (detecta x1, x2 automáticamente)

    Devuelve un ResultadoGradiente con todas las fórmulas renderizadas.
    """
    nombre, variables, funcion = interpretar_funcion_multivariable(funcion_txt)

    nombre_tex = _tex(nombre)
    vars_tex = ", ".join(sp.latex(v) for v in variables)
    vars_str = ", ".join(str(v) for v in variables)

    # 1. Imagen de la función
    funcion_img = renderizar_formula(
        f"{nombre_tex}({vars_tex}) = {sp.latex(funcion)}"
    )

    # 2. Gradiente ∇f
    gradiente = [sp.diff(funcion, v) for v in variables]
    gradiente_strs = []
    gradiente_imgs = []

    for var, comp in zip(variables, gradiente):
        comp_simplificado = sp.simplify(comp)
        gradiente_strs.append(f"∂{nombre}/∂{var} = {comp_simplificado}")
        gradiente_imgs.append(renderizar_formula(
            rf"\frac{{\partial {nombre_tex}}}{{\partial {sp.latex(var)}}} = {sp.latex(comp_simplificado)}"
        ))

    # 3. Sistema ∇f = 0
    sistema_critico = [sp.Eq(comp, 0) for comp in gradiente]
    sistema_imgs = []

    for var, comp in zip(variables, gradiente):
        comp_simplificado = sp.simplify(comp)
        sistema_imgs.append(renderizar_formula(
            rf"\frac{{\partial {nombre_tex}}}{{\partial {sp.latex(var)}}} = {sp.latex(comp_simplificado)} = 0"
        ))

    # 4. Matriz Hessiana general
    hessiano = sp.hessian(funcion, variables)
    hessiano_img = renderizar_matriz(hessiano, prefijo=r"H = ")

    # 5. Resolver sistema ∇f = 0
    ecuaciones = list(gradiente)
    try:
        soluciones = sp.solve(ecuaciones, variables, dict=True)
    except Exception as exc:
        raise ValueError(
            "No se pudo resolver simbólicamente el sistema ∇f = 0. "
            "Revisa la función o prueba con una expresión polinómica."
        ) from exc

    # 6. Clasificar cada punto crítico real
    puntos = []
    idx = 1

    for solucion in soluciones[:max_soluciones]:
        if not all(v in solucion for v in variables):
            continue

        punto_coords = {}
        es_real = True

        for v in variables:
            val_sim = sp.simplify(solucion[v])
            val_n = sp.N(val_sim)
            # Descartar valores no reales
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

        # Evaluar Hessiano en el punto
        hessiano_punto = hessiano.subs(punto_coords)
        hessiano_punto_img = renderizar_matriz(hessiano_punto, prefijo=rf"H(P_{{{idx}}}) = ")
        hessiano_punto_str = str(hessiano_punto)

        # Clasificación
        tipo, clasificacion, autovalores, det_val, detalle = _clasificar_hessiano(hessiano_punto, variables)

        # Evaluar función f(P)
        valor_f = sp.simplify(funcion.subs(punto_coords))

        # Strings y LaTeX de coordenadas
        coords_partes = [f"{v} = {punto_coords[v]}" for v in variables]
        coords_str = ", ".join(coords_partes)
        valores_coords_latex = ", ".join(sp.latex(punto_coords[v]) for v in variables)

        coords_img = renderizar_formula(rf"P_{{{idx}}} = \left({valores_coords_latex}\right)")

        valor_f_str = f"{nombre}({coords_str}) = {valor_f}"
        valor_f_img = renderizar_formula(
            rf"{nombre_tex}\left({valores_coords_latex}\right) = {sp.latex(valor_f)}"
        )

        if autovalores:
            autov_str = ", ".join(f"λ_{i+1} ≈ {val:.4g}" for i, val in enumerate(autovalores))
        else:
            autov_str = "No calculables analíticamente"

        det_str = f"det(H) ≈ {det_val:.4g}" if det_val is not None else "det(H) no disponible"

        # Menores principales Δk: determinante de la submatriz k×k superior izquierda
        try:
            menores_str = ", ".join(
                f"Δ{k} = {float(hessiano_punto[:k, :k].det().evalf()):.4g}"
                for k in range(1, len(variables) + 1)
            )
        except Exception:
            menores_str = "Δk no disponibles"

        puntos.append(PuntoCriticoGradiente(
            indice=idx,
            punto=punto_coords,
            coordenadas_str=coords_str,
            coordenadas_img=coords_img,
            valor_funcion=valor_f,
            valor_funcion_str=valor_f_str,
            valor_funcion_img=valor_f_img,
            hessiano_evaluado=hessiano_punto,
            hessiano_evaluado_str=hessiano_punto_str,
            hessiano_evaluado_img=hessiano_punto_img,
            valores_propios=autovalores,
            valores_propios_str=autov_str,
            determinante=det_val,
            determinante_str=det_str,
            menores_str=menores_str,
            tipo=tipo,
            clasificacion=clasificacion,
            detalle_clasificacion=detalle,
        ))
        idx += 1

    if not soluciones:
        mensaje = (
            "No se encontraron soluciones al sistema ∇f = 0. "
            "La función no posee puntos críticos reales aislados."
        )
    elif not puntos:
        mensaje = (
            "El sistema produjo soluciones pero no se obtuvieron puntos críticos "
            "reales definidos para todas las variables."
        )
    else:
        mensaje = f"Se encontraron {len(puntos)} punto(s) crítico(s) y se clasificaron con éxito."

    return ResultadoGradiente(
        nombre=nombre,
        variables=variables,
        variables_str=vars_str,
        funcion=funcion,
        funcion_str=f"{nombre}({vars_str}) = {funcion}",
        funcion_img=funcion_img,
        gradiente=gradiente,
        gradiente_strs=gradiente_strs,
        gradiente_imgs=gradiente_imgs,
        sistema_critico=sistema_critico,
        sistema_imgs=sistema_imgs,
        hessiano=hessiano,
        hessiano_img=hessiano_img,
        puntos=puntos,
        mensaje=mensaje,
    )
