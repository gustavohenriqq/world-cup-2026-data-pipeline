"""
Sincroniza as tabelas do schema `marts` do Postgres local para um Postgres
na nuvem (Neon), de onde o Looker Studio lê o dashboard 24/7.

Config: variável NEON_DATABASE_URL no .env (connection string do Neon).
Uso:    python extraction/sync_to_cloud.py
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
from loader import get_engine  # engine do Postgres local

load_dotenv()

MARTS = ["dim_teams", "fct_match_stats", "fct_player_tournament",
         "fct_match_weather", "fct_team_tournament", "fct_final_2022",
         "fct_match_center", "fct_match_events", "fct_team_advanced",
         "fct_goalkeepers"]


def get_cloud_engine():
    url = os.getenv("NEON_DATABASE_URL")
    if not url:
        raise RuntimeError("NEON_DATABASE_URL não definido no .env")
    # sqlalchemy usa o driver psycopg2
    url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return create_engine(url)


def run():
    local = get_engine()
    cloud = get_cloud_engine()

    # Grava no schema `public` do Neon porque o conector PostgreSQL do
    # Looker Studio só lista tabelas do `public`.
    print("☁️  Sincronizando marts → Neon (schema public)...")
    for table in MARTS:
        df = pd.read_sql(f"SELECT * FROM marts.{table}", local)
        df.to_sql(table, cloud, schema="public", if_exists="replace", index=False)
        print(f"  ✅ {len(df):>5} linhas → public.{table}")

    print("\n✅ Sincronização concluída. O Looker Studio já pode ler do Neon.")


if __name__ == "__main__":
    run()
