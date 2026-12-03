"""Entrena una red feedforward para XOR con retropropagación implementada en NumPy."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt


XOR_X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
XOR_Y = np.array([[0], [1], [1], [0]], dtype=float)
SALIDA = Path(__file__).resolve().parents[2] / "resultados" / "red_xor.png"


def propagacion(x, pesos):
    w1, b1, w2, b2 = pesos
    oculta = np.tanh(x @ w1 + b1)
    logits = oculta @ w2 + b2
    probabilidades = (1 + np.tanh(logits / 2)) / 2  # Sigmoide estable
    return oculta, logits, probabilidades


def entrenar(x=XOR_X, y=XOR_Y, iteraciones=4000, tasa=0.15, semilla=7):
    rng = np.random.default_rng(semilla)
    w1 = rng.normal(0, 0.7, size=(x.shape[1], 4))
    b1 = np.zeros((1, 4))
    w2 = rng.normal(0, 0.7, size=(4, 1))
    b2 = np.zeros((1, 1))
    pesos = (w1, b1, w2, b2)
    perdidas = []
    for _ in range(iteraciones):
        oculta, logits, probabilidades = propagacion(x, pesos)
        # Entropía cruzada binaria expresada en función de los logits.
        perdidas.append(np.mean(np.logaddexp(0, logits) - y * logits))
        grad_salida = (probabilidades - y) / len(x)
        grad_oculta = (grad_salida @ w2.T) * (1 - oculta**2)
        w1 -= tasa * (x.T @ grad_oculta)
        b1 -= tasa * grad_oculta.sum(axis=0)
        w2 -= tasa * (oculta.T @ grad_salida)
        b2 -= tasa * grad_salida.sum(axis=0)
    return pesos, np.array(perdidas)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args()
    pesos, perdidas = entrenar()
    _, _, probabilidades = propagacion(XOR_X, pesos)
    print("XOR:", (probabilidades.ravel() >= 0.5).astype(int).tolist())
    print(f"Pérdida de entrenamiento: {perdidas[0]:.4f} → {perdidas[-1]:.4f}")

    eje_x = np.linspace(-0.3, 1.3, 120)
    x1, x2 = np.meshgrid(eje_x, eje_x)
    cuadricula = np.column_stack((x1.ravel(), x2.ravel()))
    _, _, region = propagacion(cuadricula, pesos)
    figura, (curva, frontera) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    curva.plot(np.arange(1, len(perdidas) + 1), perdidas, color="#176870")
    curva.set(xlabel="Iteración", ylabel="Entropía cruzada", title="Aprendizaje de XOR")
    superficie = frontera.contourf(x1, x2, region.reshape(x1.shape), levels=np.linspace(0, 1, 11), cmap="coolwarm")
    frontera.scatter(*XOR_X.T, c=XOR_Y.ravel(), cmap="coolwarm", vmin=0, vmax=1, edgecolors="black")
    frontera.set(xlabel="Entrada x₁", ylabel="Entrada x₂", title="Superficie de decisión", aspect="equal")
    figura.colorbar(superficie, ax=frontera, label="Probabilidad de XOR = 1")
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(args.salida, format="png", dpi=150)
    plt.close(figura)
    print(f"Gráfica guardada en {args.salida}")


if __name__ == "__main__":
    main()
