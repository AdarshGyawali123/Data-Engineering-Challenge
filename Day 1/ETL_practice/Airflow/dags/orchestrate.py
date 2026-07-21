from airflow.sdk import dag,task
import pendulum

PROJECT_DIR = "/opt/airflow/etl_project"

@dag(dag_id="zillow_zhvi_etl",start_date=pendulum.datetime(2026,7,20,tz="UTC"),schedule=None,tags=["zillow", "etl"])
def zillow_zhvi_etl():
    @task()
    def test():
        print("Airflow successfully discovered "
            "and executed the Zillow DAG.")
    test()

    @task.bash(do_xcom_push=False)
    def extraction():
        return f"python3 {PROJECT_DIR}/extraction.py"
    
    @task.bash(do_xcom_push=False)
    def transform():
        return f"python3 {PROJECT_DIR}/transformation.py"
    
    @task.bash(do_xcom_push=False)
    def create_silver():
        return f"python {PROJECT_DIR}/silver.py"

    @task.bash(do_xcom_push=False)
    def load_postgres():
        return f"python {PROJECT_DIR}/up_postgresSql.py"
    

    extraction = extraction()
    transform = transform()
    create_silver = create_silver()
    load_postgres = load_postgres()



    extraction >> transform >> create_silver >> load_postgres

    

zillow_zhvi_etl()





