from importlib.util import find_spec
import json
import socket
import sys

import pytest


SCRIPT = "06-agentes-crewai/crew_investigacion.py"


def test_demo_genera_informe_sin_llm_ni_red(cargar_modulo, monkeypatch, capsys):
    def bloquear_red(*args, **kwargs):
        raise AssertionError("La demo intentó usar la red.")

    monkeypatch.setattr(socket, "socket", bloquear_red)
    monkeypatch.setitem(sys.modules, "crewai", None)
    monkeypatch.setattr(sys, "argv", [SCRIPT, "--demo", "--tema", "Pruebas en logística"])
    modulo = cargar_modulo(SCRIPT)
    assert modulo.main() == 0
    informe = capsys.readouterr().out
    assert "# Pruebas en logística" in informe
    assert "Modo demo" in informe
    assert "## Hallazgos" in informe and "## Fuentes" in informe
    assert all(nota.url in informe for nota in modulo.investigar_demo())


def test_cli_demo_es_repetible_y_guarda_markdown(ejecutar_python, tmp_path):
    archivo = tmp_path / "entregas" / "informe.md"
    primero = ejecutar_python(SCRIPT, "--demo", "--salida", archivo)
    segundo = ejecutar_python(SCRIPT, "--demo")
    assert primero.stdout == segundo.stdout == archivo.read_text(encoding="utf-8")


@pytest.mark.parametrize("url", ["127.0.0.1:11434", "http://127.0.0.1:11434/v1/"])
def test_url_de_ollama(cargar_modulo, url):
    modulo = cargar_modulo(SCRIPT)
    assert modulo.endpoint_ollama(url) == "http://127.0.0.1:11434/v1"


def test_crew_real_con_respuestas_http_simuladas(cargar_modulo, monkeypatch, tmp_path):
    if find_spec("crewai") is None:
        pytest.skip("Instala 06-agentes-crewai/requirements.txt para probar el adaptador de Ollama.")
    import httpx

    solicitudes = []
    modelo = "qwen2.5:1.5b"
    ficha = "Ficha de control: medir el desempeño en una tarea observable."
    informe = "# Informe de control\n\nConclusión elaborada a partir de la ficha."

    def simular_ollama(cliente, solicitud, *args, **kwargs):
        assert str(solicitud.url) == "http://127.0.0.1:11434/v1/chat/completions"
        datos = json.loads(solicitud.read())
        solicitudes.append(datos)
        contenido = ficha if len(solicitudes) == 1 else f"{informe} Esta frase quedó a medio"
        return httpx.Response(
            200,
            request=solicitud,
            json={
                "id": f"prueba-{len(solicitudes)}",
                "object": "chat.completion",
                "created": 0,
                "model": modelo,
                "choices": [{
                    "index": 0,
                    "message": {"role": "assistant", "content": f"Final Answer: {contenido}"},
                    "finish_reason": "stop",
                }],
            },
        )

    # Ejecuta CrewAI y el SDK real. Solo sustituye el transporte hacia Ollama.
    monkeypatch.setenv("OTEL_SDK_DISABLED", "true")
    monkeypatch.setenv("CREWAI_DISABLE_TELEMETRY", "true")
    monkeypatch.setenv("CREWAI_STORAGE_DIR", str(tmp_path))
    monkeypatch.setattr(httpx.Client, "send", simular_ollama)
    modulo = cargar_modulo(SCRIPT)
    salida = modulo.ejecutar_ollama("Evaluación observable", modelo, "http://127.0.0.1:11434")
    assert informe in salida
    assert "Esta frase quedó a medio" not in salida
    assert "## Pregunta para el taller" in salida
    assert "## Fuentes" in salida
    assert all(nota.url in salida for nota in modulo.DOSIER)
    assert len(solicitudes) == 2
    assert all(solicitud["model"] == modelo for solicitud in solicitudes)
    assert all(
        solicitud.get("max_tokens", solicitud.get("max_completion_tokens")) == 320
        for solicitud in solicitudes
    )
    assert "Evaluación observable" in str(solicitudes[0]["messages"])
    assert ficha in str(solicitudes[1]["messages"])
