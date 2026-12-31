import pendulum

from airflow.sdk import DAG, task, get_current_context
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.standard.operators.python import PythonOperator
from airflow.providers.apache.spark.operators.spark_submit import SparkSubmitOperator
from commons.extract_layer.common_extraction_functions import (get_cities_cordinates,get_weather)
import os
from commons.cities import city_name
from datetime import timedelta


with DAG(
    dag_id="weather_pipeline",
    max_active_tasks=10,
    start_date=pendulum.datetime(2026, 9, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["weather", "spark"],
) as dag:
    
    @task
    def get_coordinates():
        return get_cities_cordinates(city_name())


    @task(pool="weather_api_pool",
          retries=3,
          retry_delay=timedelta(seconds=30),
          retry_exponential_backoff=True,
          max_retry_delay=timedelta(minutes=5)
          )
    def extract_weather(city_data: dict):
        context = get_current_context()
        run_id = context["ti"].run_id
        return get_weather(city_data,run_id)

    coordinates = get_coordinates()
    extract = extract_weather.expand(city_data=coordinates)

    bronze = SparkSubmitOperator(
        task_id="bronze",
        trigger_rule="all_success",
        application="/opt/spark/jobs/open_meteo_weather/bronze_layer/bronze.py",
        conn_id="spark_default",
        packages="org.apache.spark:spark-hadoop-cloud_2.13:4.2.0",
        name="weather-bronze",
        verbose=True,
        env_vars={
        "AWS_ACCESS_KEY_ID": os.environ["AWS_SPARK_ACCESS_KEY_ID"],
        "AWS_SECRET_ACCESS_KEY": os.environ["AWS_SPARK_SECRET_ACCESS_KEY"],
        "AWS_DEFAULT_REGION": os.environ["AWS_SPARK_DEFAULT_REGION"],
        },
        conf={
            "spark.hadoop.fs.permissions.umask-mode":"002",
            "spark.jars.ivy": "/tmp/ivy",

                "spark.executorEnv.AWS_ACCESS_KEY_ID":
                os.environ["AWS_SPARK_ACCESS_KEY_ID"],

                "spark.executorEnv.AWS_SECRET_ACCESS_KEY":
                os.environ["AWS_SPARK_SECRET_ACCESS_KEY"],

                "spark.executorEnv.AWS_DEFAULT_REGION":
                os.environ["AWS_SPARK_DEFAULT_REGION"],
        }
    )

    silver = SparkSubmitOperator(
        task_id="silver",
        application="/opt/spark/jobs/open_meteo_weather/silver_layer/silver.py",
        conn_id="spark_default",
        packages="org.apache.spark:spark-hadoop-cloud_2.13:4.2.0",
        name="weather-silver",
        verbose=True,
        env_vars={
        "AWS_ACCESS_KEY_ID": os.environ["AWS_SPARK_ACCESS_KEY_ID"],
        "AWS_SECRET_ACCESS_KEY": os.environ["AWS_SPARK_SECRET_ACCESS_KEY"],
        "AWS_DEFAULT_REGION": os.environ["AWS_SPARK_DEFAULT_REGION"],
        },
        conf={
            "spark.hadoop.fs.permissions.umask-mode":"002",
            "spark.jars.ivy": "/tmp/ivy",

                "spark.executorEnv.AWS_ACCESS_KEY_ID":
                os.environ["AWS_SPARK_ACCESS_KEY_ID"],

                "spark.executorEnv.AWS_SECRET_ACCESS_KEY":
                os.environ["AWS_SPARK_SECRET_ACCESS_KEY"],

                "spark.executorEnv.AWS_DEFAULT_REGION":
                os.environ["AWS_SPARK_DEFAULT_REGION"],
        }
    )

    gold = SparkSubmitOperator(
        task_id="gold",
        application="/opt/spark/jobs/open_meteo_weather/gold_layer/gold.py",
        conn_id="spark_default",
        packages="org.apache.spark:spark-hadoop-cloud_2.13:4.2.0",
        name="weather-gold",
        verbose=True,
        env_vars={
        "AWS_ACCESS_KEY_ID": os.environ["AWS_SPARK_ACCESS_KEY_ID"],
        "AWS_SECRET_ACCESS_KEY": os.environ["AWS_SPARK_SECRET_ACCESS_KEY"],
        "AWS_DEFAULT_REGION": os.environ["AWS_SPARK_DEFAULT_REGION"],
        },
        conf={
            "spark.hadoop.fs.permissions.umask-mode":"002",
            "spark.jars.ivy": "/tmp/ivy",

                "spark.executorEnv.AWS_ACCESS_KEY_ID":
                os.environ["AWS_SPARK_ACCESS_KEY_ID"],

                "spark.executorEnv.AWS_SECRET_ACCESS_KEY":
                os.environ["AWS_SPARK_SECRET_ACCESS_KEY"],

                "spark.executorEnv.AWS_DEFAULT_REGION":
                os.environ["AWS_SPARK_DEFAULT_REGION"],
        }
    )

    extract >> bronze >> silver >> gold