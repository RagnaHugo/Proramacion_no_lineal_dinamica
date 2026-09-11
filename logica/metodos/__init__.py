"""Métodos de optimización disponibles.

Cada método vive en su propio archivo dentro de esta carpeta y expone al
menos una función `resolver(...)` que recibe el texto de la función
ingresada por el usuario y devuelve un dataclass de resultado, ya separado
por paso para que la interfaz lo muestre directamente.

Para agregar un método nuevo:
    1. Crea un archivo nuevo aquí, por ejemplo `logica/metodos/mi_metodo.py`.
    2. Define ahí sus propios dataclasses de resultado y su función
       `resolver(...)` (mira `criterio_segunda_derivada.py` como ejemplo).
    3. Impórtalo donde se necesite, por ejemplo:
           from logica.metodos.mi_metodo import resolver
    4. Si el método grafica una función de una variable, reutiliza las
       funciones de `logica/graficador.py` en vez de duplicarlas.
"""
