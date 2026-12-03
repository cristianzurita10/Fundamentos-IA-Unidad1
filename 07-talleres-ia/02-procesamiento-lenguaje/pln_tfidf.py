"""Calcula TF-IDF y similitud coseno de un corpus breve en español."""

import argparse
from collections import Counter
from pathlib import Path
import re
import unicodedata

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt


DOCUMENTOS = {
    "Rutas A": "La logística optimiza rutas de reparto y tiempos de entrega.",
    "Rutas B": "La logística ajusta rutas de reparto por tráfico y demanda.",
    "Clínica": "La clínica organiza consultas médicas y recordatorios para pacientes.",
    "Inventario": "El almacén revisa la demanda y prepara pedidos para el reparto.",
}
SALIDA = Path(__file__).resolve().parents[2] / "resultados" / "pln_tfidf.png"


def tokenizar(texto: str) -> list[str]:
    texto = unicodedata.normalize("NFKC", texto).casefold()
    return re.findall(r"[^\W\d_]+", texto)


def calcular_tfidf(documentos: list[str]) -> tuple[list[str], np.ndarray]:
    conteos = [Counter(tokenizar(documento)) for documento in documentos]
    vocabulario = sorted(set().union(*conteos))
    matriz = np.zeros((len(conteos), len(vocabulario)))
    for i, documento in enumerate(conteos):
        total = sum(documento.values())
        if total:
            matriz[i] = [documento[termino] / total for termino in vocabulario]
    frecuencia_documental = (matriz > 0).sum(axis=0)
    idf = np.log((1 + len(conteos)) / (1 + frecuencia_documental)) + 1
    return vocabulario, matriz * idf


def similitud_coseno(matriz: np.ndarray) -> np.ndarray:
    normas = np.linalg.norm(matriz, axis=1, keepdims=True)
    unitarios = np.divide(matriz, normas, out=np.zeros_like(matriz, dtype=float), where=normas > 0)
    return np.clip(unitarios @ unitarios.T, -1, 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=SALIDA)
    args = parser.parse_args()
    etiquetas = list(DOCUMENTOS)
    vocabulario, tfidf = calcular_tfidf(list(DOCUMENTOS.values()))
    similitud = similitud_coseno(tfidf)
    print(f"Vocabulario: {len(vocabulario)} términos")
    print(f"Similitud Rutas A / Rutas B: {similitud[0, 1]:.3f}")
    print(f"Similitud Rutas A / Clínica: {similitud[0, 2]:.3f}")

    figura, eje = plt.subplots(figsize=(6.5, 5), layout="constrained")
    mapa = eje.imshow(similitud, cmap="YlGnBu", vmin=0, vmax=1)
    eje.set_xticks(range(len(etiquetas)), etiquetas, rotation=25, ha="right")
    eje.set_yticks(range(len(etiquetas)), etiquetas)
    eje.set_title("Similitud coseno entre documentos")
    for fila, columna in np.ndindex(similitud.shape):
        valor = similitud[fila, columna]
        eje.text(columna, fila, f"{valor:.2f}", ha="center", va="center", color="white" if valor > 0.62 else "black")
    figura.colorbar(mapa, ax=eje, label="Similitud")
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(args.salida, format="png", dpi=150)
    plt.close(figura)
    print(f"Gráfica guardada en {args.salida}")


if __name__ == "__main__":
    main()
