import numpy as np
import pytest


XOR = "07-talleres-ia/01-red-neuronal/red_xor.py"
PLN = "07-talleres-ia/02-procesamiento-lenguaje/pln_tfidf.py"
DIFUSA = "07-talleres-ia/03-logica-difusa/propina_mamdani.py"
VISION = "07-talleres-ia/04-vision-computadora/vision_convolucion.py"


@pytest.mark.parametrize(
    ("script", "texto"),
    [(XOR, "[0, 1, 1, 0]"), (PLN, "Vocabulario:"), (DIFUSA, "Propina sugerida:"), (VISION, "Magnitud máxima")],
)
def test_ejecutables_y_png(script, texto, ejecutar_python, verificar_png, tmp_path):
    archivo = tmp_path / "graficas" / "salida.png"
    resultado = ejecutar_python(script, "--salida", archivo)
    assert texto in resultado.stdout
    verificar_png(archivo)


def test_xor_aprende_sus_cuatro_casos(cargar_modulo):
    red = cargar_modulo(XOR)
    pesos, perdidas = red.entrenar()
    _, _, probabilidades = red.propagacion(red.XOR_X, pesos)
    np.testing.assert_array_equal(probabilidades >= 0.5, red.XOR_Y)
    assert perdidas[-1] < 0.03 and perdidas[-1] < perdidas[0]


def test_tfidf_y_similitud_incluyen_documento_vacio(cargar_modulo):
    pln = cargar_modulo(PLN)
    assert pln.tokenizar("¡RUTAS y tráfico 2026!") == ["rutas", "y", "tráfico"]
    vocabulario, matriz = pln.calcular_tfidf(["rutas reparto", "rutas entrega", "consulta", ""])
    assert vocabulario == ["consulta", "entrega", "reparto", "rutas"]
    assert matriz[0, 2] > matriz[0, 3]
    similitud = pln.similitud_coseno(matriz)
    np.testing.assert_allclose(similitud, similitud.T)
    np.testing.assert_allclose(similitud.diagonal(), [1, 1, 1, 0])
    assert similitud[0, 1] > similitud[0, 2]
    assert np.all(similitud[3] == 0)


def test_mamdani_membresias_y_centroide(cargar_modulo):
    difusa = cargar_modulo(DIFUSA)
    baja, _ = difusa.calcular_propina(0, 0)
    media, _ = difusa.calcular_propina(5, 5)
    alta, agregada = difusa.calcular_propina(10, 10)
    assert 0 < baja < media < alta < 30
    assert media == pytest.approx(15)
    np.testing.assert_allclose(agregada, difusa.PROPINA["alta"])
    for servicio in (0, 2.5, 5, 8, 10):
        for comida in (0, 2.5, 5, 8, 10):
            valor, curva = difusa.calcular_propina(servicio, comida)
            assert 0 < valor < 30
            assert np.all((curva >= 0) & (curva <= 1))
    with pytest.raises(ValueError, match="entre 0 y 10"):
        difusa.calcular_propina(-1, 5)


def test_convolucion_distingue_bordes_y_gira_nucleo(cargar_modulo):
    vision = cargar_modulo(VISION)
    imagen = np.ones((10, 10))
    np.testing.assert_allclose(vision.convolucion_2d(imagen, vision.GAUSSIANO), imagen)
    np.testing.assert_allclose(vision.convolucion_2d(imagen, vision.SOBEL_X), 0)
    imagen[:, :5] = 0
    bordes = vision.convolucion_2d(imagen, vision.SOBEL_X)
    np.testing.assert_array_equal(bordes[0], [0, 0, 0, 0, 4, 4, 0, 0, 0, 0])
    with pytest.raises(ValueError, match="impares"):
        vision.convolucion_2d(imagen, np.ones((2, 2)))
