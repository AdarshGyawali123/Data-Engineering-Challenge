# Data Engineering Challenge

A hands-on repository where I build practical data engineering projects from scratch.

The goal is to strengthen my understanding of data extraction, transformation, object storage, relational databases, orchestration, validation, Docker, and production-style pipeline design.

---

# Day 1 — Zillow ZHVI ETL Pipeline

Built an end-to-end ETL pipeline using Zillow Home Value Index data.

## Pipeline Architecture

```text
Zillow CSV API
      ↓
Python Extraction
      ↓
MinIO Bronze Layer
      ↓
Data Transformation and Validation
      ↓
MinIO Silver Layer — Parquet
      ↓
PostgreSQL Staging Table
      ↓
Validation
      ↓
PostgreSQL Final Table
```

## Technologies Used

- Python
- Pandas
- PostgreSQL
- MinIO
- Apache Airflow
- Docker
- Docker Compose
- SQLAlchemy
- Boto3
- PyArrow
- Psycopg

## Airflow Workflow

```text
extraction
    ↓
transform
    ↓
create_silver
    ↓
load_postgres
```

Airflow is used only for orchestration.

Large datasets are not passed between Airflow tasks using XCom. Each task reads its input from MinIO and writes its output back to MinIO or PostgreSQL.

## Project Structure

```text
Data Engineering Challenge/
├── README.md
├── .gitignore
│
└── Day 1/
    └── ETL_practice/
        ├── Airflow/
        │   ├── dags/
        │   │   └── orchestrate.py
        │   ├── Dockerfile
        │   ├── docker-compose.yaml
        │   ├── config/
        │   ├── logs/
        │   └── plugins/
        │
        ├── extraction.py
        ├── transformation.py
        ├── silver.py
        ├── up_postgresSql.py
        ├── db_connection.py
        ├── sql.py
        ├── docker-compose.yaml
        └── requirements.txt
```

## What the Pipeline Does

### 1. Extraction

- Downloads Zillow ZHVI data from the Zillow public CSV source.
- Validates that the file exists and is not empty.
- Checks that required columns are present.
- Uploads the raw CSV file to the MinIO bronze layer.

### 2. Transformation

- Downloads the bronze CSV file from MinIO.
- Converts the wide monthly Zillow dataset into long format.
- Renames columns using consistent naming conventions.
- Converts date and ZHVI fields to appropriate data types.
- Checks for missing, duplicate, invalid, and negative values.

### 3. Silver Layer

- Saves the transformed dataset as a Parquet file.
- Uploads the Parquet file to the MinIO silver layer.

### 4. PostgreSQL Load

- Downloads the silver Parquet file from MinIO.
- Loads the data into `public.zhvi_staging`.
- Validates staging table columns and data types.
- Promotes validated data into the final PostgreSQL table.

## Storage Layout

```text
MinIO Bucket
│
├── bronze/
│   └── zillow/
│       └── zhvi/
│           └── ingestion_date=YYYY-MM-DD/
│               └── output.csv
│
└── silver/
    └── zillow/
        └── zhvi/
            └── ingestion_date=YYYY-MM-DD/
                └── output.parquet
```

## Key Engineering Lessons

- Airflow should orchestrate existing ETL scripts rather than contain all business logic.
- Large datasets should not be passed through Airflow XCom.
- MinIO can be used as a local S3-compatible object store.
- Docker containers cannot access host files unless directories are mounted.
- Containers communicate using Docker networks and service names.
- `localhost` inside a Docker container refers to that container, not the host machine.
- Airflow metadata PostgreSQL should remain separate from the application PostgreSQL database.
- Python paths should be created using `Path(__file__).resolve().parent`.
- Python dependencies used by Airflow tasks must be installed inside the Airflow Docker image.
- A custom Airflow image provides a repeatable environment for all Airflow services.

## Running the Project

### Start MinIO and Project PostgreSQL

```bash
cd "Day 1/ETL_practice"
docker compose up -d
```

### Start Airflow

```bash
cd Airflow
docker compose up -d
```

### Open Airflow

```text
http://localhost:8080
```

Trigger the following DAG from the Airflow interface:

```text
zillow_zhvi_etl
```

## Progress

- [x] Day 1 — Zillow ETL Pipeline with MinIO, PostgreSQL, Docker, and Airflow
- [ ] Day 2 — Coming next