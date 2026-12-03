"""Comprueba las dependencias científicas y escribe una gráfica sin abrir ventanas."""

import argparse
from importlib import import_module
from pathlib import Path
import sys


DEPENDENCIAS = {
    "numpy": "numpy",
    "pandas": "pandas",
    "matplotlib": "matplotlib",
    "scikit-learn": "sklearn",
    "scipy": "scipy",
}
SALIDA = Path(__file__).resolve().parents[1] / "resultados" / "entorno.png"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA, help="ruta del PNG")
    args = parser.parse_args()

    if sys.version_info < (3, 10):
        print("Se requiere Python 3.10 o posterior.", file=sys.stderr)
        return 1
    print(f"Python {sys.version.split()[0]}")
    modulos = {}
    for nombre, modulo in DEPENDENCIAS.items():
        try:
            modulos[nombre] = import_module(modulo)
        except Exception as error:
            print(f"{nombre}: error de importación ({error})", file=sys.stderr)
        else:
            print(f"{nombre} {modulos[nombre].__version__}")
    if len(modulos) != len(DEPENDENCIAS):
        print("Instala las dependencias con python -m pip install -r requirements.txt.", file=sys.stderr)
        return 1

    np = modulos["numpy"]
    matriz = np.array([[1, 2], [3, 4]])
    producto = matriz @ matriz.T
    if not np.array_equal(producto, [[5, 11], [11, 25]]):
        print(f"Producto matricial inesperado: {producto.tolist()}", file=sys.stderr)
        return 1
    print(f"Producto A·Aᵀ correcto: {producto.tolist()}")

    modulos["matplotlib"].use("Agg")
    plt = import_module("matplotlib.pyplot")
    figura, eje = plt.subplots(figsize=(5, 3), layout="constrained")
    eje.plot([0, 1, 2, 3], [0, 1, 4, 9], marker="o", color="#18676c")
    eje.set(xlabel="x", ylabel="x²", title="Prueba de Matplotlib")
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(args.salida, format="png", dpi=140)
    plt.close(figura)
    print(f"Gráfica guardada en {args.salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
