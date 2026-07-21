"""
Enriquecimento de clima via Open-Meteo (grátis, sem API key).
Para cada partida da Copa 2026 (raw.fbref_fixtures), busca o clima histórico
do dia do jogo no estádio e carrega em raw.match_weather.

Fonte: https://open-meteo.com  (Archive API — dados históricos por lat/lon e data)
"""
import time
import requests
import pandas as pd
from sqlalchemy import text
from loader import load_dataframe, get_engine

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

# Coordenadas dos 16 estádios-sede da Copa do Mundo 2026 (chave = nome no FBref, sem "(Neutral Site)")
STADIUM_COORDS = {
    "SoFi Stadium":                    (33.9535, -118.3392),  # Los Angeles, EUA
    "AT&T Stadium":                    (32.7473,  -97.0945),  # Dallas, EUA
    "BC Place Stadium":                (49.2768, -123.1119),  # Vancouver, Canadá
    "BMO Field":                       (43.6332,  -79.4185),  # Toronto, Canadá
    "Gillette Stadium":                (42.0909,  -71.2643),  # Boston, EUA
    "Levi's Stadium":                  (37.4030, -121.9696),  # San Francisco, EUA
    "Lincoln Financial Field":         (39.9008,  -75.1675),  # Filadélfia, EUA
    "Mercedes-Benz Stadium":           (33.7554,  -84.4008),  # Atlanta, EUA
    "MetLife Stadium":                 (40.8128,  -74.0742),  # Nova York/Nova Jersey, EUA
    "Reliant Stadium":                 (29.6847,  -95.4107),  # Houston, EUA (NRG Stadium)
    "Estadio Akron":                   (20.6817, -103.4628),  # Guadalajara, México
    "GEHA Field at Arrowhead Stadium": (39.0489,  -94.4839),  # Kansas City, EUA
    "Hard Rock Stadium":               (25.9580,  -80.2389),  # Miami, EUA
    "Lumen Field":                     (47.5952, -122.3316),  # Seattle, EUA
    "Estadio Banorte":                 (19.3029,  -99.1505),  # Cidade do México (Azteca)
    "Estadio BBVA":                    (25.6692, -100.2447),  # Monterrey, México
}


def _clean_venue(venue: str) -> str:
    return (venue or "").replace(" (Neutral Site)", "").strip()


def get_match_locations() -> pd.DataFrame:
    """Partidas distintas (data + estádio) já jogadas, a partir do fbref_fixtures."""
    query = text("""
        SELECT DISTINCT match_date::date AS match_date, venue
        FROM raw.fbref_fixtures
        WHERE venue IS NOT NULL AND venue <> ''
          AND home_goals IS NOT NULL
        ORDER BY match_date
    """)
    return pd.read_sql(query, get_engine())


def fetch_weather(lat: float, lon: float, date: str) -> dict:
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": date,
        "end_date": date,
        "daily": "temperature_2m_max,temperature_2m_min,temperature_2m_mean,"
                 "precipitation_sum,wind_speed_10m_max",
        "timezone": "auto",
    }
    r = requests.get(ARCHIVE_URL, params=params, timeout=20)
    if r.status_code != 200:
        return {}
    daily = r.json().get("daily", {})
    if not daily or not daily.get("time"):
        return {}
    return {
        "temp_max_c":       daily["temperature_2m_max"][0],
        "temp_min_c":       daily["temperature_2m_min"][0],
        "temp_mean_c":      daily["temperature_2m_mean"][0],
        "precipitation_mm": daily["precipitation_sum"][0],
        "wind_max_kmh":     daily["wind_speed_10m_max"][0],
    }


def run():
    print("🌦️  Buscando clima das partidas da Copa 2026 (Open-Meteo)...")
    locs = get_match_locations()
    if locs.empty:
        print("  ⚠️  Nenhuma partida com venue em raw.fbref_fixtures.")
        return

    rows = []
    for r in locs.itertuples():
        estadio = _clean_venue(r.venue)
        coords = STADIUM_COORDS.get(estadio)
        if coords is None:
            print(f"  ⚠️  Sem coordenadas para '{estadio}' — pulando.")
            continue
        date_str = r.match_date.isoformat()
        w = fetch_weather(coords[0], coords[1], date_str)
        if not w:
            print(f"  ⚠️  Sem clima para {estadio} em {date_str}.")
            continue
        rows.append({
            "match_date": r.match_date,
            "venue":      estadio,
            "latitude":   coords[0],
            "longitude":  coords[1],
            **w,
        })
        print(f"  ✅ {date_str} | {estadio}: {w['temp_mean_c']}°C, chuva {w['precipitation_mm']}mm")
        time.sleep(0.4)  # gentileza com a API gratuita

    if rows:
        df = pd.DataFrame(rows)
        df["loaded_at"] = pd.Timestamp.now()
        load_dataframe(df, "raw", "match_weather")
        print(f"\n✅ Clima carregado: {len(df)} partidas → raw.match_weather")
    else:
        print("  ⚠️  Nenhum dado de clima coletado.")


if __name__ == "__main__":
    run()
