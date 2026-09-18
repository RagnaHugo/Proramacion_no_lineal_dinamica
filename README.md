# Programación No Lineal y Dinámica

Aplicación de escritorio (Flet/Python) para analizar funciones de una
variable con tres métodos (criterio de la 2ª derivada, Newton-Raphson y
sección áurea). Cada uno grafica el resultado con más detalle (el punto
hallado y, cuando aplica, la curva de la derivada) y deja graficar la
función en una ventana emergente antes de resolver, para elegir un buen
punto inicial o intervalo. Las gráficas tienen zoom (rueda del mouse o botones
+ − ◀ ▶) y el criterio de la 2ª derivada acepta un intervalo [a, b] opcional.

## Requisitos

- [Python 3.13](https://www.python.org/downloads/) (o una versión 3.10+ debería funcionar igual)
- Git

## Instalación

Cloná el repositorio y entrá a la carpeta:

```bash
git clone https://github.com/RagnaHugo/Proramacion_no_lineal_dinamica.git
cd Proramacion_no_lineal_dinamica
```

Creá un entorno virtual e instalá las dependencias:

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> El `.venv` no se sube al repositorio (está en `.gitignore`) porque queda
> atado a la máquina donde se crea — cada quien debe generar el suyo con
> los pasos de arriba. Si alguna vez ves el error
> `Could not find platform independent libraries <prefix>`, es señal de que
> el `.venv` que estás usando fue creado en otra computadora: borralo y
> creá uno nuevo con estos mismos comandos.

## Ejecutar

Con el entorno virtual activado:

```bash
python main.py
```

La primera vez, Flet descarga una sola vez su runtime de escritorio — puede
tardar unos segundos en abrir la ventana.

## Generar un ejecutable (.exe)

Con el entorno virtual activado, instalá PyInstaller (una sola vez) y empaquetá:

```powershell
pip install pyinstaller
flet pack main.py -n "ProgramacionNoLinealYDinamica" -i "recursos/icono_app.ico" --add-data "recursos:recursos"
```

El `.exe` queda en `dist/` (no se sube al repositorio — pesa ~100 MB y se
regenera con este comando). Es un solo archivo, corre sin instalar Python
ni las librerías en la máquina destino.

> Algunos antivirus marcan como sospechosos los ejecutables generados con
> PyInstaller (falso positivo muy común, por cómo empaqueta el binario, no
> porque tenga algo malicioso). Si esto es un problema, la alternativa de
> abajo (desplegarlo como página web) lo evita por completo.

## Desplegar como página web (Render)

La misma app puede correr como servicio web en vez de ventana de
escritorio — `main.py` ya detecta la variable de entorno `PORT` (la que
pone el hosting) y cambia de modo automáticamente, sin tocar nada.

1. Subí el repositorio a GitHub (si no lo está ya).
2. Creá una cuenta en [Render](https://render.com/) (tiene capa gratuita)
   y conectá tu repositorio.
3. Elegí "New Web Service" → seleccioná este repo. Render detecta
   `render.yaml` solo y configura todo (build: `pip install -r
   requirements.txt`, start: `python main.py`).
4. Al terminar el despliegue, Render te da una URL pública — ábrila en
   cualquier navegador, sin instalar nada.

Cada `git push` a la rama conectada vuelve a desplegar automáticamente.

## Estructura del proyecto

```
main.py                    # punto de entrada
logica/                    # matemática pura (sin nada de interfaz)
  parser.py                #   interpreta el texto de la función
  graficador.py             #   arma la gráfica de una función (compartido por los métodos)
  formula.py                 #   tipografía matemática (LaTeX -> imagen)
  busqueda_en_intervalo.py    #   puntos críticos dentro de un intervalo [a, b]
  metodos/                  #   un archivo por método, cada uno con su función resolver(...)
    criterio_segunda_derivada.py  #   deriva, resuelve puntos críticos, clasifica
    newton_raphson.py              #   halla una raíz de f(x) = 0 por iteración
    seccion_aurea.py                #   halla un mínimo o máximo en [a, b] por iteración
interfaz/                  # todo lo visual (Flet)
  tema.py                   #   colores, fuente, medidas
  iconos.py                  #   nombres de los íconos SVG
  componentes.py              #   piezas reutilizables (tarjetas, botones, etc.)
  sidebar.py, shell.py         #   armazón de la app (barra lateral + navegación)
  inicio_view.py, pnl_view.py,
  newton_view.py, aurea_view.py,
  informacion_view.py             #   las cinco pantallas
  datos_proyecto.py             #   universidad, curso, docente, integrantes — editar acá
recursos/                  # assets: escudo, fuente Inter, íconos SVG
```
