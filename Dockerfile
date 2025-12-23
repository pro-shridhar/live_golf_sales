FROM apache/airflow:2.10.5

USER root

# Copy requirements file as root
COPY requirements.txt /requirements.txt

# Change ownership to airflow user
RUN chown airflow:root /requirements.txt

USER airflow

# Install Python dependencies
RUN pip install --no-cache-dir -r /requirements.txt

