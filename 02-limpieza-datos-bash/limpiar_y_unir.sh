#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C

if [[ ${1-} == --help || ${1-} == -h ]]; then
    echo "Uso: bash limpiar_y_unir.sh [clientes.csv compras.csv salida.csv]"
    exit 0
fi
if [[ $# -ne 0 && $# -ne 3 ]]; then
    echo "Indica las dos entradas y la salida, o ejecuta sin argumentos." >&2
    exit 2
fi

carpeta=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
clientes=${1:-"$carpeta/clientes.csv"}
compras=${2:-"$carpeta/compras.csv"}
salida=${3:-"$carpeta/../resultados/regresion.csv"}

for entrada in "$clientes" "$compras"; do
    if [[ ! -f $entrada || ! -r $entrada ]]; then
        echo "No se puede leer $entrada." >&2
        exit 1
    fi
    if [[ $salida -ef $entrada ]]; then
        echo "La salida debe ser un archivo distinto de las entradas." >&2
        exit 1
    fi
done
if [[ -d $salida ]]; then
    echo "La salida debe ser un archivo." >&2
    exit 1
fi

destino=$(dirname -- "$salida")
mkdir -p -- "$destino"
temporal=$(mktemp -d "$destino/.limpieza.XXXXXXXX")
trap 'rm -f -- "$temporal/clientes" "$temporal/compras" "$temporal/resultado"; rmdir -- "$temporal"' EXIT

limpiar() {
    local archivo=$1 encabezado=$2 columnas=$3
    sed -e 's/\r$//' -e 's/^[[:blank:]]*//' -e 's/[[:blank:]]*$//' < "$archivo" |
        # grep devuelve 1 cuando filtra todas las líneas.
        { grep -v '^$' || [[ $? -eq 1 ]]; } |
        awk -F ',' -v OFS=',' -v columnas="$columnas" -v encabezado="$encabezado" '
            {
                for (i = 1; i <= NF; i++) {
                    gsub(/^[[:blank:]]+|[[:blank:]]+$/, "", $i)
                }
            }
            NR == 1 {
                if ($0 != encabezado) {
                    print "Encabezado inesperado: " $0 > "/dev/stderr"
                    exit 2
                }
                next
            }
            NF == columnas {
                id = toupper($1)
                if (id !~ /^C-[0-9][0-9][0-9]$/ || vistos[id]) next
                if (columnas == 3 && $2 ~ /^[0-9]+$/ && $3 ~ /^[0-9]+$/) {
                    print id, $2, $3
                    vistos[id] = 1
                }
                if (columnas == 2 && $2 ~ /^[0-9]+([.][0-9][0-9]?)?$/) {
                    print id, $2
                    vistos[id] = 1
                }
            }
            END {
                if (NR == 0) {
                    print "La entrada está vacía." > "/dev/stderr"
                    exit 2
                }
            }
        ' | sort -t ',' -k 1,1
}

limpiar "$clientes" 'cliente_id,visitas_mes,antiguedad_meses' 3 > "$temporal/clientes"
limpiar "$compras" 'cliente_id,gasto_mes_mxn' 2 > "$temporal/compras"
{
    echo 'cliente_id,visitas_mes,antiguedad_meses,gasto_mes_mxn'
    join -t ',' "$temporal/clientes" "$temporal/compras"
} > "$temporal/resultado"

mv -f -- "$temporal/resultado" "$salida"
echo "CSV guardado en $salida"
