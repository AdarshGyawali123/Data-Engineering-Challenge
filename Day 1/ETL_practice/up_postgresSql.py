import boto3
from dotenv import load_dotenv
import os
from pathlib import Path
from transformation import transformation
import pandas as pd
import pyarrow
from sqlalchemy import BigInteger,Date,Numeric,String,create_engine
from db_connection import create_db_connection
from sql import CREATE_FINAL_TABLE,UPSERT_SQL



load_dotenv()

MINIO_ENDPOINT_URL = os.getenv("MINIO_ENDPOINT_URL")
MINIO_ACCESS_KEY= os.getenv("MINIO_ACCESS_KEY")
MINIO_SECRET_KEY= os.getenv("MINIO_SECRET_KEY")
MINIO_BUCKET_NAME= os.getenv("MINIO_BUCKET_NAME")
MINIO_REGION= os.getenv("MINIO_REGION")
DATABASE_URL = os.getenv("DATABASE_URL")

PROJECT_DIR = Path(__file__).resolve().parent

def upload_to_postresSql(BUCKETNAME,Key):
    parquet_need_disk_path_to_write = PROJECT_DIR / "silver" / "output.parquet"
    parquet_need_disk_path_to_write.parent.mkdir(parents=True,exist_ok=True)
    parquet_need_disk_path_to_write = parquet_need_disk_path_to_write.resolve()
    
    s3_client = boto3.client("s3",
                             endpoint_url=MINIO_ENDPOINT_URL,
                             aws_secret_access_key=MINIO_SECRET_KEY,
                             aws_access_key_id=MINIO_ACCESS_KEY,
                             region_name=MINIO_REGION )
    
    s3_client.download_file(Bucket=BUCKETNAME,Filename=str(parquet_need_disk_path_to_write),Key=Key)

    df = pd.read_parquet(str(parquet_need_disk_path_to_write),engine="pyarrow")

    return df


def load_staging_table(df,engine):

    staging_columns = {"region_id" : BigInteger(),
                       "region_name" : String(30),
                       "state_name" : String(30),
                       "date" : Date(),
                       "zhvi" : Numeric(10,2)}
    print(
        f"Starting PostgreSQL load of "
        f"{len(df):,} rows..."
    )

    with engine.begin() as connection:
      df.to_sql(name="zhvi_staging",
                                con=engine,
                                schema = "public",
                                if_exists = "replace",
                                index = False,
                                dtype = staging_columns,
                                chunksize = 5_000,
                                method = "multi" )
    
    print(
        f"Loaded {len(df):,} rows "
        "into public.zhvi_staging"
    )
    





def validate_with_staging(staging_df):
    expected_columns = {"region_id","region_name","state_name","date","zhvi"}
    optional_columns = {"size_rank","region_type"}
    all_the_columns_union = expected_columns | optional_columns

    extra_columns = set(df.columns )- expected_columns
    mising_columns = expected_columns - set(df.columns)
    
    ## Columns checks
    # if extra_columns:
    #     raise ValueError(f"We have extra columns -: {extra_columns}")
    
    if mising_columns:
        raise ValueError(f"We have columns missing - {mising_columns}")
    

    # Columns type checks 

    if not pd.api.types.is_integer_dtype(staging_df["region_id"]):
        raise TypeError(
            "region_id must be integer."
        )
    
    if not pd.api.types.is_datetime64_any_dtype(staging_df["date"]):
                raise TypeError(
            "date must be datetime."
        )
    
    if not pd.api.types.is_numeric_dtype(
        staging_df["zhvi"]
    ):
        raise TypeError(
            "zhvi must be numeric."
        )

    if "size_rank" in staging_df.columns:
        if not pd.api.types.is_numeric_dtype(
            staging_df["size_rank"]
        ):
            raise TypeError(
                "size_rank must be numeric."
            )
        
    return True

def upload_final_to_postgress(db_engine):        
    staging_df = pd.read_sql_table(table_name="zhvi_staging",con=db_engine,schema="public",parse_dates=["date"])
    if staging_df.empty:
        raise ValueError(f"Thisa staging data is empty")
    
    validation_passed = validate_with_staging(staging_df=staging_df)

    if validation_passed == True:
        print("-------------------------")
        print(
        f"Starting PostgreSQL load of "
        f"{len(df):,} rows...")
        with db_engine.begin() as connection:
            connection.execute(CREATE_FINAL_TABLE)
            result = connection.execute(UPSERT_SQL)
    else:
        print("Something is wrong during final upload")

    print(
        "Staging data successfully promoted "
        "to public.Final_ZHVI"
    )
    print(
        "Rows affected:",
        result.rowcount,
    )









if __name__ == "__main__":
    df = upload_to_postresSql(BUCKETNAME=MINIO_BUCKET_NAME,Key="silver/zillow/zhvi/"
                              "ingestion_date=2026-07-18/"
                              "output.csv")
    
    db_engine = create_db_connection()

    load_staging_table(df,db_engine)
    upload_final_to_postgress(db_engine)


    

