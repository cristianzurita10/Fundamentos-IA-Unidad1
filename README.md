# Fundamentos de Inteligencia Artificial · Unidad 1

Prácticas de **Introducción a la Inteligencia Artificial**. El recorrido empieza con el entorno y la preparación de datos, pasa por la historia, los agentes y la lógica proposicional, y termina con cuatro talleres de implementación.

## Índice

| Práctica | Qué se trabaja |
| --- | --- |
| [01 · Configuración del entorno](#01--configuración-del-entorno) | Importaciones, versiones, cálculo matricial y una gráfica de prueba |
| [02 · Limpieza de datos con Bash](#02--limpieza-de-datos-con-bash) | Limpieza y unión de dos CSV sintéticos para preparar una regresión |
| [03 · Historia de la IA](#03--historia-de-la-ia) | Línea de tiempo analítica en Markdown y LaTeX |
| [04 · Agentes inteligentes](#04--agentes-inteligentes) | Mapa conceptual Mermaid y casos de uso |
| [05 · Lógica proposicional](#05--lógica-proposicional) | Analizador, evaluación, tablas de verdad y equivalencias |
| [06 · Investigación con CrewAI](#06--investigación-con-crewai) | Investigador y redactor con Ollama o una demo reproducible |
| [07 · Talleres de IA](#07--talleres-de-ia) | Red XOR, similitud de textos, inferencia difusa y visión |

## Preparación

Ejecuta los comandos desde la raíz de este repositorio. Usa **Python 3.10 o posterior**. Para instalar CrewAI, usa **Python 3.10 a 3.13**. Los comandos de Windows suponen Python 3.12 para que el mismo entorno sirva para las siete prácticas.

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

En PowerShell puedes sustituir `python` en cada comando por `.\.venv\Scripts\python.exe`. Para la práctica 02, abre Git Bash o usa el comando de PowerShell indicado en esa sección.

**Linux y macOS (Bash)**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Las prácticas 02 y 03 requieren Bash con utilidades Unix y una distribución LaTeX, respectivamente. La práctica 06 en modo local requiere Ollama y su modelo. Los datos de las prácticas son sintéticos y los ejercicios generan sus resultados localmente.

## 01 · Configuración del entorno

```bash
python 01-configuracion-entorno/verificar_entorno.py
```

Imprime la versión de Python y de las cinco bibliotecas. Comprueba que el producto matricial sea `[[5, 11], [11, 25]]` y guarda `resultados/entorno.png`.

## 02 · Limpieza de datos con Bash

```bash
bash 02-limpieza-datos-bash/limpiar_y_unir.sh
```

En PowerShell con la ruta predeterminada de Git para Windows:

```powershell
& "$env:ProgramFiles\Git\bin\bash.exe" 02-limpieza-datos-bash/limpiar_y_unir.sh
```

El resultado es `resultados/regresion.csv`. Consulta el [pipeline y diccionario de variables](02-limpieza-datos-bash/README.md).

## 03 · Historia de la IA

Lee la [línea de tiempo en Markdown](03-historia-ia/historia_ia.md) o compila el documento LaTeX con Tectonic:

```bash
tectonic -X compile 03-historia-ia/historia_ia.tex
```

El PDF se genera en `03-historia-ia/historia_ia.pdf`. Si tienes TeX Live o MiKTeX, puedes ejecutar este comando dos veces para resolver las citas:

```bash
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=03-historia-ia 03-historia-ia/historia_ia.tex
```

## 04 · Agentes inteligentes

Abre el [mapa de agentes](04-agentes-inteligentes-mapa/agentes_inteligentes.md) en una vista Markdown compatible con Mermaid. Para consultar el código del diagrama en terminal:

```bash
cat 04-agentes-inteligentes-mapa/agentes_inteligentes.md
```

## 05 · Lógica proposicional

```bash
python 05-logica-proposicional/motor_logico.py '(p -> q) <-> (!p | q)'
python 05-logica-proposicional/motor_logico.py 'p & !p'
python 05-logica-proposicional/motor_logico.py '!(p & q)' --equivale '!p | !q'
python 05-logica-proposicional/motor_logico.py 'p -> q' --valores p=1 q=0
```

El orden de mayor a menor precedencia es negación (`!`, `¬`, `not`), conjunción (`&`, `∧`, `and`), disyunción (`|`, `∨`, `or`), implicación (`->`, `→`) y bicondicional (`<->`, `↔`). La implicación agrupa a la derecha. Puedes cambiar el orden con paréntesis y usar `0` o `1` como constantes. Si hay `n` variables distintas, la tabla tiene `2^n` filas.

## 06 · Investigación con CrewAI

**Demo local sin conexión.** El investigador entrega fichas estructuradas de un dosier fijo y el redactor simulado arma el informe. El tema cambia el título y la pregunta del taller se interpreta con ese dosier. La demo usa la biblioteca estándar de Python.

```bash
python 06-agentes-crewai/crew_investigacion.py --demo --tema "Evaluación de agentes en logística" --salida resultados/informe_demo.md
```

**Ollama.** Instala [Ollama](https://ollama.com/download) y ejecútalo. Si todavía no está sirviendo, inicia `ollama serve` en una terminal aparte. Descarga el modelo una vez y ejecuta la práctica:

```bash
python -m pip install -r 06-agentes-crewai/requirements.txt
ollama pull qwen2.5:1.5b
python 06-agentes-crewai/crew_investigacion.py --tema "Cómo evaluar un agente inteligente" --modelo qwen2.5:1.5b --salida resultados/informe_ollama.md
```

CrewAI ejecuta de forma secuencial al investigador y al redactor. El investigador recibe el dosier que viene en el proyecto y el redactor recibe las fichas como contexto de su tarea. El modelo usa el servidor local `http://127.0.0.1:11434` por defecto. `--url` permite indicar otra instancia de Ollama. Consulta la [configuración de CrewAI para servidores compatibles](https://docs.crewai.com/v1.15.48/en/learn/litellm-removal-guide#custom-openai-compatible-endpoints) y la [API local de Ollama](https://docs.ollama.com/api/openai-compatibility#local-server-usage).

## 07 · Talleres de IA

```bash
python 07-talleres-ia/01-red-neuronal/red_xor.py
python 07-talleres-ia/02-procesamiento-lenguaje/pln_tfidf.py
python 07-talleres-ia/03-logica-difusa/propina_mamdani.py --servicio 8 --comida 6.5
python 07-talleres-ia/04-vision-computadora/vision_convolucion.py
```

| Taller | Técnica | Archivo dentro de `resultados/` |
| --- | --- | --- |
| Red neuronal | Red 2–4–1 con retropropagación NumPy, entropía cruzada y frontera para XOR | `red_xor.png` |
| PLN | Tokenización Unicode, frecuencia relativa, IDF suavizada y similitud coseno | `pln_tfidf.png` |
| Lógica difusa | Membresías para servicio y comida, nueve reglas Mamdani, agregación por máximo y centroide | `propina_mamdani.png` |
| Visión | Convolución 2D, suavizado gaussiano y magnitud Sobel sobre una imagen sintética | `vision_convolucion.png` |

Los cuatro talleres aceptan `--salida ruta.png` para cambiar dónde guardan la gráfica. Puedes experimentar con la semilla de la red, las palabras del corpus, las calificaciones de la propina o los núcleos de convolución.

## Pruebas

```bash
python -m pytest -q
```

Las pruebas comprueban las interfaces de terminal y el contenido del CSV, los PNG, las tablas lógicas, las salidas numéricas de los talleres y la reproducibilidad de la demo. El caso de integración de CrewAI se activa al instalar su dependencia opcional y simula las respuestas HTTP de Ollama. Si Bash está en una ubicación distinta, puedes indicarla con la variable de entorno `BASH`.
