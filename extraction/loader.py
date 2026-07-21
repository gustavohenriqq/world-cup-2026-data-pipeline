import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

def get_engine():
    user     = os.getenv("POSTGRES_USER")
    password = os.getenv("POSTGRES_PASSWORD")
    host     = os.getenv("POSTGRES_HOST", "localhost")
    port     = os.getenv("POSTGRES_PORT", "5432")
    db       = os.getenv("POSTGRES_DB")
    return create_engine(f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}")

def load_dataframe(df: pd.DataFrame, schema: str, table: str, if_exists: str = "replace"):
    engine = get_engine()
    # Em re-execuções, as views do dbt (staging) dependem da tabela raw e
    # impedem o DROP simples do "replace". Dropamos com CASCADE antes — as
    # views são recriadas no `dbt run` seguinte.
    if if_exists == "replace":
        with engine.begin() as conn:
            conn.execute(text(f'DROP TABLE IF EXISTS {schema}."{table}" CASCADE'))
    df.to_sql(table, engine, schema=schema, if_exists=if_exists, index=False)
    print(f"  ✅ {len(df)} linhas → {schema}.{table}")
