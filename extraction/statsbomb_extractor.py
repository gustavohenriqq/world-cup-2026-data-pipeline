"""
Extrai dados event-level da Copa 2022 via StatsBomb Open Data.
Não precisa de API key. Usa a biblioteca oficial statsbombpy.
"""
import pandas as pd
from statsbombpy import sb
from loader import load_dataframe

WORLD_CUP_2022_ID = 43  # ID da competição Copa 2022 no StatsBomb
SEASON_2022_ID    = 106  # ID da temporada


def extract_matches():
    print("📥 Extraindo partidas Copa 2022 (StatsBomb)...")
    matches = sb.matches(competition_id=WORLD_CUP_2022_ID, season_id=SEASON_2022_ID)
    matches["source"]    = "statsbomb"
    matches["loaded_at"] = pd.Timestamp.now()
    load_dataframe(matches, "raw", "statsbomb_matches")
    return matches


def extract_events(matches: pd.DataFrame):
    print("📥 Extraindo eventos de cada partida (pode demorar ~5 min)...")
    all_events = []
    match_ids  = matches["match_id"].tolist()

    for i, match_id in enumerate(match_ids, 1):
        print(f"  Partida {i}/{len(match_ids)} — ID {match_id}")
        try:
            events = sb.events(match_id=match_id)
            events["match_id"]   = match_id
            events["source"]     = "statsbomb"
            events["loaded_at"]  = pd.Timestamp.now()
            all_events.append(events)
        except Exception as e:
            print(f"  ⚠️  Erro na partida {match_id}: {e}")

    if all_events:
        df = pd.concat(all_events, ignore_index=True)
        # Colunas com dicts/listas viram string para o PostgreSQL aceitar
        for col in df.columns:
            if df[col].dtype == object:
                df[col] = df[col].astype(str)
        load_dataframe(df, "raw", "statsbomb_events")
        return df
    return pd.DataFrame()


def extract_lineups(matches: pd.DataFrame):
    print("📥 Extraindo escalações...")
    all_lineups = []
    for match_id in matches["match_id"].tolist():
        try:
            lineups = sb.lineups(match_id=match_id)
            for team, players_df in lineups.items():
                players_df["match_id"]  = match_id
                players_df["team_name"] = team
                players_df["loaded_at"] = pd.Timestamp.now()
                all_lineups.append(players_df)
        except Exception as e:
            print(f"  ⚠️  Lineup erro partida {match_id}: {e}")

    if all_lineups:
        df = pd.concat(all_lineups, ignore_index=True)
        for col in df.columns:
            if df[col].dtype == object:
                df[col] = df[col].astype(str)
        load_dataframe(df, "raw", "statsbomb_lineups")
        return df
    return pd.DataFrame()


if __name__ == "__main__":
    matches = extract_matches()
    extract_lineups(matches)
    extract_events(matches)
    print("\n✅ StatsBomb: extração concluída.")
