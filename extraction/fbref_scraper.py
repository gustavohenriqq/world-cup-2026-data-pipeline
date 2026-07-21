"""
Scraper do FBref para Copa do Mundo 2026.
Extrai stats de jogadores e seleções diretamente das tabelas HTML.

Regras de uso do FBref:
- Delay obrigatório de 4-6s entre requests (eles bloqueiam scraping agressivo)
- User-Agent de browser real (evita bloqueio imediato)
- Dados disponíveis: gols, assistências, xG, xA, passes progressivos,
  pressões, posse, chutes, cartões, etc.
"""

import time
import random
from pathlib import Path
import pandas as pd
import requests
from bs4 import BeautifulSoup
from loader import load_dataframe

BASE_URL = "https://fbref.com/en/comps/1"

# Pasta com os HTML salvos manualmente do navegador (fallback quando o FBref
# bloqueia o scraping por IP via Cloudflare). Cada arquivo deve ter o nome da
# chave em PAGES: standard.html, shooting.html, passing.html, possession.html,
# misc.html, schedule.html
LOCAL_HTML_DIR = Path("data/raw/fbref_html")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

PAGES = {
    "standard":   f"{BASE_URL}/stats/World-Cup-Stats",
    "shooting":   f"{BASE_URL}/shooting/World-Cup-Stats",
    "passing":    f"{BASE_URL}/passing/World-Cup-Stats",
    "possession": f"{BASE_URL}/possession/World-Cup-Stats",
    "misc":       f"{BASE_URL}/misc/World-Cup-Stats",
    "schedule":   f"{BASE_URL}/schedule/World-Cup-Scores-and-Fixtures",
}

# Mapa url -> nome do arquivo HTML local (derivado das chaves de PAGES)
_URL_TO_LOCAL = {url: f"{key}.html" for key, url in PAGES.items()}


def _delay():
    """Delay aleatório entre 4 e 7 segundos — respeita o FBref."""
    t = random.uniform(4, 7)
    print(f"    ⏳ Aguardando {t:.1f}s...")
    time.sleep(t)


def _fetch_page(url: str) -> BeautifulSoup | None:
    """
    Retorna o BeautifulSoup da página.
    Prioridade: 1) HTML salvo localmente em data/raw/fbref_html/ (fallback offline);
                2) GET na rede (só funciona de um IP que o FBref não bloqueia).
    """
    # 1. Fallback offline: usa o HTML salvo do navegador, se existir
    local_file = LOCAL_HTML_DIR / _URL_TO_LOCAL.get(url, "")
    if local_file.name and local_file.exists():
        print(f"    📂 Lendo HTML local: {local_file}")
        return BeautifulSoup(local_file.read_text(encoding="utf-8"), "lxml")

    # 2. Tenta a rede
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            return BeautifulSoup(resp.text, "lxml")
        elif resp.status_code == 429:
            print(f"    ⚠️  Rate limit (429). Aguardando 60s...")
            time.sleep(60)
            return None
        else:
            print(f"    ⚠️  Status {resp.status_code} em {url}")
            return None
    except Exception as e:
        print(f"    ❌ Erro de conexão: {e}")
        return None


def _parse_table(soup: BeautifulSoup, table_id: str) -> pd.DataFrame:
    """
    Extrai uma tabela HTML do FBref pelo id.
    O FBref esconde tabelas em comentários HTML — precisa de tratamento especial.
    """
    # Primeiro tenta direto
    table = soup.find("table", {"id": table_id})

    # Se não achou, procura dentro de comentários HTML (padrão do FBref)
    if table is None:
        from bs4 import Comment
        comments = soup.find_all(string=lambda t: isinstance(t, Comment))
        for comment in comments:
            comment_soup = BeautifulSoup(comment, "lxml")
            table = comment_soup.find("table", {"id": table_id})
            if table:
                break

    if table is None:
        print(f"    ⚠️  Tabela '{table_id}' não encontrada na página.")
        return pd.DataFrame()

    try:
        # pd.read_html retorna lista — pega o primeiro
        df = pd.read_html(str(table))[0]

        # FBref usa MultiIndex de 2 níveis nas colunas. O nível de cima costuma
        # ser um grupo ("Performance", "Per 90 Minutes") ou um placeholder
        # ("Unnamed: N_level_0"). Usamos só o cabeçalho de baixo (folha) e
        # desambiguamos repetidos (ex: "Gls" de totais vs "Gls" por 90) com sufixo.
        if isinstance(df.columns, pd.MultiIndex):
            leafs, seen = [], {}
            for col in df.columns:
                name = col[-1]
                if name in seen:
                    seen[name] += 1
                    name = f"{name}__{seen[name]}"
                else:
                    seen[name] = 0
                leafs.append(name)
            df.columns = leafs

        # Remove linhas de cabeçalho repetido (FBref repete o header a cada 25 linhas)
        if "Player" in df.columns:
            df = df[df["Player"] != "Player"].reset_index(drop=True)

        # Remove linhas totalizadoras
        df = df[df.get("Player", df.iloc[:, 0]) != "Squad Total"].reset_index(drop=True)

        return df
    except Exception as e:
        print(f"    ❌ Erro ao parsear tabela '{table_id}': {e}")
        return pd.DataFrame()


def scrape_standard_stats() -> pd.DataFrame:
    """
    Stats padrão por jogador: gols, assistências, xG, xA, minutos jogados.
    Tabela: stats_standard — jogadores de times (não goleiros separados).
    """
    print("  📊 Stats padrão (gols, assistências, xG, xA)...")
    soup = _fetch_page(PAGES["standard"])
    if soup is None:
        return pd.DataFrame()

    df = _parse_table(soup, "stats_standard")
    if df.empty:
        return df

    # Renomeia colunas para snake_case legível
    rename_map = {
        "Player":             "player_name",
        "Nation":             "nationality",
        "Pos":                "position",
        "Squad":              "team",
        "Age":                "age",
        "MP":                 "matches_played",
        "Starts":             "starts",
        "Min":                "minutes",
        "Gls":                "goals",
        "Ast":                "assists",
        "G+A":                "goals_plus_assists",
        "G-PK":               "goals_non_penalty",
        "PK":                 "penalties_scored",
        "PKatt":              "penalties_attempted",
        "CrdY":               "yellow_cards",
        "CrdR":               "red_cards",
        "xG":                 "xg",
        "xAG":                "xag",
        "npxG":               "npxg",
        "npxG+xAG":           "npxg_plus_xag",
        "PrgC":               "progressive_carries",
        "PrgP":               "progressive_passes",
        "PrgR":               "progressive_receptions",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})

    # Converte colunas numéricas
    numeric_cols = [
        "matches_played", "starts", "minutes", "goals", "assists",
        "xg", "xag", "npxg", "yellow_cards", "red_cards",
        "progressive_passes", "progressive_carries",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df["scraped_at"] = pd.Timestamp.now()
    df["source"] = "fbref"
    return df


def scrape_shooting_stats() -> pd.DataFrame:
    """
    Stats de finalizações: chutes, chutes no gol, xG por chute.
    """
    print("  📊 Stats de chutes...")
    _delay()
    soup = _fetch_page(PAGES["shooting"])
    if soup is None:
        return pd.DataFrame()

    df = _parse_table(soup, "stats_shooting")
    if df.empty:
        return df

    rename_map = {
        "Player":   "player_name",
        "Squad":    "team",
        "Sh":       "shots",
        "SoT":      "shots_on_target",
        "SoT%":     "shots_on_target_pct",
        "Sh/90":    "shots_per_90",
        "G/Sh":     "goals_per_shot",
        "G/SoT":    "goals_per_shot_on_target",
        "Dist":     "avg_shot_distance",
        "FK":       "free_kick_shots",
        "PK":       "penalties_scored",
        "xG":       "xg",
        "npxG":     "npxg",
        "npxG/Sh":  "npxg_per_shot",
        "G-xG":     "goals_minus_xg",
        "np:G-xG":  "np_goals_minus_xg",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    df["scraped_at"] = pd.Timestamp.now()
    df["source"] = "fbref"
    return df


def scrape_passing_stats() -> pd.DataFrame:
    """
    Stats de passes: passes progressivos, acurácia, distância.
    """
    print("  📊 Stats de passes...")
    _delay()
    soup = _fetch_page(PAGES["passing"])
    if soup is None:
        return pd.DataFrame()

    df = _parse_table(soup, "stats_passing")
    if df.empty:
        return df

    rename_map = {
        "Player":    "player_name",
        "Squad":     "team",
        "Cmp":       "passes_completed",
        "Att":       "passes_attempted",
        "Cmp%":      "pass_accuracy_pct",
        "TotDist":   "total_pass_distance",
        "PrgDist":   "progressive_pass_distance",
        "KP":        "key_passes",
        "1/3":       "passes_final_third",
        "PPA":       "passes_penalty_area",
        "CrsPA":     "crosses_penalty_area",
        "PrgP":      "progressive_passes",
        "xA":        "xa",
        "A-xAG":     "assists_minus_xa",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    df["scraped_at"] = pd.Timestamp.now()
    df["source"] = "fbref"
    return df


def scrape_possession_stats() -> pd.DataFrame:
    """
    Stats de posse: dribles, conduções progressivas, pressões.
    """
    print("  📊 Stats de posse e conduções...")
    _delay()
    soup = _fetch_page(PAGES["possession"])
    if soup is None:
        return pd.DataFrame()

    df = _parse_table(soup, "stats_possession")
    if df.empty:
        return df

    rename_map = {
        "Player":   "player_name",
        "Squad":    "team",
        "Touches":  "touches",
        "Att 3rd":  "touches_att_third",
        "Att Pen":  "touches_att_penalty_area",
        "Att":      "dribbles_attempted",
        "Succ":     "dribbles_succeeded",
        "Succ%":    "dribble_success_pct",
        "PrgC":     "progressive_carries",
        "PrgDist":  "progressive_carry_distance",
        "Mis":      "miscontrols",
        "Dis":      "dispossessions",
        "Rec":      "passes_received",
        "PrgR":     "progressive_passes_received",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    df["scraped_at"] = pd.Timestamp.now()
    df["source"] = "fbref"
    return df


def scrape_misc_stats() -> pd.DataFrame:
    """
    Stats miscelâneas: pressões, recuperações, duelos aéreos, cartões.
    """
    print("  📊 Stats miscelâneas (pressões, duelos)...")
    _delay()
    soup = _fetch_page(PAGES["misc"])
    if soup is None:
        return pd.DataFrame()

    df = _parse_table(soup, "stats_misc")
    if df.empty:
        return df

    rename_map = {
        "Player":    "player_name",
        "Squad":     "team",
        "CrdY":      "yellow_cards",
        "CrdR":      "red_cards",
        "2CrdY":     "second_yellow_cards",
        "Fls":       "fouls_committed",
        "Fld":       "fouls_drawn",
        "Off":       "offsides",
        "Crs":       "crosses",
        "Int":       "interceptions",
        "TklW":      "tackles_won",
        "PKwon":     "penalties_won",
        "PKcon":     "penalties_conceded",
        "OG":        "own_goals",
        "Recov":     "ball_recoveries",
        "Won":       "aerial_duels_won",
        "Lost":      "aerial_duels_lost",
        "Won%":      "aerial_duels_won_pct",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    df["scraped_at"] = pd.Timestamp.now()
    df["source"] = "fbref"
    return df


def scrape_fixtures() -> pd.DataFrame:
    """
    Resultados e fixtures da Copa 2026: data, times, placar, xG por jogo.
    """
    print("  📊 Fixtures e resultados...")
    _delay()
    soup = _fetch_page(PAGES["schedule"])
    if soup is None:
        return pd.DataFrame()

    df = _parse_table(soup, "sched_all")
    if df.empty:
        # Tenta nome alternativo que o FBref às vezes usa
        df = _parse_table(soup, "sched_2026_1_1")
    if df.empty:
        return df

    rename_map = {
        "Wk":        "matchweek",
        "Day":       "day_of_week",
        "Date":      "match_date",
        "Time":      "match_time",
        "Home":      "home_team",
        "Away":      "away_team",
        "Score":     "score",
        "xG":        "home_xg",
        "xG.1":      "away_xg",
        "Venue":     "venue",
        "Referee":   "referee",
        "Attendance": "attendance",
        "Notes":     "notes",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})

    # Separa o placar em gols home e away
    if "score" in df.columns:
        df["score"] = df["score"].astype(str)
        scores = df["score"].str.extract(r"(\d+)[–\-](\d+)")
        if not scores.empty:
            df["home_goals"] = pd.to_numeric(scores[0], errors="coerce")
            df["away_goals"] = pd.to_numeric(scores[1], errors="coerce")

    # Só mantém partidas que já têm placar
    if "home_goals" in df.columns:
        df = df[df["home_goals"].notna()].reset_index(drop=True)

    df["scraped_at"] = pd.Timestamp.now()
    df["source"] = "fbref"
    return df


def run_all():
    print("=" * 50)
    print("📥 FBref Scraper — Copa 2026")
    print("=" * 50)

    # 1. Stats padrão (sem delay antes — primeira request)
    df_standard = scrape_standard_stats()
    if not df_standard.empty:
        load_dataframe(df_standard, "raw", "fbref_standard_stats")

    # 2. Chutes
    df_shooting = scrape_shooting_stats()
    if not df_shooting.empty:
        load_dataframe(df_shooting, "raw", "fbref_shooting_stats")

    # 3. Passes
    df_passing = scrape_passing_stats()
    if not df_passing.empty:
        load_dataframe(df_passing, "raw", "fbref_passing_stats")

    # 4. Posse
    df_possession = scrape_possession_stats()
    if not df_possession.empty:
        load_dataframe(df_possession, "raw", "fbref_possession_stats")

    # 5. Misc
    df_misc = scrape_misc_stats()
    if not df_misc.empty:
        load_dataframe(df_misc, "raw", "fbref_misc_stats")

    # 6. Fixtures
    df_fixtures = scrape_fixtures()
    if not df_fixtures.empty:
        load_dataframe(df_fixtures, "raw", "fbref_fixtures")

    print("\n✅ FBref: extração concluída.")
    print("   Tabelas criadas no schema raw:")
    print("   - fbref_standard_stats")
    print("   - fbref_shooting_stats")
    print("   - fbref_passing_stats")
    print("   - fbref_possession_stats")
    print("   - fbref_misc_stats")
    print("   - fbref_fixtures")


if __name__ == "__main__":
    run_all()
