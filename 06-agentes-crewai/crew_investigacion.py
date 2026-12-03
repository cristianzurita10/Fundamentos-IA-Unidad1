"""Produce un informe con un investigador y un redactor, en modo demo u Ollama."""

import argparse
from dataclasses import dataclass
import os
from pathlib import Path
import re
from urllib.parse import urlsplit


MODELO = "qwen2.5:1.5b"
URL = "http://127.0.0.1:11434"
TEMA = "Cómo evaluar un agente inteligente"
PREGUNTA_TALLER = "¿Qué tarea, casos de prueba y medida de desempeño usarías para este tema?"


@dataclass(frozen=True)
class Nota:
    hallazgo: str
    limite: str
    fuente: str
    url: str


DOSIER = (
    Nota(
        "Una conversación ofrece una prueba observable del comportamiento.",
        "La fluidez conversacional cubre solo una parte de las capacidades posibles.",
        "Turing, Computing Machinery and Intelligence (1950)",
        "https://doi.org/10.1093/mind/LIX.236.433",
    ),
    Nota(
        "Un modelo fundacional puede adaptarse a varias tareas a partir de un mismo entrenamiento.",
        "Un error del modelo puede propagarse a las aplicaciones que lo reutilizan.",
        "Bommasani et al., On the Opportunities and Risks of Foundation Models (2021)",
        "https://arxiv.org/abs/2108.07258",
    ),
)


def investigar_demo() -> tuple[Nota, ...]:
    """Simula la entrega estructurada del investigador con un dosier fijo."""
    return DOSIER


def referencias_markdown(notas: tuple[Nota, ...]) -> str:
    return "\n".join(
        f"{i}. [{nota.fuente}]({nota.url})" for i, nota in enumerate(notas, 1)
    )


def redactar_demo(tema: str, notas: tuple[Nota, ...]) -> str:
    hallazgos = "\n".join(
        f"- {nota.hallazgo} [{i}] {nota.limite}" for i, nota in enumerate(notas, 1)
    )
    return (
        f"# {tema}\n\n"
        "Modo demo. Simulación con un dosier fijo sobre evaluación de IA.\n\n"
        f"## Hallazgos\n\n{hallazgos}\n\n"
        "## Pregunta para el taller\n\n"
        f"{PREGUNTA_TALLER}\n\n"
        f"## Fuentes\n\n{referencias_markdown(notas)}\n"
    )


def endpoint_ollama(url: str) -> str:
    url = url.strip().rstrip("/")
    if "://" not in url:
        url = f"http://{url}"
    partes = urlsplit(url)
    if (
        partes.scheme not in ("http", "https")
        or not partes.hostname
        or partes.query
        or partes.fragment
        or partes.username is not None
    ):
        raise ValueError("Usa una URL HTTP de Ollama, por ejemplo http://127.0.0.1:11434.")
    return url if url.endswith("/v1") else f"{url}/v1"


def ejecutar_ollama(tema: str, modelo: str, url: str) -> str:
    endpoint = endpoint_ollama(url)
    # Debe hacerse antes de importar CrewAI, que inicializa su instrumentación.
    os.environ["OTEL_SDK_DISABLED"] = "true"
    os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
    try:
        from crewai import Agent, Crew, LLM, Process, Task
    except ImportError as error:
        raise RuntimeError("Instala las dependencias de 06-agentes-crewai/requirements.txt.") from error

    llm = LLM(
        model=modelo,
        custom_openai=True,
        base_url=endpoint,
        api_key="ollama",
        context_window_size=4096,
        temperature=0.1,
        max_tokens=320,
        timeout=180,
    )
    investigador = Agent(
        role="Investigador",
        goal="Extraer evidencia relevante y reconocer los límites de cada hallazgo",
        backstory="Preparas fichas de lectura para la materia Fundamentos de Inteligencia Artificial.",
        llm=llm,
        allow_delegation=False,
        max_iter=2,
    )
    redactor = Agent(
        role="Redactor",
        goal="Convertir fichas con evidencia en un informe introductorio en español",
        backstory="Redactas material docente y compruebas que las afirmaciones correspondan a las fuentes.",
        llm=llm,
        allow_delegation=False,
        max_iter=2,
    )
    dosier = "\n".join(
        f"[{i}] {nota.fuente} ({nota.url}). {nota.hallazgo} {nota.limite}"
        for i, nota in enumerate(DOSIER, 1)
    )
    investigar = Task(
        agent=investigador,
        description=(
            "Estudia el tema «{tema}» con el dosier incluido abajo. "
            "Entrega directamente hasta dos fichas breves con hallazgo, fuente y límite. "
            "Usa únicamente las fuentes del dosier. Responde en menos de 100 palabras "
            "y comienza la respuesta con «Final Answer:».\n\n" + dosier
        ),
        expected_output="Fichas en español con hallazgo, límite y referencias numeradas.",
    )
    redactar = Task(
        agent=redactor,
        description=(
            "Redacta en español un informe de hasta 70 palabras sobre «{tema}» "
            "a partir de las fichas. Comienza con «Final Answer:» y luego escribe un "
            "título y dos viñetas de una oración. Explica un límite y usa [1] y [2] para "
            "citar el dosier. El programa añade la pregunta del taller y los enlaces."
        ),
        expected_output="Título y dos viñetas breves con citas numéricas, en Markdown.",
        context=[investigar],
    )
    crew = Crew(
        agents=[investigador, redactor],
        tasks=[investigar, redactar],
        process=Process.sequential,
        memory=False,
        tracing=False,
    )
    resultado = crew.kickoff(inputs={"tema": tema}).raw.strip()
    # Si el límite de tokens corta una oración, conserva el texto hasta el último cierre.
    cierres = list(re.finditer(r"""[.!?](?:["»”\]\)]|\*{1,2})*(?=\s|$)""", resultado))
    if cierres:
        resultado = resultado[:cierres[-1].end()]
    return (
        f"{resultado}\n\n## Pregunta para el taller\n\n{PREGUNTA_TALLER}\n\n"
        f"## Fuentes\n\n{referencias_markdown(DOSIER)}\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="ejecuta la simulación sin red")
    parser.add_argument("--tema", default=TEMA, help="título o tema del informe")
    parser.add_argument("--modelo", default=os.getenv("OLLAMA_MODEL", MODELO))
    parser.add_argument("--url", default=os.getenv("OLLAMA_HOST", URL), help="URL base de Ollama")
    parser.add_argument("--salida", type=Path, help="archivo Markdown opcional")
    args = parser.parse_args()
    if not args.tema.strip():
        parser.error("El tema debe contener texto.")
    if args.demo:
        informe = redactar_demo(args.tema, investigar_demo())
    else:
        try:
            informe = ejecutar_ollama(args.tema, args.modelo, args.url)
        except Exception as error:
            parser.exit(1, f"Error de CrewAI/Ollama: {error}\nComprueba la URL, el servidor y el modelo instalado.\n")
    if args.salida:
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        args.salida.write_text(informe.rstrip() + "\n", encoding="utf-8")
    print(informe.rstrip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
