def test_verifica_dependencias_y_escribe_grafica(ejecutar_python, verificar_png, tmp_path):
    archivo = tmp_path / "resultados" / "mi gráfica.png"
    resultado = ejecutar_python("01-configuracion-entorno/verificar_entorno.py", "--salida", archivo)
    for paquete in ("Python", "numpy", "pandas", "matplotlib", "scikit-learn", "scipy"):
        assert any(linea.startswith(f"{paquete} ") for linea in resultado.stdout.splitlines())
    assert "[[5, 11], [11, 25]]" in resultado.stdout
    verificar_png(archivo)
