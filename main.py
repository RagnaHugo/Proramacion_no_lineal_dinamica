import os

import libreria_grafica_hugo as ft

from interfaz import tema
from interfaz.shell import build_shell


def main(page: ft.Page):
    page.title = "Programación No Lineal y Dinámica"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.bgcolor = tema.FONDO
    page.fonts = {tema.FUENTE: "fuentes/Inter.ttf"}
    page.theme = ft.Theme(font_family=tema.FUENTE)
    page.window.icon = "icono_app.ico"
    page.add(build_shell(page))


if __name__ == "__main__":
    puerto = os.environ.get("PORT")
    if puerto:
        # Desplegado como servicio web (ej. Render): PORT lo define el
        # hosting. Se abre en el navegador del usuario en vez de una
        # ventana de escritorio.
        ft.run(main, assets_dir="recursos", view=ft.AppView.WEB_BROWSER, host="0.0.0.0", port=int(puerto))
    else:
        # Desarrollo local: ventana de escritorio, como siempre.
        ft.run(main, assets_dir="recursos")
