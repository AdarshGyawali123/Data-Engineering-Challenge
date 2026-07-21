from sqlalchemy import create_engine,text,make_url
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def create_db_connection():

    if not DATABASE_URL:
        raise ValueError(f"Database URL Missing")
    
    engine = create_engine(DATABASE_URL,pool_pre_ping=True)

    parsed_url = make_url(DATABASE_URL)
    print("username" , parsed_url.username)
    print("host" , parsed_url.host)
    print("port" , parsed_url.port)
    print("database" , parsed_url.database)
    print("-----------------------------------------")
    
    with engine.connect() as connection:
        result = connection.execute(text("Select 1"))

        value = result.scalar()

    print("Connection successful")
    print("Database response:", value)


    return engine






if __name__ == "__main__":
    db_engine  = create_db_connection(DATABASE_URL)
