"""Exportar el resultado de un método (por ahora, Lagrange) a un documento
Word (.docx), para entregar o imprimir (sección 8)."""

import base64
import io
from pathlib import Path

from docx import Document
from docx.shared import Inches


def _agregar_imagen(doc, imagen_base64, ancho_pulgadas=4.5):
    if not imagen_base64:
        return
    datos = base64.b64decode(imagen_base64)
    doc.add_picture(io.BytesIO(datos), width=Inches(ancho_pulgadas))


def _carpeta_descargas():
    """Carpeta de Descargas del usuario; si no existe, su carpeta personal."""
    descargas = Path.home() / "Downloads"
    return descargas if descargas.is_dir() else Path.home()


def exportar_lagrange_docx(resultado, nombre_archivo=None):
    """Genera un .docx con el desarrollo completo de un ResultadoLagrange
    (función, restricciones, Lagrangiano, sistema, Hessiana orlada, cada
    punto crítico con su clasificación, y la conclusión) y lo guarda en la
    carpeta de Descargas del usuario. Devuelve la ruta del archivo guardado.
    """
    doc = Document()
    doc.add_heading("Multiplicadores de Lagrange — Resultado", level=1)

    doc.add_heading("1. Función y restricciones", level=2)
    _agregar_imagen(doc, resultado.funcion_img)
    for img in resultado.restricciones_imgs:
        _agregar_imagen(doc, img)

    doc.add_heading("2. Lagrangiano", level=2)
    _agregar_imagen(doc, resultado.lagrangiano_img)

    doc.add_heading("3. Sistema ∇L = 0", level=2)
    for img in resultado.sistema_imgs:
        _agregar_imagen(doc, img, ancho_pulgadas=4.0)

    if resultado.pasos_gauss_jordan:
        doc.add_heading("4. Resolución por Gauss-Jordan", level=2)
        for descripcion, img in resultado.pasos_gauss_jordan:
            doc.add_paragraph(descripcion)
            _agregar_imagen(doc, img, ancho_pulgadas=4.0)

    if resultado.puntos:
        doc.add_heading("5. Puntos críticos y clasificación", level=2)
        for p in resultado.puntos:
            doc.add_heading(f"X*_{p.indice} — {p.clasificacion}", level=3)
            _agregar_imagen(doc, p.coordenadas_img, ancho_pulgadas=3.0)
            for img in p.lambdas_imgs:
                _agregar_imagen(doc, img, ancho_pulgadas=2.5)
            _agregar_imagen(doc, p.hessiana_orlada_img, ancho_pulgadas=4.0)
            doc.add_paragraph(p.detalle_clasificacion)
            _agregar_imagen(doc, p.valor_funcion_img, ancho_pulgadas=3.5)
    else:
        doc.add_heading("5. Resultado", level=2)
        doc.add_paragraph(resultado.mensaje)

    if resultado.comparacion_sustitucion:
        doc.add_heading("6. Comprobación por sustitución", level=2)
        comp = resultado.comparacion_sustitucion
        _agregar_imagen(doc, comp["despeje_img"], ancho_pulgadas=3.0)
        _agregar_imagen(doc, comp["f_sustituida_img"], ancho_pulgadas=4.0)
        for pto in comp["puntos"]:
            _agregar_imagen(doc, pto["coords_img"], ancho_pulgadas=3.0)
            doc.add_paragraph(pto["tipo"])
            _agregar_imagen(doc, pto["valor_img"], ancho_pulgadas=3.0)

    carpeta = _carpeta_descargas()
    if nombre_archivo is None:
        nombre_archivo = "lagrange_resultado.docx"
    ruta = carpeta / nombre_archivo
    contador = 1
    while ruta.exists():
        ruta = carpeta / f"{Path(nombre_archivo).stem}_{contador}{Path(nombre_archivo).suffix}"
        contador += 1

    doc.save(str(ruta))
    return ruta
