import boto3
import os

s3 = boto3.client("s3")
bucket = os.environ["S3_BUCKET_NAME"]

DRY_RUN = False;  

paginator = s3.get_paginator("list_objects_v2")

for page in paginator.paginate(
    Bucket=bucket,
    Prefix="raw/weather/"
):
    for obj in page.get("Contents", []):
        old_key = obj["Key"]

        if ":" not in old_key:
            continue

        new_key = old_key.replace(":", "-")

        print(f"OLD: {old_key}")
        print(f"NEW: {new_key}")

        if not DRY_RUN:
            s3.copy_object(
                Bucket=bucket,
                CopySource={
                    "Bucket": bucket,
                    "Key": old_key
                },
                Key=new_key
            )

            s3.delete_object(
                Bucket=bucket,
                Key=old_key
            )

            print("Renamed successfully")

        print("-" * 50)