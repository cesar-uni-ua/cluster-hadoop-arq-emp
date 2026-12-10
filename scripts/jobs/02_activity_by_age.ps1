$ErrorActionPreference = "Stop"

# ============================================
# APPMETRICS - ANALISIS 02
# Actividad por rango de edad
# ============================================
Write-Host ""
Write-Host "============================================"
Write-Host " APPMETRICS - ANALISIS 02"
Write-Host " ACTIVITY BY AGE"
Write-Host "============================================"

# Configuracion
$bashScript = @'
#!/usr/bin/env bash
set -Eeuo pipefail

HADOOP_HOME="/opt/hadoop-3.2.1"
STREAMING_JAR="${HADOOP_HOME}/share/hadoop/tools/lib/hadoop-streaming-3.2.1.jar"

INPUT_PATH="/appmetrics/input/sample_data.txt"
OUTPUT_PATH="/appmetrics/output/activity_by_age"

MAPPER_PATH="/opt/appmetrics/scripts/mapper.py"
REDUCER_PATH="/opt/appmetrics/scripts/reducer.py"

PYTHON="/opt/conda/bin/python3"

echo "[INFO] Verificando requisitos..."

# Verificar Hadoop Streaming
if [[ ! -f "$STREAMING_JAR" ]]; then
    echo "[ERROR] No se encuentra Hadoop Streaming."
    exit 1
fi

# Verificar Python
if [[ ! -x "$PYTHON" ]]; then
    echo "[ERROR] No se encuentra Python: $PYTHON"
    exit 1
fi

# Verificar archivos de codigo
if [[ ! -f "$MAPPER_PATH" || ! -f "$REDUCER_PATH" ]]; then
    echo "[ERROR] No se encuentran mapper.py o reducer.py."
    exit 1
fi

# Verificar archivo de entrada en HDFS
if ! "${HADOOP_HOME}/bin/hdfs" dfs -test -e "$INPUT_PATH"; then
    echo "[ERROR] No existe el archivo de entrada: $INPUT_PATH"
    exit 1
fi

# Evitar sobrescribir resultados anteriores
if "${HADOOP_HOME}/bin/hdfs" dfs -test -e "$OUTPUT_PATH"; then
    echo "[ERROR] El directorio de salida ya existe:"
    echo "$OUTPUT_PATH"
    echo "[INFO] Elimina el resultado anterior si deseas repetir el analisis."
    exit 1
fi

echo "[INFO] Todos los requisitos estan disponibles."
echo "[INFO] Ejecutando trabajo MapReduce..."

"${HADOOP_HOME}/bin/hadoop" jar "$STREAMING_JAR" \
    -D mapreduce.job.name="AppMetrics - Activity By Age" \
    -D mapreduce.job.reduces=3 \
    -files "$MAPPER_PATH","$REDUCER_PATH" \
    -mapper "$PYTHON mapper.py activity_by_age" \
    -reducer "$PYTHON reducer.py activity_by_age" \
    -input "$INPUT_PATH" \
    -output "$OUTPUT_PATH"

echo ""
echo "[INFO] Trabajo MapReduce completado."
echo "[INFO] Resultados obtenidos:"
echo ""

"${HADOOP_HOME}/bin/hdfs" dfs -cat "${OUTPUT_PATH}/part-*"

echo ""
echo "[INFO] Ubicacion de los resultados:"
echo "$OUTPUT_PATH"

'@

# Eliminar caracteres CR antes de enviar el script a Bash
$bashScript = $bashScript -replace "`r", ""

Write-Host "[INFO] Enviando trabajo al contenedor Master..."

# Ejecutar Bash dentro del contenedor Master
$bashScript | docker compose exec -T master bash -c 'tr -d "\r" | bash'

if ($LASTEXITCODE -ne 0) {
    throw "El analisis 02 termino con errores."
}

Write-Host ""
Write-Host "============================================"
Write-Host " ANALISIS 02 COMPLETADO CORRECTAMENTE"
Write-Host "============================================"

