"""
Extrai partidas e estatísticas detalhadas da Copa 2026 via API pública da ESPN.

Por que esta fonte:
- É o único caminho GRATUITO que encontramos com estatísticas por partida da
  Copa 2026 (posse, finalizações, passes, desarmes, etc. — 28 métricas por time).
- FBref não publicou xG/passing de 2026; API-Football free não libera a temporada;
  Opta é paga. A ESPN expõe esses endpoints publicamente, sem autenticação.

Observações de uso responsável:
- É uma API pública mas NÃO oficialmente documentada — pode mudar sem aviso.
- Usamos delay entre requisições e rodamos sob demanda (não em loop contínuo).

Endpoints:
  /scoreboard?dates=YYYYMMDD  → partidas do dia (placar, estádio, público)
  /summary?event=<id>         → 28 estatísticas por time + eventos do jogo

Uso: python extraction/espn_api.py
"""
import time
from datetime import date, timedelta

import pandas as pd
import requests

from loader import load_dataframe

BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; wc2026-portfolio/1.0)"}

# Janela do torneio
START_DATE = date(2026, 6, 11)
END_DATE   = date(2026, 7, 19)
DELAY      = 0.4   # segundos entre requisições (educado com a API)


def _get(path: str, **params) -> dict:
    """GET com retry simples."""
    for tentativa in range(3):
        try:
            r = requests.get(f"{BASE}/{path}", params=params,
                             headers=HEADERS, timeout=20)
            if r.status_code == 200:
                return r.json()
            print(f"    ⚠️  status {r.status_code} em {path} {params}")
        except Exception as e:
            print(f"    ⚠️  erro de conexão ({e}); tentando de novo...")
        time.sleep(1.5)
    return {}


def extract_matches() -> pd.DataFrame:
    """Percorre os dias do torneio e coleta as partidas (1 linha por jogo)."""
    print("📥 ESPN — partidas da Copa 2026...")
    rows, d = [], START_DATE
    while d <= END_DATE:
        data = _get("scoreboard", dates=d.strftime("%Y%m%d"))
        for e in data.get("events", []):
            comp = e["competitions"][0]
            home = next(c for c in comp["competitors"] if c["homeAway"] == "home")
            away = next(c for c in comp["competitors"] if c["homeAway"] == "away")
            rows.append({
                "match_id":    int(e["id"]),
                "match_date":  e["date"][:10],
                "stage_note":  comp.get("altGameNote"),
                "status":      comp["status"]["type"]["detail"],
                "completed":   comp["status"]["type"]["completed"],
                "venue":       (comp.get("venue") or {}).get("fullName"),
                "city":        ((comp.get("venue") or {}).get("address") or {}).get("city"),
                "attendance":  comp.get("attendance"),
                "home_team":   home["team"]["displayName"],
                "away_team":   away["team"]["displayName"],
                "home_score":  int(home.get("score") or 0),
                "away_score":  int(away.get("score") or 0),
                "home_logo":   home["team"].get("logo"),
                "away_logo":   away["team"].get("logo"),
                "loaded_at":   pd.Timestamp.now(),
            })
        print(f"  {d} → {len(data.get('events', []))} jogo(s)")
        d += timedelta(days=1)
        time.sleep(DELAY)

    df = pd.DataFrame(rows)
    if not df.empty:
        load_dataframe(df, "raw", "espn_matches")
    return df


def extract_team_stats(matches: pd.DataFrame) -> pd.DataFrame:
    """Para cada partida, puxa as 28 estatísticas de cada time (1 linha por time/jogo)."""
    print("\n📥 ESPN — estatísticas por time (pode levar ~1 min)...")
    rows = []
    ids = matches["match_id"].tolist()
    for i, mid in enumerate(ids, 1):
        s = _get("summary", event=mid)
        for t in (s.get("boxscore") or {}).get("teams", []):
            stats = {x["name"]: x.get("displayValue") for x in t.get("statistics", [])}
            rows.append({
                "match_id":   int(mid),
                "team":       t["team"]["displayName"],
                "home_away":  t.get("homeAway"),
                **stats,
                "loaded_at":  pd.Timestamp.now(),
            })
        if i % 20 == 0:
            print(f"  {i}/{len(ids)} partidas...")
        time.sleep(DELAY)

    df = pd.DataFrame(rows)
    if not df.empty:
        load_dataframe(df, "raw", "espn_team_match_stats")
    return df


def extract_events(matches: pd.DataFrame) -> pd.DataFrame:
    """Gols e cartões de cada partida (timeline)."""
    print("\n📥 ESPN — eventos (gols e cartões)...")
    rows = []
    for mid in matches["match_id"].tolist():
        s = _get("summary", event=mid)
        for ev in (s.get("keyEvents") or []):
            tipo = (ev.get("type") or {}).get("text")
            if tipo not in ("Goal", "Yellow Card", "Red Card", "Own Goal", "Penalty - Scored"):
                continue
            # o jogador vem em participants[0].athlete
            part = (ev.get("participants") or [{}])[0]
            ath = part.get("athlete") or {}
            rows.append({
                "match_id":    int(mid),
                "minute":      (ev.get("clock") or {}).get("displayValue"),
                "period":      (ev.get("period") or {}).get("number"),
                "event_type":  tipo,
                "player":      ath.get("displayName"),
                "team":        (ev.get("team") or {}).get("displayName"),
                "description": ev.get("text"),
                "scoring":     ev.get("scoringPlay", False),
                "loaded_at":   pd.Timestamp.now(),
            })
        time.sleep(DELAY)

    df = pd.DataFrame(rows)
    if not df.empty:
        load_dataframe(df, "raw", "espn_match_events")
    return df


def extract_player_stats(matches: pd.DataFrame) -> pd.DataFrame:
    """Estatísticas por JOGADOR por partida (inclui goleiros: defesas, gols sofridos)."""
    print("\n📥 ESPN — estatísticas por jogador...")
    rows = []
    ids = matches["match_id"].tolist()
    for i, mid in enumerate(ids, 1):
        s = _get("summary", event=mid)
        for side in (s.get("rosters") or []):
            team = side.get("team", {}).get("displayName")
            for p in (side.get("roster") or []):
                ath = p.get("athlete") or {}
                stats = {x["name"]: x.get("displayValue") for x in (p.get("stats") or [])}
                rows.append({
                    "match_id":  int(mid),
                    "team":      team,
                    "player":    ath.get("displayName"),
                    "position":  (p.get("position") or {}).get("abbreviation"),
                    "starter":   p.get("starter"),
                    **stats,
                    "loaded_at": pd.Timestamp.now(),
                })
        if i % 25 == 0:
            print(f"  {i}/{len(ids)} partidas...")
        time.sleep(DELAY)

    df = pd.DataFrame(rows)
    if not df.empty:
        load_dataframe(df, "raw", "espn_player_match_stats")
    return df


def run():
    print("=" * 55)
    print("📡 ESPN API — Copa do Mundo 2026")
    print("=" * 55)
    matches = extract_matches()
    if matches.empty:
        print("❌ Nenhuma partida encontrada.")
        return
    played = matches[matches["completed"] == True]  # noqa: E712
    print(f"\n  {len(matches)} partidas ({len(played)} encerradas)")
    extract_team_stats(played)
    extract_events(played)
    print("\n✅ ESPN: extração concluída.")


if __name__ == "__main__":
    run()
