#!/usr/bin/env bash
set -Eeuo pipefail

NODE_ROLE="${NODE_ROLE:-}"
HADOOP_HOME="${HADOOP_HOME:-/opt/hadoop-3.2.1}"

PIDS=()

log() {
    printf '[AppMetrics Hadoop] %s\n' "$*"
}

shutdown() {
    log "Deteniendo procesos Hadoop..."
    for pid in "${PIDS[@]:-}"; do
        kill "$pid" 2>/dev/null || true
    done
    for pid in "${PIDS[@]:-}"; do
        wait "$pid" 2>/dev/null || true
    done
}

start_process() {
    log "Iniciando: $*"
    "$@" &
    PIDS+=("$!")
}

if [[ "$NODE_ROLE" != "master" && "$NODE_ROLE" != "worker" ]]; then
    log "ERROR: NODE_ROLE debe ser master o worker."
    exit 1
fi

if [[ ! -x "${HADOOP_HOME}/bin/hdfs" || ! -x "${HADOOP_HOME}/bin/yarn" ]]; then
    log "ERROR: no se encontraron los ejecutables Hadoop."
    exit 1
fi

command -v python3 >/dev/null 2>&1 || {
    log "ERROR: Python 3 no está disponible."
    exit 1
}

log "Rol: ${NODE_ROLE}"
hdfs version
python3 --version
java -version

trap shutdown EXIT
trap 'exit 0' TERM INT

if [[ "$NODE_ROLE" == "master" ]]; then

    NAME_DIR="/hadoop/dfs/name"

    # Inicializar NameNode solo si todavia no tiene VERSION!!!
    if [[ ! -f "${NAME_DIR}/current/VERSION" ]]; then
        log "Primera inicialización: formateando NameNode..."

        "${HADOOP_HOME}/bin/hdfs" namenode -format \
            -clusterId appmetrics -nonInteractive

        log "NameNode formateado correctamente."
    else
        log "Metadatos existentes: no se formateará el NameNode."
    fi

    start_process "${HADOOP_HOME}/bin/hdfs" namenode
    start_process "${HADOOP_HOME}/bin/yarn" resourcemanager

else

    start_process "${HADOOP_HOME}/bin/hdfs" datanode
    start_process "${HADOOP_HOME}/bin/yarn" nodemanager

fi

log "Servicios Hadoop iniciados."

STATUS=0
wait -n "${PIDS[@]}" || STATUS=$?

log "Un proceso Hadoop terminó. Código: ${STATUS}."
exit "$STATUS"
