{{ config(materialized='custom_view') }}

SELECT *
FROM {{ source('weather', 'silver_weather') }}