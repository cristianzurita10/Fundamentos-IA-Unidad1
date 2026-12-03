import csv
import os
from pathlib import Path
import shutil
import subprocess

import pytest


@pytest.fixture(scope="module")
def bash():
    configurado = os.environ.get("BASH")
    if configurado:
        return configurado
    if os.name == "nt":
        git_bash = Path(os.getenv("ProgramFiles", r"C:\Program Files")) / "Git/bin/bash.exe"
        if git_bash.is_file():
            return str(git_bash)
    encontrado = shutil.which("bash")
    if encontrado:
        return encontrado
    pytest.skip("Bash no está instalado. Define BASH con la ruta de un ejecutable Bash.")


@pytest.fixture
def ejecutar_bash(bash, tmp_path):
    # Copia la práctica para probar las rutas predeterminadas desde otro directorio.
    original = Path(__file__).resolve().parents[1] / "02-limpieza-datos-bash"
    carpeta = shutil.copytree(original, tmp_path / "práctica de Bash")

    def ejecutar(*argumentos, check=True):
        return subprocess.run(
            [bash, (carpeta / "limpiar_y_unir.sh").as_posix(), *map(str, argumentos)],
            cwd=tmp_path,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
            check=check,
        )

    return ejecutar


def test_csv_de_la_practica(ejecutar_bash, tmp_path):
    ejecutar_bash()
    salida = tmp_path / "resultados" / "regresion.csv"
    with salida.open(newline="", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        assert lector.fieldnames == ["cliente_id", "visitas_mes", "antiguedad_meses", "gasto_mes_mxn"]
        filas = list(lector)
    ids = [fila["cliente_id"] for fila in filas]
    assert ids == [f"C-{numero:03}" for numero in (1, 2, 3, 4, 5, 6, 7, 9, 10)]
    assert filas[1]["visitas_mes"] == "8"
    assert filas[1]["gasto_mes_mxn"] == "794.00"
    assert filas[3]["visitas_mes"] == "5"
    assert filas[3]["gasto_mes_mxn"] == "486.20"
    assert filas[4]["gasto_mes_mxn"] == "0"


def test_csv_crlf_y_salida_personalizada(ejecutar_bash, tmp_path):
    clientes = tmp_path / "datos clientes.csv"
    compras = tmp_path / "datos compras.csv"
    clientes.write_bytes(b"cliente_id, visitas_mes, antiguedad_meses\r\n c-020 , 4, 12\r\n")
    compras.write_bytes(b"cliente_id, gasto_mes_mxn\r\nC-020, 5.9\r\nC-019, 99\r\n")
    ejecutar_bash(clientes.name, compras.name, "otra salida/limpio.csv")
    salida = tmp_path / "otra salida" / "limpio.csv"
    assert salida.read_text(encoding="utf-8").splitlines() == [
        "cliente_id,visitas_mes,antiguedad_meses,gasto_mes_mxn",
        "C-020,4,12,5.9",
    ]


def test_encabezado_invalido_no_reemplaza_salida(ejecutar_bash, tmp_path):
    (tmp_path / "clientes.csv").write_text("id,visitas,meses\n", encoding="utf-8")
    (tmp_path / "compras.csv").write_text("cliente_id,gasto_mes_mxn\n", encoding="utf-8")
    salida = tmp_path / "resultado.csv"
    salida.write_text("dato previo", encoding="utf-8")
    resultado = ejecutar_bash("clientes.csv", "compras.csv", "resultado.csv", check=False)
    assert resultado.returncode != 0
    assert "Encabezado inesperado" in resultado.stderr
    assert salida.read_text(encoding="utf-8") == "dato previo"
