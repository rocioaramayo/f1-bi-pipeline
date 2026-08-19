# Automated F1 Data & BI Pipeline

## Objetivo

Construir un pipeline automatizado de Business Intelligence que extraiga datos públicos de Fórmula 1, los transforme con Python y Pandas, los cargue incrementalmente a SQL Server y los deje listos para consumo analítico en Power BI.

## Stack

- Fuente de datos: `FastF1`
- ETL: Python, Requests, Pandas
- Persistencia: SQL Server
- Orquestación: Windows Task Scheduler o SQL Server Agent
- Visualización: Power BI

## Qué resuelve

- extracción automática de temporadas, carreras, pilotos, escuderías y resultados;
- limpieza y normalización tabular para análisis;
- upserts con tablas de staging para evitar duplicados;
- auditoría de corridas con marcas de tiempo y estado;
- vistas analíticas preparadas para Power BI;
- soporte para comparar resultados reales contra predicciones de ML;
- métricas de temporada derivadas desde resultados oficiales.

## Dashboard propuesto

- rendimiento por piloto;
- puntos por temporada;
- evolución por escudería;
- podios;
- comparaciones entre pilotos;
- real vs predicción.

## Valor para CV

Proyecto end-to-end de datos con extracción REST, transformación, modelado relacional, automatización operativa y analítica ejecutiva en Power BI.
