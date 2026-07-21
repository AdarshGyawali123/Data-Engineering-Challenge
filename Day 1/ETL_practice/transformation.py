import boto3
from dotenv import load_dotenv
import os
from pathlib import Path
import pandas as pd


load_dotenv()

MINIO_ENDPOINT_URL = os.getenv("MINIO_ENDPOINT_URL")
MINIO_ACCESS_KEY= os.getenv("MINIO_ACCESS_KEY")
MINIO_SECRET_KEY= os.getenv("MINIO_SECRET_KEY")
MINIO_BUCKET_NAME= os.getenv("MINIO_BUCKET_NAME")
MINIO_REGION= os.getenv("MINIO_REGION")

PROJECT_DIR = Path(__file__).resolve().parent

def retrive_bronze_fromS3(BUCKET_NAME,Key):
    try:
        s3_client = boto3.client("s3",
                            endpoint_url=MINIO_ENDPOINT_URL,
                            aws_access_key_id=MINIO_ACCESS_KEY,
                            aws_secret_access_key=MINIO_SECRET_KEY,
                            region_name=MINIO_REGION)
        
        s3_client.head_bucket(Bucket=MINIO_BUCKET_NAME)

        local_path_obj = PROJECT_DIR / "downloaded" / "output.csv"
        local_path_obj.parent.mkdir(parents=True,exist_ok=True)

        s3_client.download_file(Bucket=BUCKET_NAME,Key=Key,Filename=str(local_path_obj))

        print("File downloaded Sucessfully")

    except:
        print("Couldnt Download the file")


def transformation(where_to_save):
    df = pd.read_csv(where_to_save)

    if not where_to_save.exists():
        raise FileNotFoundError("File not found")
    
    dont_touch_these_columns = ["RegionID","SizeRank","RegionName","RegionType","StateName"]
    melted_df = df.melt(id_vars=dont_touch_these_columns,var_name="date",value_name="zhvi")

    # print(melted_df.head())
    duplicate_rows = melted_df.duplicated(subset=["RegionID","date"],keep=False).sum()

    #These columns cant be null 
    no_null_columns = ["RegionID","RegionName","date","zhvi"]

    length_of_no_null_columns = melted_df[no_null_columns].isna().sum()
    print(f"Be carefull these values are missing in your table : {length_of_no_null_columns}")

    melted_df = melted_df.rename(columns = {"RegionID": "region_id",
        "SizeRank": "size_rank",
        "RegionName": "region_name",
        "RegionType": "region_type",
        "StateName": "state_name"
    })


    melted_df["date"] = pd.to_datetime(melted_df["date"])
    melted_df["zhvi"] = pd.to_numeric(melted_df["zhvi"])
    melted_df["region_name"] = melted_df["region_name"].astype("string").str.strip()
    melted_df["state_name"] = melted_df["state_name"].astype("string").str.strip()


    # Datetype and Integertype Checking
    if not pd.api.types.is_datetime64_any_dtype(melted_df["date"]):
        raise TypeError("Date is not a real pandas datetime object")
    
    if not pd.api.types.is_numeric_dtype(melted_df["zhvi"]):
        raise TypeError("zhvi is not a real pandas integer object")
    

    negative_values_chceking = melted_df[melted_df["zhvi"].lt(0)]

    if len(negative_values_chceking) !=0:
        raise ValueError("zhvi cant be negative. Check you zhvi values once")
    
    return melted_df










if __name__  ==  "__main__":
    retrive_bronze_fromS3(BUCKET_NAME= MINIO_BUCKET_NAME,
                          Key=("bronze/zillow/zhvi/"
                              "ingestion_date=2026-07-18/"
                              "output.csv"))
    
    # transformation(file_path=Path("downloaded/output.csv"))