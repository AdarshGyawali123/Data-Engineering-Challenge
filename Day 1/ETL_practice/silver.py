import boto3
from dotenv import load_dotenv
import os
from pathlib import Path
from transformation import transformation
import pandas as pd
import pyarrow



load_dotenv()

MINIO_ENDPOINT_URL = os.getenv("MINIO_ENDPOINT_URL")
MINIO_ACCESS_KEY= os.getenv("MINIO_ACCESS_KEY")
MINIO_SECRET_KEY= os.getenv("MINIO_SECRET_KEY")
MINIO_BUCKET_NAME= os.getenv("MINIO_BUCKET_NAME")
MINIO_REGION= os.getenv("MINIO_REGION")

PROJECT_DIR = Path(__file__).resolve().parent

def upload_bronze_S3(where_to_save,Key):

    parquet_need_disk_path_to_write = PROJECT_DIR / "silver" / "output.parquet"
    parquet_need_disk_path_to_write.parent.mkdir(parents=True,exist_ok=True)
    parquet_need_disk_path_to_write = parquet_need_disk_path_to_write.resolve()

    bronze_file = transformation(where_to_save=where_to_save)

    bronze_file.to_parquet(parquet_need_disk_path_to_write,engine="pyarrow",index=False)

    print(parquet_need_disk_path_to_write)

    s3_object = boto3.client("s3",
                             endpoint_url=MINIO_ENDPOINT_URL,
                             aws_secret_access_key=MINIO_SECRET_KEY,
                             aws_access_key_id=MINIO_ACCESS_KEY,
                             region_name=MINIO_REGION)
    
    s3_object.upload_file(Filename=parquet_need_disk_path_to_write,Bucket=MINIO_BUCKET_NAME,Key=Key)





if __name__ == "__main__":
    upload_bronze_S3(where_to_save= PROJECT_DIR / "downloaded" / "output.csv",Key="silver/zillow/zhvi/"
                              "ingestion_date=2026-07-18/"
                              "output.csv")

