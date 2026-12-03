# Agentes inteligentes

Un agente percibe un entorno mediante sensores o entradas, decide una acción y actúa. La medida de desempeño permite evaluar el resultado en el entorno.

```mermaid
flowchart TD
    E["Entorno"] -->|"percepciones"| A["Agente inteligente"]
    A -->|"acciones"| E
    A --> R["Reactivo simple"]
    A --> M["Basado en modelos"]
    A --> O["Basado en objetivos"]
    A --> U["Basado en utilidad"]
    A --> L["Con aprendizaje"]
    R --> R1["Aplica una regla a la percepción actual"]
    M --> M1["Actualiza un estado interno del entorno"]
    O --> O1["Busca acciones que alcancen una meta"]
    U --> U1["Compara consecuencias con una medida de utilidad"]
    L --> L1["Mejora su comportamiento a partir de la experiencia"]
    L1 -.->|"puede ajustar"| M1
    L1 -.->|"puede ajustar"| U1
```

## Casos de uso

| Tipo | Entorno | Percepción y decisión | Criterio de desempeño |
| --- | --- | --- | --- |
| Reactivo simple | Salud, operación de consultorios | Al detectar un dispensador casi vacío, envía una alerta al personal de reposición. | Tiempo entre alerta y reposición. |
| Basado en modelos | Logística, almacén | Actualiza la ocupación de pasillos con lecturas recientes y conserva el último estado conocido mientras un sensor está ocluido. | Concordancia del estado estimado con inventarios de ocupación. |
| Basado en objetivos | Transporte público | Busca una secuencia de rutas accesibles para llegar a una parada antes de una hora límite. | Proporción de itinerarios que satisfacen las restricciones. |
| Basado en utilidad | Logística, reparto | Entre rutas factibles, compara retraso esperado, distancia y número de transbordos según sus costos. | Costo promedio y proporción de entregas puntuales. |
| Con aprendizaje | Salud, agenda de consultas | Ajusta sus predicciones de ausencias con resultados históricos y ayuda al personal a programar recordatorios. | Error de predicción y diferencias de error entre grupos. |

Un planificador puede usar un modelo interno para anticipar efectos, buscar una secuencia que cumpla una meta y comparar alternativas mediante una función de utilidad. El aprendizaje puede actualizar cualquiera de esos componentes con observaciones nuevas.

**Ejercicio.** Especifica las entradas, las acciones y la medida de desempeño para un agente que reprograma entregas tras el cierre de una calle. Describe qué información tendría que conservar entre decisiones.
