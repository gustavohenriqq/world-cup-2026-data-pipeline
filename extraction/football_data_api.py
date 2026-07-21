"""
Extrai dados estruturais da Copa 2026 via football-data.org.
API gratuita — cadastre-se em football-data.org para pegar sua chave.
Limite: 10 requisições/minuto no plano grátis.
"""
import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv
from loader import load_dataframe

load_dotenv()

API_KEY     = os.getenv("FOOTBALL_DATA_API_KEY")
BASE_URL    = "https://api.football-data.org/v4"
WC_2026_ID  = 2000  # Confirme em: api.football-data.org/v4/competitions

HEADERS = {
    "X-Auth-Token": API_KEY,
    "Content-Type": "application/json",
}


def _get(endpoint: str) -> dict:
    """Faz GET com retry automático se bater rate limit."""
    url = f"{BASE_URL}/{endpoint}"
    for tentativa in range(3):
        resp = requests.get(url, headers=HEADERS, timeout=10)
        if resp.status_code == 200:
            return resp.json()
        if resp.status_code == 429:
            print(f"  ⏳ Rate limit. Aguardando 60s...")
            time.sleep(60)
        else:
            print(f"  ⚠️  Erro {resp.status_code} em {url}")
            break
    return {}


def extract_matches():
    print("📥 Extraindo partidas Copa 2026 (football-data.org)...")
    data = _get(f"competitions/{WC_2026_ID}/matches")
    matches = data.get("matches", [])
    if not matches:
        print("  ⚠️  Nenhuma partida encontrada. Verifique o WC_2026_ID.")
        return pd.DataFrame()

    rows = []
    for m in matches:
        sc = m["score"]
        def part(key, side):  # pega score.<key>.<side> com segurança
            return (sc.get(key) or {}).get(side)
        rows.append({
            "match_id"        : m["id"],
            "utc_date"        : m["utcDate"],
            "status"          : m["status"],
            "stage"           : m["stage"],
            "group"           : m.get("group"),
            "home_team"       : m["homeTeam"]["name"],
            "away_team"       : m["awayTeam"]["name"],
            # A football-data soma os pênaltis no fullTime; guardamos os
            # componentes pra reconstruir o placar REAL no dbt.
            "duration"        : sc.get("duration"),   # REGULAR / EXTRA_TIME / PENALTY_SHOOTOUT
            "score_winner"    : sc.get("winner"),     # HOME_TEAM / AWAY_TEAM / DRAW (quem avançou)
            "ft_home"         : part("fullTime", "home"),
            "ft_away"         : part("fullTime", "away"),
            "reg_home"        : part("regularTime", "home"),
            "reg_away"        : part("regularTime", "away"),
            "et_home"         : part("extraTime", "home"),
            "et_away"         : part("extraTime", "away"),
            "pen_home"        : part("penalties", "home"),
            "pen_away"        : part("penalties", "away"),
            "venue"           : m.get("venue"),
            "referee_name"    : m["referees"][0]["name"] if m.get("referees") else None,
            "referee_country" : m["referees"][0]["nationality"] if m.get("referees") else None,
            "loaded_at"       : pd.Timestamp.now(),
        })

    df = pd.DataFrame(rows)
    load_dataframe(df, "raw", "fd_matches")
    return df


def extract_teams():
    print("📥 Extraindo seleções...")
    data = _get(f"competitions/{WC_2026_ID}/teams")
    teams = data.get("teams", [])
    if not teams:
        return pd.DataFrame()

    rows = []
    for t in teams:
        rows.append({
            "team_id"      : t["id"],
            "name"         : t["name"],
            "short_name"   : t["shortName"],
            "tla"          : t["tla"],
            "crest_url"    : t.get("crest"),
            "country"      : t.get("area", {}).get("name"),
            "confederation": t.get("area", {}).get("code"),
            "coach"        : t.get("coach", {}).get("name"),
            "loaded_at"    : pd.Timestamp.now(),
        })

    df = pd.DataFrame(rows)
    load_dataframe(df, "raw", "fd_teams")
    return df


def extract_standings():
    print("📥 Extraindo classificação...")
    data = _get(f"competitions/{WC_2026_ID}/standings")
    standings = data.get("standings", [])
    if not standings:
        return pd.DataFrame()

    rows = []
    for group in standings:
        for entry in group.get("table", []):
            rows.append({
                "group"          : group["group"],
                "position"       : entry["position"],
                "team_id"        : entry["team"]["id"],
                "team_name"      : entry["team"]["name"],
                "played"         : entry["playedGames"],
                "won"            : entry["won"],
                "draw"           : entry["draw"],
                "lost"           : entry["lost"],
                "goals_for"      : entry["goalsFor"],
                "goals_against"  : entry["goalsAgainst"],
                "goal_difference": entry["goalDifference"],
                "points"         : entry["points"],
                "loaded_at"      : pd.Timestamp.now(),
            })

    df = pd.DataFrame(rows)
    load_dataframe(df, "raw", "fd_standings")
    return df


if __name__ == "__main__":
    extract_matches()
    time.sleep(6)
    extract_teams()
    time.sleep(6)
    extract_standings()
    print("\n✅ football-data.org: extração concluída.")
