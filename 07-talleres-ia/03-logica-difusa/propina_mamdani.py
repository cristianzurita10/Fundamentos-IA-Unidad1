"""Estima una propina con inferencia difusa de Mamdani y centroide."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt


CALIFICACION = np.linspace(0, 10, 201)
PORCENTAJE = np.linspace(0, 30, 601)
ENTRADAS = {
    "baja": np.interp(CALIFICACION, [0, 2, 5, 10], [1, 1, 0, 0]),
    "media": np.interp(CALIFICACION, [0, 2, 5, 8, 10], [0, 0, 1, 0, 0]),
    "alta": np.interp(CALIFICACION, [0, 5, 8, 10], [0, 0, 1, 1]),
}
PROPINA = {
    "baja": np.interp(PORCENTAJE, [0, 5, 12, 30], [0, 1, 0, 0]),
    "media": np.interp(PORCENTAJE, [0, 8, 15, 22, 30], [0, 0, 1, 0, 0]),
    "alta": np.interp(PORCENTAJE, [0, 18, 25, 30], [0, 0, 1, 0]),
}
# Filas para servicio y columnas para comida, en orden baja/media/alta.
REGLAS = (
    ("baja", "baja", "media"),
    ("baja", "media", "alta"),
    ("media", "alta", "alta"),
)
SALIDA = Path(__file__).resolve().parents[2] / "resultados" / "propina_mamdani.png"


def calcular_propina(servicio: float, comida: float) -> tuple[float, np.ndarray]:
    if not (0 <= servicio <= 10 and 0 <= comida <= 10):
        raise ValueError("Las calificaciones deben estar entre 0 y 10.")
    grados_servicio = [np.interp(servicio, CALIFICACION, curva) for curva in ENTRADAS.values()]
    grados_comida = [np.interp(comida, CALIFICACION, curva) for curva in ENTRADAS.values()]
    recortes = []
    for i, grado_servicio in enumerate(grados_servicio):
        for j, grado_comida in enumerate(grados_comida):
            fuerza = min(grado_servicio, grado_comida)
            recortes.append(np.minimum(fuerza, PROPINA[REGLAS[i][j]]))
    agregada = np.maximum.reduce(recortes)

    # Centroide por integración trapezoidal en el universo de salida.
    pesos = np.diff(PORCENTAJE) / 2
    area = pesos @ (agregada[1:] + agregada[:-1])
    perfil_momento = PORCENTAJE * agregada
    momento = pesos @ (perfil_momento[1:] + perfil_momento[:-1])
    return float(momento / area), agregada


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--servicio", type=float, default=8.0, help="calificación entre 0 y 10")
    parser.add_argument("--comida", type=float, default=6.5, help="calificación entre 0 y 10")
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args()
    try:
        porcentaje, agregada = calcular_propina(args.servicio, args.comida)
    except ValueError as error:
        parser.error(str(error))
    print(f"Propina sugerida: {porcentaje:.2f} %")

    figura, ejes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True, layout="constrained")
    for eje, titulo, valor in zip(ejes[:2], ("Servicio", "Comida"), (args.servicio, args.comida)):
        for etiqueta, curva in ENTRADAS.items():
            eje.plot(CALIFICACION, curva, label=etiqueta)
        eje.axvline(valor, color="black", linestyle=":")
        eje.set(title=titulo, xlabel="Calificación")
    ejes[0].set_ylabel("Grado de pertenencia")
    ejes[0].set_ylim(-0.04, 1.32)
    ejes[0].set_yticks(np.linspace(0, 1, 6))
    ejes[0].legend(loc="upper center", ncols=3, fontsize="small")
    salida = ejes[2]
    for etiqueta, curva in PROPINA.items():
        salida.plot(PORCENTAJE, curva, label=etiqueta)
    salida.fill_between(PORCENTAJE, agregada, color="#24556b", alpha=0.25, label="Agregación")
    salida.axvline(porcentaje, color="black", linestyle=":", label=f"{porcentaje:.2f} %")
    salida.set(title="Inferencia y centroide", xlabel="Propina (%)")
    salida.legend(loc="upper center", ncols=2, fontsize="small")
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(args.salida, format="png", dpi=150)
    plt.close(figura)
    print(f"Gráfica guardada en {args.salida}")


if __name__ == "__main__":
    main()
