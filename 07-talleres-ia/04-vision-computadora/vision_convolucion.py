"""Aplica desenfoque gaussiano y operadores Sobel a una imagen sintética."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt


GAUSSIANO = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]]) / 16
SOBEL_X = np.array([[1, 0, -1], [2, 0, -2], [1, 0, -1]])
SOBEL_Y = SOBEL_X.T
SALIDA = Path(__file__).resolve().parents[2] / "resultados" / "vision_convolucion.png"


def imagen_sintetica() -> np.ndarray:
    y, x = np.indices((96, 112))
    imagen = np.full(x.shape, 0.13)
    imagen[(x >= 15) & (x < 50) & (y >= 18) & (y < 49)] = 0.83
    imagen[(x - 78)**2 + (y - 48)**2 <= 18**2] = 0.64
    imagen[(y > 75) & (np.abs(x - 44) <= y - 74)] = 0.9
    ruido = np.random.default_rng(19).normal(0, 0.045, imagen.shape)
    return np.clip(imagen + ruido, 0, 1)


def convolucion_2d(imagen: np.ndarray, nucleo: np.ndarray) -> np.ndarray:
    if imagen.ndim != 2 or imagen.size == 0 or nucleo.ndim != 2:
        raise ValueError("La imagen y el núcleo deben ser matrices bidimensionales.")
    alto, ancho = nucleo.shape
    if alto % 2 != 1 or ancho % 2 != 1:
        raise ValueError("Las dimensiones del núcleo deben ser impares.")
    borde = ((alto // 2, alto // 2), (ancho // 2, ancho // 2))
    extendida = np.pad(imagen, borde, mode="reflect")
    ventanas = np.lib.stride_tricks.sliding_window_view(extendida, nucleo.shape)
    # Girar el núcleo distingue la convolución de la correlación cruzada.
    return np.einsum("ijab,ab->ij", ventanas, nucleo[::-1, ::-1])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args()
    imagen = imagen_sintetica()
    suave = convolucion_2d(imagen, GAUSSIANO)
    gx = convolucion_2d(suave, SOBEL_X)
    gy = convolucion_2d(suave, SOBEL_Y)
    bordes = np.hypot(gx, gy)
    print(f"Magnitud máxima del gradiente: {bordes.max():.3f}")

    figura, ejes = plt.subplots(1, 3, figsize=(11, 3.4), layout="constrained")
    ejes[0].imshow(imagen, cmap="gray", vmin=0, vmax=1)
    ejes[1].imshow(suave, cmap="gray", vmin=0, vmax=1)
    mapa = ejes[2].imshow(bordes, cmap="magma", vmin=0)
    for eje, titulo in zip(ejes, ("Imagen sintética", "Suavizado gaussiano", "Magnitud Sobel")):
        eje.set_title(titulo)
        eje.axis("off")
    figura.colorbar(mapa, ax=ejes[2], label="Magnitud")
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(args.salida, format="png", dpi=150)
    plt.close(figura)
    print(f"Gráfica guardada en {args.salida}")


if __name__ == "__main__":
    main()
