# Automated F1 Data & BI Pipeline

Pipeline automatizado para extraer datos de Fórmula 1 con `FastF1`, transformarlos con Pandas, cargarlos incrementalmente a SQL Server y dejarlos listos para consumir desde Power BI.

## Arquitectura

`FastF1 -> Python -> Pandas -> SQL Server -> Power BI`

El proyecto carga:

- temporadas y carreras;
- pilotos y escuderías;
- resultados por carrera;
- métricas de temporada derivadas desde resultados oficiales;
- predicciones de ML versus resultado real.

## Estructura

```text
.
├── pyproject.toml
├── README.md
├── sql
│   ├── 01_schema.sql
│   └── 02_power_bi_views.sql
├── src
│   └── f1_bi_pipeline
│       ├── __init__.py
│       ├── api.py
│       ├── cli.py
│       ├── config.py
│       ├── db.py
│       ├── pipeline.py
│       └── transforms.py
└── outputs
    └── cv_blurb.md
```

## Requisitos

1. Python 3.11 o superior.
2. SQL Server accesible desde la máquina.
3. Driver `ODBC Driver 18 for SQL Server`.

## Instalación

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
Copy-Item .env.example .env
```

## Preparar SQL Server

Ejecutar los scripts:

1. `sql/01_schema.sql`
2. `sql/02_power_bi_views.sql`

## Ejecutar el pipeline

```powershell
python -m f1_bi_pipeline.cli --mode init
python -m f1_bi_pipeline.cli --mode incremental
```

Opciones útiles:

```powershell
python -m f1_bi_pipeline.cli --mode backfill --start-season 2021 --end-season 2024
python -m f1_bi_pipeline.cli --mode incremental --include-predictions
```

## Automatización

### Windows Task Scheduler

Programar una tarea diaria o cada 6 horas:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1
```

### SQL Server Agent

También puede correrse desde un Job de SQL Server Agent si preferís centralizar la operación en el servidor.

## Modelo Power BI sugerido

Consumir las vistas:

- `bi.vw_driver_performance`
- `bi.vw_season_points`
- `bi.vw_constructor_trend`
- `bi.vw_podiums`
- `bi.vw_prediction_accuracy`

Visuales recomendados:

- rendimiento por piloto;
- puntos por temporada;
- evolución por escudería;
- podios;
- comparaciones entre pilotos;
- resultado real vs predicción.

## Predicciones

La tabla `ml.race_predictions` está separada del ETL principal. El pipeline puede anexar predicciones si ya tenés un modelo que exporte resultados a SQL Server o un CSV intermedio.

## Fuente de datos

La fuente principal es `FastF1`.

- Documentación: <https://theoehrly-fast-f1.mintlify.app/>
- Repositorio: <https://github.com/theOehrly/Fast-F1>

Nota: `FastF1` expone datos de sesiones y resultados en una interfaz Python. En este pipeline, los standings de temporada se derivan a partir de los resultados cargados.
