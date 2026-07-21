from pathlib import Path
import requests
import pandas as pd
import boto3
from dotenv import load_dotenv
import os
from botocore.exceptions import ClientError, NoCredentialsError
from datetime import datetime,timezone

load_dotenv()

PROJECT_DIR = Path(__file__).resolve().parent

MINIO_ENDPOINT_URL = os.getenv("MINIO_ENDPOINT_URL")
MINIO_ACCESS_KEY= os.getenv("MINIO_ACCESS_KEY")
MINIO_SECRET_KEY= os.getenv("MINIO_SECRET_KEY")
MINIO_BUCKET_NAME= os.getenv("MINIO_BUCKET_NAME")
MINIO_REGION= os.getenv("MINIO_REGION")

def download_file(url:str,output_path)-> Path:
    """
    Download a file from a given URL and save it to the specified output path.

    Args:
        url (str): The URL of the file to download.
        output_path (Path): The path where the downloaded file will be saved.

"""
    output_path.parent.mkdir(parents=True,exist_ok=True)

    if not output_path.exists():
        response = requests.get(url,timeout=60)
        response.raise_for_status()  # Raise an error for bad responses
        output_path.write_bytes(response.content)


def validate_file(file_path:Path):

    if not file_path.exists():
        raise FileNotFoundError(f"The file {file_path} does not exits")
    
    if file_path.stat().st_size == 0:
        raise ValueError(f"The file path {file_path} is empty")
    
    read_few_rows = pd.read_csv(file_path,nrows=5)
    if read_few_rows.empty:
        raise ValueError(f"The file path {file_path} is empty")
    
def validate_columns(df:pd.DataFrame):
    required_columns = {
            "RegionID",
            "SizeRank",
            "RegionName",
            "RegionType",
            "StateName",
    }

    missing_columns = required_columns - set(df.columns)

    if missing_columns :
        raise ValueError(f"Columns are missing {missing_columns}")
    
    date_columns = [  columns for columns in df.columns if columns[:4].isdigit() ]

    if not date_columns:
        raise ValueError(f"No dates columns exits")

    
def load_file_to_s3_silver(file_path,MINIO_BUCKET_NAME):
    local_file = file_path
    s3_client = boto3.client("s3",
                             endpoint_url=MINIO_ENDPOINT_URL,
                             aws_access_key_id=MINIO_ACCESS_KEY,
                             aws_secret_access_key=MINIO_SECRET_KEY,
                             region_name=MINIO_REGION)

    try:
        bucket_name = s3_client.head_bucket(Bucket=MINIO_BUCKET_NAME)

        print(f"Bucket already exists: {MINIO_BUCKET_NAME}")
    except ClientError :
        s3_client.create_bucket(Bucket=MINIO_BUCKET_NAME)
        print(f"Bucket created sucessfully - {MINIO_BUCKET_NAME}")

    if not file_path.exists():
        raise FileNotFoundError("File not found")
    
    ingestion_date = datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")
    
    object_key = ("bronze/zillow/zhvi/"
                  f"ingestion_date={ingestion_date}/"
                  f"{local_file.name}")
    
    
    if file_path.exists():
        s3_client.upload_file(Filename=str(local_file),Bucket=MINIO_BUCKET_NAME,Key=object_key)

        object_uri = f"s3://{MINIO_BUCKET_NAME}/{object_key}"
        print(f"Uploaded - {object_uri}")


        
         


    




if __name__ == "__main__":
    download_file(url = "https://files.zillowstatic.com/research/public_csvs/zhvi/Metro_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv?t=1774894001"
                  ,output_path= PROJECT_DIR / "output.csv")
    
    validate_file(file_path= PROJECT_DIR / "output.csv" )

    df = pd.read_csv(PROJECT_DIR / "output.csv")
    df = pd.DataFrame(df)
    validate_columns(df=df)
    load_file_to_s3_silver(PROJECT_DIR / "output.csv",MINIO_BUCKET_NAME=MINIO_BUCKET_NAME)