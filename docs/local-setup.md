# Local Setup Guide

This guide provides detailed instructions on how to set up and run the project locally using Docker Compose. It also explains how to configure required Airflow Variables using a sample JSON file that can be imported directly, instead of setting variables manually.

## Prerequisites

Before proceeding, ensure the following software is installed and properly configured on your local machine:

* **Docker** (version 20.10 or higher recommended)
* **Docker Compose** (version 1.27 or higher recommended)

Verify installations by running:

```bash
docker --version
docker-compose --version
```

## Airflow Variables

The project uses several Airflow Variables that must be set before running the workflows. For local development, these variables are provided via a **sample JSON file** that can be imported into Airflow in one step.


### Required Variables

The following variables are expected by the DAGs:

```text
FEVER_USERNAME
FEVER_PASSWORD
LOCAL_DB_HOST
LOCAL_DB_NAME
LOCAL_DB_USER
LOCAL_DB_PASSWORD
LOCAL_DB_PORT
USE_LOCAL_DB
```

### Variable Descriptions

* **FEVER_USERNAME / FEVER_PASSWORD**
  Credentials for the Fever service. These can be left empty if the service is not used in the local setup.

* **LOCAL_DB_HOST**
  Hostname of the local Postgres database container.

* **LOCAL_DB_NAME**
  Name of the Postgres database to connect to.

* **LOCAL_DB_USER**
  Username used to authenticate with the Postgres database.

* **LOCAL_DB_PASSWORD**
  Password for the specified database user.

* **LOCAL_DB_PORT**
  Port on which the Postgres database is listening.

* **USE_LOCAL_DB**
  Flag to indicate whether the local database should be used (`true` / `false`).

## Importing Airflow Variables (Recommended)

A sample variables file is provided. This file can be imported directly into Airflow.

### Sample Variables File

A sample Airflow variables file (`variables.json`) is provided with default placeholders. **Please update the values in this file according to your local setup before importing it.**

Example:

```json
{
  "FEVER_PASSWORD": "",
  "FEVER_USERNAME": "",
  "LOCAL_DB_HOST": "airflow-postgres",
  "LOCAL_DB_NAME": "livgolf",
  "LOCAL_DB_PASSWORD": "livgolf",
  "LOCAL_DB_PORT": "5432",
  "LOCAL_DB_USER": "postgres",
  "USE_LOCAL_DB": "1",
  "MANUAL_RUN": "1"
}
```

* Update database-related values if your local Postgres configuration differs.
* Set `USE_LOCAL_DB` to `1` to use the local database.
* Set `MANUAL_RUN` to `1` to keep all DAGs in manual mode for local development.
* Add your **FEVER_USERNAME** and **FEVER_PASSWORD** as required for local runs.

### Import via Airflow UI

1. Start the Airflow services (see steps below).
2. Open the Airflow UI at [http://localhost:8080](http://localhost:8080).
3. Go to **Admin → Variables**.
4. Click **Choose File**, select the sample variables JSON file.
5. Click **Import Variables**.

### Import via CLI (Optional)

You can also import the variables using the Airflow CLI:

```bash
airflow variables import variables.json
```

## Starting the Environment

Follow these steps to initialize and launch the local Airflow environment:

1. Initialize the Airflow metadata database:

```bash
docker-compose up airflow-init
```

2. Start all services:

```bash
docker-compose up -d
```

3. Access the Airflow UI at:

```text
http://localhost:8080
```

4. To stop the services:

```bash
docker-compose down
```
