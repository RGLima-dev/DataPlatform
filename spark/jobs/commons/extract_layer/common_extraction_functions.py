import json
import urllib.parse
import urllib.request
import boto3
import os

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
AIR_QUALITY_URL ="https://air-quality-api.open-meteo.com/v1/air-quality"

def get_cities_cordinates(city_name:list[str]):
    cities = []
    for citie in city_name:
        params = {
            "name": citie,
            "count": 10,
            "language": "en",
            "format": "json",
        }

        query_string = urllib.parse.urlencode(params,doseq=True)
        url = f"{GEOCODING_URL}?{query_string}"

        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode("utf-8"))


        results = data.get("results",[])
        result = results[0]

        cities.append({
            "city": result["name"],
            "latitude": result["latitude"],
            "longitude": result["longitude"],
        })

    return cities

def get_air_quality(city_data:dict,safe_run_id:str):
    s3 = boto3.client("s3")
    bucket_name = os.environ["S3_BUCKET_NAME"]
    safe_run_id_airflow = safe_run_id.replace(":", "-")

    params = {
    "latitude": city_data["latitude"],
    "longitude": city_data["longitude"],
    "hourly": [
        "carbon_monoxide",
        "nitrogen_dioxide",
        "sulphur_dioxide",
        "ozone",
        "pm2_5",
        "pm10",
        "dust",
        "us_aqi",
    ],
    "timezone": "America/Sao_Paulo",
    }
    query_string = urllib.parse.urlencode(params,doseq=True)
    url = f"{AIR_QUALITY_URL}?{query_string}"

    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode("utf-8"))
        data["city"] = city_data['city']
    
    s3_key = (
        f"raw/air_quality/"
        f"{city_data['city']}/"
        f"{city_data['city']}_{safe_run_id_airflow}.json"
    )
    s3.put_object(
        Bucket=bucket_name,
        Key=s3_key,
        Body=json.dumps(data,ensure_ascii=False,indent=4),
        ContentType="application/json",
    )

    print(f"Written to s3://{bucket_name}/{s3_key}")
    return f"s3://{bucket_name}/{s3_key}"


def get_weather(city_data:dict,safe_run_id:str):
    s3 = boto3.client("s3")
    bucket_name = os.environ["S3_BUCKET_NAME"]
    safe_run_id_airflow = safe_run_id.replace(":", "-")

    params = {
    "latitude": city_data["latitude"],
    "longitude": city_data["longitude"],
    "hourly": [
        "temperature_2m",
        "relative_humidity_2m",
        "precipitation",
        "wind_speed_10m",
    ],
    "timezone": "America/Sao_Paulo",
    }

    query_string = urllib.parse.urlencode(params,doseq=True)
    url = f"{FORECAST_URL}?{query_string}"

    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode("utf-8"))
        data["city"] = city_data['city']
    
    s3_key = (
        f"raw/weather/"
        f"{city_data['city']}/"
        f"{city_data['city']}_{safe_run_id_airflow}.json"
    )
    s3.put_object(
        Bucket=bucket_name,
        Key=s3_key,
        Body=json.dumps(data,ensure_ascii=False,indent=4),
        ContentType="application/json",
    )

    print(f"Written to s3://{bucket_name}/{s3_key}")
    return f"s3://{bucket_name}/{s3_key}"