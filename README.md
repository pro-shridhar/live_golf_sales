# LIV Golf Sales ETL Platform

This repository contains the data platform powering the **LIV Executive Dashboard** sales ETL pipelines. It manages the ingestion, processing, validation, and storage of sales-related data to enable accurate reporting and provide timely insights for LIV Golf executives.

## Project Structure

- `dags/` — Contains Apache Airflow DAGs that orchestrate the data workflows.  
- `db/` — Holds database migration scripts and SQL views for schema management and reporting.  
- `docs/` — Project documentation, including README files and local setup guides.
## Key Components

### Airflow DAGs

- **Ingestion DAGs:** Incrementally load sales and related data from external sources using creation or update timestamps to capture changes efficiently.  
- **Resync DAGs:** Support backfills and data corrections with configurable date ranges and intelligent diff logic to prevent duplicate data ingestion.  
- **Monitoring DAGs:** Validate data freshness and completeness, triggering alerts for data inconsistencies or pipeline failures.

### Database

- Utilizes PostgreSQL with primary and history tables to ensure auditability and track data changes over time.  
- Schema migrations are managed with versioned SQL scripts located under `db/`.  
- SQL views aggregate and transform raw data to support reporting and analytics.

## Purpose

To provide reliable, accurate, and maintainable sales ETL pipelines that feed the LIV Executive Dashboard, delivering timely and actionable sales insights to support executive decision-making.

## Getting Started

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/livgolf-sales-etl.git
   cd livgolf-sales-etl

3. **Install Apache Airflow and dependencies locally**  
   
   Follow the detailed local setup instructions in [local-setup.md](local-setup.md), which uses the included Docker Compose setup.

