from sqlalchemy import text

CREATE_FINAL_TABLE = text('''
    create table if not exists public."Final_ZHVI"(
    region_id Bigint not null,
    size_rank Bigint,
    region_name Varchar (300) not null,
    region_type Varchar,
    state_name Varchar,
    date Date not null,
    zhvi Numeric(10,2),
    loaded_at timestamp not null default current_timestamp,
    primary key (region_id,date));
''')

UPSERT_SQL = text('''
        insert into public."Final_ZHVI" (
            region_id,
            size_rank,
            region_name,
            region_type,
            state_name,
            date,
            zhvi
        )select  region_id,
            size_rank,
            region_name,
            region_type,
            state_name,
            date,
            zhvi
            from public.zhvi_staging 
        on conflict(region_id,date)
        do update set 
            size_rank = Excluded.size_rank,
            region_name = EXCLUDED.region_name,
            region_type = EXCLUDED.region_type,
            state_name = EXCLUDED.state_name,
            zhvi = EXCLUDED.zhvi,
            loaded_at = current_timestamp
''')