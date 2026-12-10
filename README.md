# Laboratorio de Procesamiento Distribuido con Apache Hadoop

Laboratorio de implementación, despliegue y utilización de un clúster Apache Hadoop para el procesamiento distribuido de datos mediante HDFS, YARN y Hadoop Streaming con Python.

![Apache Hadoop](https://img.shields.io/badge/Apache%20Hadoop-3.2.1-yellow)
![Docker](https://img.shields.io/badge/Docker-Compose-blue)
![Python](https://img.shields.io/badge/Python-3.9-blue)
![Power BI](https://img.shields.io/badge/Power%20BI-Analytics-yellow)

## Tecnologías utilizadas

<p>
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/docker/docker-original.svg" width="42" alt="Docker"/>
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/python/python-original.svg" width="42" alt="Python"/>
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/linux/linux-original.svg" width="42" alt="Linux"/>
  <img src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/powershell/powershell-original.svg" width="42" alt="PowerShell"/>
</p>

## 1. Descripción del laboratorio

Este laboratorio implementara un clúster distribuido de Apache Hadoop mediante Docker Compose. Su finalidad es desplegar y utilizar una infraestructura de procesamiento distribuido que permita almacenar, distribuir y analizar grandes volúmenes de registros de telemetría.

El escenario simula el análisis de telemetría de una aplicación de comercio electrónico (*e-commerce*). Los registros representan la actividad de los usuarios dentro de la aplicación, incluyendo eventos, dispositivos utilizados, tiempos de respuesta, sesiones y transacciones de compra.

La infraestructura utiliza HDFS para el almacenamiento distribuido, YARN para la administración de recursos y Hadoop Streaming para ejecutar trabajos MapReduce desarrollados en Python.

El laboratorio contempla cuatro análisis:

1. Tiempo promedio de respuesta según dispositivo.
2. Actividad según rango de edad.
3. Gasto en compras según perfil del usuario.
4. Frecuencia de eventos registrados.

Los resultados obtenidos mediante Hadoop se exportan posteriormente para su consulta y visualización en Power BI.

## 2. Arquitectura del clúster

El clúster está compuesto por cuatro contenedores:

| Contenedor | Servicios |
|---|---|
| Master | NameNode y ResourceManager |
| Worker 1 | DataNode y NodeManager |
| Worker 2 | DataNode y NodeManager |
| Worker 3 | DataNode y NodeManager |

**Componentes principales:**

- **HDFS:** sistema de archivos distribuido para almacenar los datos.
- **YARN:** administra los recursos y la ejecución de las aplicaciones.
- **MapReduce:** modelo de procesamiento distribuido.
- **Hadoop Streaming:** permite ejecutar los programas Mapper y Reducer desarrollados en Python.
- **Docker Compose:** administra el despliegue de los contenedores.

### Interfaces web

| Servicio | Dirección |
|---|---|
| HDFS NameNode | http://localhost:9870 |
| YARN ResourceManager | http://localhost:8088 |

## 3. Estructura del proyecto

```text
Laboratorio-Procesamiento-Distribuido-Apache-Hadoop/
│
├── .gitignore
├── .gitattributes
├── README.md
├── docker-compose.yml
├── analysis_hadoop.pbix
│
├── docker/
│   └── hadoop/
│       ├── Dockerfile
│       └── start-services.sh
│
├── data/
│   ├── sample_data.txt
│   ├── app_telemetry.txt
│   └── generator/
│       └── data_generator.py
│
├── results/
│   ├── response_time_by_device.txt
│   ├── activity_by_age.txt
│   ├── purchase_by_profile.txt
│   └── event_frequency.txt
│
└── scripts/
    ├── mapper.py
    ├── reducer.py
    ├── export_results.ps1
    │
    └── jobs/
        ├── 01_response_time_by_device.ps1
        ├── 02_activity_by_age.ps1
        ├── 03_purchase_by_profile.ps1
        └── 04_event_frequency.ps1
```

## 4. Requisitos previos

El entorno de ejecución del laboratorio contempla:

- **Sistema operativo:** Windows 10.
- Docker Desktop instalado y en ejecución.
- Docker Compose disponible.
- Python instalado para generar el conjunto de datos.
- PowerShell para ejecutar los scripts de automatización.
- Power BI Desktop para importar y visualizar los resultados.

## 5. Preparación de los datos

### 5.1. Generación del conjunto de datos

El laboratorio incluye un generador de datos desarrollado en Python.

Ubicación:

```text
data/generator/data_generator.py
```

Desde la raíz del proyecto, ejecutar:

```powershell
python .\data\generator\data_generator.py
```

El generador crea el archivo de datos dentro del mismo directorio donde se encuentra el script.

Una vez finalizada la generación:

1. Ingresar a `data/generator/`.
2. Identificar el archivo generado.
3. Moverlo manualmente al directorio `data/`.
4. Renombrarlo como `app_telemetry.txt`.

La estructura final esperada es:

```text
data/
├── app_telemetry.txt
├── sample_data.txt
└── generator/
    └── data_generator.py
```

`sample_data.txt` contiene un conjunto reducido de registros para realizar pruebas. `app_telemetry.txt` corresponde al conjunto de datos completo utilizado para el procesamiento.

## 6. Construcción y despliegue del clúster

### 6.1. Construcción de la imagen Docker

Desde la raíz del proyecto, ejecutar:

```powershell
docker compose build
```

Este comando construye la imagen personalizada utilizando el Dockerfile ubicado en:

```text
docker/hadoop/Dockerfile
```

La construcción prepara el entorno de ejecución del clúster, incluyendo los componentes necesarios para ejecutar Hadoop y Python.

### 6.2. Inicio del clúster

Una vez finalizada la construcción, ejecutar:

```powershell
docker compose up -d
```

Este comando inicia los cuatro contenedores en segundo plano.

### 6.3. Verificar los contenedores

```powershell
docker compose ps
```

Los cuatro servicios deben aparecer en estado activo.

Para consultar los registros:

```powershell
docker compose logs
```

Para consultar únicamente los registros del nodo principal:

```powershell
docker compose logs master
```

### 6.4. Acceder a las interfaces

Abrir las siguientes direcciones desde el navegador:

- HDFS: http://localhost:9870
- YARN: http://localhost:8088

## 7. Incorporación de los scripts Mapper y Reducer

Los programas Mapper y Reducer se transfieren manualmente y de manera individual desde el equipo local hacia el contenedor Master.

Los archivos originales se encuentran en:

```text
scripts/
├── mapper.py
└── reducer.py
```

El directorio de destino dentro del contenedor es:

```text
/opt/appmetrics/scripts/
```

### 7.1. Crear el directorio de destino

Antes de transferir los archivos, es necesario crear el directorio dentro del contenedor Master.

Ejecutar desde la raíz del proyecto:

```powershell
docker compose exec master mkdir -p /opt/appmetrics/scripts/
```

El parámetro `-p` permite crear el directorio si todavía no existe, sin generar un error si ya está creado.

### 7.2. Copiar el Mapper

Transferir individualmente el archivo `mapper.py`:

```powershell
docker compose cp .\scripts\mapper.py master:/opt/appmetrics/scripts/mapper.py
```

### 7.3. Copiar el Reducer

Transferir individualmente el archivo `reducer.py`:

```powershell
docker compose cp .\scripts\reducer.py master:/opt/appmetrics/scripts/reducer.py
```

### 7.4. Verificar los archivos transferidos

Ejecutar:

```powershell
docker compose exec master ls /opt/appmetrics/scripts/
```

El resultado esperado es:

```text
mapper.py
reducer.py
```

Ambos archivos deben estar presentes antes de ejecutar los trabajos MapReduce.

**Importante:** si se modifican los scripts Python en el equipo local, se deben copiar nuevamente al contenedor Master para actualizar las versiones utilizadas por los trabajos.

## 8. Preparación de HDFS

### 8.1. Crear los directorios de trabajo

Crear el directorio de entrada:

```powershell
docker compose exec master hdfs dfs -mkdir -p /appmetrics/input
```

Crear el directorio de salida:

```powershell
docker compose exec master hdfs dfs -mkdir -p /appmetrics/output
```

### 8.2. Cargar el conjunto de datos de prueba

Para cargar el archivo reducido:

```powershell
docker compose exec master hdfs dfs -put -f /opt/appmetrics/data/sample_data.txt /appmetrics/input/sample_data.txt
```

### 8.3. Verificar la carga

Consultar los archivos almacenados:

```powershell
docker compose exec master hdfs dfs -ls /appmetrics/input
```

Consultar el tamaño:

```powershell
docker compose exec master hdfs dfs -du -h /appmetrics/input
```

Consultar algunos registros:

```powershell
docker compose exec master hdfs dfs -cat /appmetrics/input/sample_data.txt | head
```

### 8.4. Cargar el conjunto de datos completo

Una vez realizadas las pruebas con el conjunto reducido, cargar el archivo completo:

```powershell
docker compose exec master hdfs dfs -put -f /opt/appmetrics/data/app_telemetry.txt /appmetrics/input/sample_data.txt
```

El archivo completo reemplaza el archivo de prueba en la ruta de entrada de HDFS. Se conserva el nombre de destino porque los trabajos MapReduce utilizan esa ruta.

Verificar la carga:

```powershell
docker compose exec master hdfs dfs -ls -h /appmetrics/input
```

```powershell
docker compose exec master hdfs dfs -du -h /appmetrics/input/sample_data.txt
```

## 9. Procesamiento distribuido con Hadoop Streaming

El laboratorio utiliza dos scripts Python compartidos:

| Archivo | Función |
|---|---|
| `mapper.py` | Procesa los registros de entrada y genera pares clave-valor. |
| `reducer.py` | Agrupa y consolida los valores para producir los resultados de cada análisis. |

Los scripts reciben el tipo de procesamiento correspondiente mediante los argumentos utilizados por cada trabajo.

Hadoop Streaming permite ejecutar estos programas como parte del procesamiento distribuido del clúster.

### 9.1. Trabajos disponibles

**Trabajo 1: Tiempo promedio de respuesta por dispositivo**

Archivo:

```text
scripts/jobs/01_response_time_by_device.ps1
```

Calcula el tiempo promedio de respuesta y la cantidad de eventos registrados para cada dispositivo.

**Trabajo 2: Actividad según rango de edad**

Archivo:

```text
scripts/jobs/02_activity_by_age.ps1
```

Agrupa y cuenta los eventos según los rangos de edad definidos.

**Trabajo 3: Gasto en compras según perfil**

Archivo:

```text
scripts/jobs/03_purchase_by_profile.ps1
```

Agrupa las compras por rango de edad, país y dispositivo. Calcula el gasto total, la cantidad de compras y el ticket promedio.

**Trabajo 4: Frecuencia de eventos**

Archivo:

```text
scripts/jobs/04_event_frequency.ps1
```

Cuenta la frecuencia de cada tipo de evento registrado.

### 9.2. Ejecutar los trabajos

Los trabajos se ejecutan individualmente desde la raíz del proyecto.

**1. Tiempo de respuesta por dispositivo**

```powershell
.\scripts\jobs\01_response_time_by_device.ps1
```

**2. Actividad por rango de edad**

```powershell
.\scripts\jobs\02_activity_by_age.ps1
```

**3. Compras según perfil**

```powershell
.\scripts\jobs\03_purchase_by_profile.ps1
```

**4. Frecuencia de eventos**

```powershell
.\scripts\jobs\04_event_frequency.ps1
```

Cada trabajo genera su propio directorio de resultados dentro de HDFS.

### 9.3. Directorios de salida en HDFS

| Análisis | Directorio |
|---|---|
| Tiempo de respuesta por dispositivo | `/appmetrics/output/response_time_by_device` |
| Actividad por edad | `/appmetrics/output/activity_by_age` |
| Compras por perfil | `/appmetrics/output/purchase_by_profile` |
| Frecuencia de eventos | `/appmetrics/output/event_frequency` |

### 9.4. Reejecutar un trabajo

Hadoop no permite generar una salida en un directorio que ya existe. Por ello, antes de repetir un trabajo, se debe eliminar únicamente su directorio de salida anterior.

Ejemplo:

```powershell
docker compose exec master hdfs dfs -rm -r /appmetrics/output/response_time_by_device
```

Después de eliminarlo, se puede ejecutar nuevamente el script correspondiente.

Repetir el procedimiento con el directorio de salida del trabajo que se desea volver a procesar.

## 10. Exportación de resultados

Una vez finalizados los cuatro trabajos, los resultados se encuentran almacenados en HDFS.

El laboratorio incluye el siguiente script:

```text
scripts/export_results.ps1
```

Este script consulta los resultados de HDFS y los exporta al directorio local `results/`.

Ejecutar desde la raíz:

```powershell
.\scripts\export_results.ps1
```

### 10.1. Archivos exportados

Al finalizar, se deben encontrar los siguientes archivos:

```text
results/
├── response_time_by_device.txt
├── activity_by_age.txt
├── purchase_by_profile.txt
└── event_frequency.txt
```

Estos archivos contienen los resultados consolidados de cada trabajo MapReduce.

## 11. Importación de resultados en Power BI

El laboratorio incluye el archivo:

```text
analysis_hadoop.pbix
```

Para importar los resultados en Power BI Desktop:

1. Abrir Power BI Desktop.
2. Seleccionar **Obtener datos**.
3. Elegir la opción **Texto/CSV**.
4. Buscar el archivo correspondiente dentro del directorio `results/`.
5. Revisar la vista previa y seleccionar **Transformar datos** si se requiere ajustar columnas o tipos de datos.
6. Seleccionar **Cargar** para incorporar los datos al modelo.
7. Repetir el procedimiento con los demás archivos de resultados.

Se recomienda revisar cada conjunto de datos y seleccionar las visualizaciones más compatibles con sus dimensiones y medidas. La elección de gráficos queda a criterio del usuario, según el análisis que desee realizar.

Los archivos pueden importarse de manera independiente, sin que sea obligatorio utilizar un tipo de gráfico específico.

## 12. Administración del clúster

### Consultar el estado de los contenedores

```powershell
docker compose ps
```

### Consultar los registros

```powershell
docker compose logs
```

### Detener el clúster

```powershell
docker compose stop
```

### Iniciar nuevamente los contenedores

```powershell
docker compose start
```

### Detener y eliminar los contenedores

```powershell
docker compose down
```

Los volúmenes persistentes de HDFS se conservan al utilizar `docker compose down`. No utilizar `docker compose down -v` salvo que se desee eliminar también los datos persistentes del clúster.

## 13. Consideraciones

- Ejecutar los comandos de Docker desde la raíz del proyecto.
- Construir la imagen con `docker compose build` antes del despliegue inicial o cuando se modifiquen componentes de la imagen.
- Iniciar los contenedores con `docker compose up -d`.
- Crear `/opt/appmetrics/scripts/` dentro del contenedor Master antes de transferir los programas Python.
- Copiar individualmente `mapper.py` y `reducer.py` al contenedor Master.
- Verificar la presencia de ambos scripts en `/opt/appmetrics/scripts/`.
- Si se modifican los scripts Python, volver a copiarlos al contenedor.
- Verificar que el clúster esté activo antes de ejecutar los trabajos.
- Cargar el conjunto de datos en HDFS antes de ejecutar los trabajos MapReduce.
- Eliminar el directorio de salida correspondiente antes de repetir un trabajo.
- Exportar los resultados después de completar los cuatro trabajos.
- Los datos procesados pueden visualizarse posteriormente en Power BI.

## 14. Finalidad del laboratorio

Este laboratorio permite implementar y utilizar un entorno de procesamiento distribuido basado en Apache Hadoop, integrando almacenamiento HDFS, administración de recursos mediante YARN y ejecución de procesos MapReduce con Python.

A través de la simulación de telemetría de una aplicación de comercio electrónico, se demuestra cómo distribuir el procesamiento de grandes volúmenes de registros entre distintos nodos de un clúster y obtener resultados que pueden utilizarse posteriormente para el análisis de datos.

El resultado es una infraestructura reproducible mediante Docker Compose, orientada al aprendizaje práctico del despliegue, administración y utilización de un clúster Apache Hadoop.