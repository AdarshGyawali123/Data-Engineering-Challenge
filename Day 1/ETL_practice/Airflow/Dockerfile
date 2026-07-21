FROM apache/airflow:3.3.0

COPY requirements.txt /opt/airflow/project-requirements.txt

RUN pip install --no-cache-dir \
    "apache-airflow==${AIRFLOW_VERSION}" \
    -r /opt/airflow/project-requirements.txt