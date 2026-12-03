from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def cargar_modulo():
    def cargar(ruta):
        archivo = ROOT / ruta
        if archivo.stem not in sys.modules:
            spec = spec_from_file_location(archivo.stem, archivo)
            modulo = module_from_spec(spec)
            sys.modules[archivo.stem] = modulo
            spec.loader.exec_module(modulo)
        return sys.modules[archivo.stem]

    return cargar


@pytest.fixture
def ejecutar_python(tmp_path):
    def ejecutar(script, *argumentos, check=True, env=None):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / script), *map(str, argumentos)],
            cwd=tmp_path,
            capture_output=True,
            encoding="utf-8",
            timeout=45,
            check=check,
            env=env,
        )

    return ejecutar


@pytest.fixture
def verificar_png():
    from PIL import Image

    def verificar(archivo):
        with Image.open(archivo) as imagen:
            assert imagen.format == "PNG"
            assert imagen.width >= 400 and imagen.height >= 300
            imagen.verify()

    return verificar
