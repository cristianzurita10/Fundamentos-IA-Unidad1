# Limpieza y unión de datos en Bash

Dos CSV sintéticos representan visitas y compras de clientes de una tienda ficticia. El objetivo es preparar una fila por cliente para estimar su gasto mensual a partir de las visitas y la antigüedad.

```bash
bash 02-limpieza-datos-bash/limpiar_y_unir.sh
```

El comando se ejecuta desde la raíz del repositorio y genera `resultados/regresion.csv` con **9 clientes**. Para usar archivos propios, pasa tres rutas en orden: clientes, compras y salida. El script admite los encabezados de los ejemplos y campos simples separados por comas. Para CSV con campos entrecomillados o saltos de línea internos se requiere un lector CSV completo.

1. `sed` quita el retorno de carro de archivos Windows y los espacios alrededor de cada línea. `grep` descarta las líneas vacías.
2. `awk` quita espacios alrededor de cada campo, valida los encabezados y convierte las claves a mayúsculas. Admite identificadores como `C-001`, enteros no negativos en visitas y antigüedad, y gastos no negativos con hasta dos decimales. Los nulos y valores fuera de formato quedan excluidos.
3. `awk` conserva el primer registro **válido** por cliente en cada archivo. Por ejemplo, el gasto faltante de `C-004` deja paso a su registro válido y el segundo registro válido de `C-002` queda fuera.
4. `sort` ordena ambas entradas por identificador con el mismo orden léxico. `join` conserva la intersección de clientes. El script agrega el encabezado y reemplaza la salida al completar el procesamiento.

| Columna | Papel en la regresión |
| --- | --- |
| `cliente_id` | Identificador para rastrear filas |
| `visitas_mes` | Variable explicativa, número de visitas |
| `antiguedad_meses` | Variable explicativa, meses como cliente |
| `gasto_mes_mxn` | Variable objetivo, gasto mensual en pesos mexicanos |

Prueba eliminando la compra de un cliente válido y comprueba cómo cambia la salida. En un estudio real, mide también cuántos clientes se pierden y si la exclusión de registros podría sesgar el análisis.
