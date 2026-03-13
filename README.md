# Práctica Detección de Productos Virales con Apache Spark

Máster en Big Data  
Asignatura: Computación en Sistemas Distribuidos  

Autor: Gianfranco Tomaino  
Profesor: Rafael Valenzuela  
Curso académico: 2025–2026

## Descripción

Este proyecto implementa un pipeline de procesamiento distribuido utilizando **Apache Spark** para detectar productos virales a partir de un gran volumen de eventos de compra en un entorno simulado de comercio electrónico.

Un producto se considera **viral** cuando el número de compras registradas en una hora es **más de tres veces superior** al número de compras registradas en la hora inmediatamente anterior.

El sistema analiza millones de eventos de compra y genera como resultado:

- el **Top 10 de categorías con mayor número de productos virales**
- el **detalle de todos los eventos virales detectados**

El pipeline se ejecuta sobre un **clúster Spark desplegado mediante Docker Compose**, compuesto por un nodo maestro y dos nodos trabajadores.

---

## Tecnologías utilizadas

- Apache Spark
- PySpark
- Docker
- Docker Compose
- Python 3

---

## Arquitectura del sistema

El sistema se ejecuta sobre un clúster Spark en modo **Standalone**.

            +-------------------+
            |   Spark Master    |
            |  (puerto 7077)    |
            +---------+---------+
                      |
      +---------------+---------------+
      |                               |
+-------------------+        +-------------------+
| Spark Worker 1    |        | Spark Worker 2    |
+-------------------+        +-------------------+


El pipeline de procesamiento realiza las siguientes etapas:

1. Lectura del dataset de compras
2. Conversión temporal y agregación por producto y hora
3. Cálculo del crecimiento entre horas consecutivas
4. Identificación de productos virales
5. Asociación con la categoría del producto
6. Cálculo del ranking de categorías
7. Persistencia de resultados

---

## Estructura del proyecto


productos_virales/
│
├── docker-compose.yml
│
├── app/
│ ├── generar_datasets.py
│ └── productos_virales.py
│
├── data/
│ ├── purchases.csv
│ └── products.csv
│
└── output/


### Directorios

| Directorio | Descripción                    |
|------------|--------------------------------|
| app        | Scripts Python del proyecto    |
| data       | Datasets de entrada            |
| output     | Resultados generados por Spark |

---

## Generación de datos

Los datasets utilizados en la práctica se generan de forma sintética mediante el script:
generar_datasets.py


Este script genera:

- **products.csv** → catálogo de productos (~2000 productos)
- **purchases.csv** → eventos de compra (~5 millones de registros)

El generador introduce picos de actividad para simular **productos virales**.

Para generar los datos:
docker exec spark-master python3 /app/generar_datasets.py


# Ejecución del pipeline

Una vez generado el dataset, el pipeline se ejecuta mediante:

docker exec spark-master /opt/spark/bin/spark-submit \
--master spark://spark-master:7077 \
/app/productos_virales.py

Durante la ejecución Spark:

1. carga los datasets
2. realiza agregaciones distribuidas
3. calcula el crecimiento temporal
4. detecta eventos virales
5. genera el ranking final de categorías

# Resultados

Los resultados se almacenan en el directorio:
/output

Se generan dos datasets:

Top 10 categorías virales
/output/top10_categorias

Ejemplo:

category,viral_products_count
toys,116
fashion,106
pet_supplies,106
automotive,104
health,102
office,97
groceries,95
home,94
electronics,93
beauty,93

Eventos virales detectados
/output/eventos_virales

Cada registro contiene:

product_id
hour
purchases_previous_hour
purchases_last_hour
growth_rate
category

# Monitorización

El estado del clúster puede monitorizarse mediante la interfaz web de Spark:
http://localhost:8080

Desde esta interfaz es posible visualizar:

nodos trabajadores
recursos disponibles
aplicaciones ejecutadas
duración de los jobs

# Objetivo académico

Esta práctica demuestra el uso de Apache Spark para:

1. procesar grandes volúmenes de datos
2. diseñar pipelines analíticos distribuidos
3. aplicar funciones de ventana sobre datos temporales
4. optimizar operaciones mediante broadcast joins


# NOTA
No se sube el fichero de los **5M de registros** al repo.
