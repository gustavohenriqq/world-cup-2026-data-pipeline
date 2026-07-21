"""
Mapa de chutes de uma partida (StatsBomb — Copa 2022).
Cada chute vira um círculo posicionado no campo, com tamanho proporcional ao xG
e cor pelo desfecho (gol / no alvo / para fora). Salva PNG.

Uso: python visualizations/shot_map.py
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
from mplsoccer import Pitch
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

# Paleta do projeto
BG    = "#0A0E1A"
LINE  = "#3d4a63"
GOLD  = "#C98500"
AQUA  = "#199E70"
MUTED = "#5b6577"
TEXT  = "#FFFFFF"
SEC   = "#C3C2B7"


def get_engine():
    u = os.getenv("POSTGRES_USER")
    p = os.getenv("POSTGRES_PASSWORD")
    h = os.getenv("POSTGRES_HOST", "localhost")
    d = os.getenv("POSTGRES_DB")
    return create_engine(f"postgresql+psycopg2://{u}:{p}@{h}:5432/{d}")


def get_shots(match_id: int) -> pd.DataFrame:
    """Chutes da partida, sem a disputa de pênaltis (period <= 4)."""
    query = text("""
        SELECT
            team,
            player,
            minute,
            shot_outcome,
            shot_statsbomb_xg::float                   AS xg,
            (location::json->>0)::float                AS x,
            (location::json->>1)::float                AS y
        FROM raw.statsbomb_events
        WHERE match_id = :m
          AND type = 'Shot'
          AND period::int <= 4
          AND location IS NOT NULL
          AND location <> 'nan'
    """)
    return pd.read_sql(query, get_engine(), params={"m": match_id})


def plot_shot_map(match_id: int = 3869685, home: str = "Argentina", away: str = "France"):
    print(f"📊 Mapa de chutes — partida {match_id}")
    df = get_shots(match_id)
    if df.empty:
        print("  ⚠️  Nenhum chute encontrado.")
        return

    pitch = Pitch(pitch_type="statsbomb", pitch_color=BG,
                  line_color=LINE, linewidth=1.4, line_zorder=2)
    fig, ax = pitch.draw(figsize=(15, 9.5))
    fig.set_facecolor(BG)

    # espelha o mandante para ele atacar da esquerda p/ direita (visitante fica à direita)
    for team, mirror in [(home, True), (away, False)]:
        t = df[df["team"] == team]
        for r in t.itertuples():
            # StatsBomb sempre ataca para a direita; espelhamos um time
            x, y = (120 - r.x, 80 - r.y) if mirror else (r.x, r.y)
            xg = r.xg if pd.notna(r.xg) else 0.02
            size = 180 + xg * 2600                       # área ∝ xG
            if r.shot_outcome == "Goal":
                face, edge, lw, z = GOLD, "#FFFFFF", 2.0, 5
            elif r.shot_outcome == "Saved":
                face, edge, lw, z = AQUA, BG, 1.2, 4
            else:
                face, edge, lw, z = MUTED, BG, 1.0, 3
            ax.scatter(x, y, s=size, color=face, edgecolors=edge,
                       linewidth=lw, alpha=0.88, zorder=z)

    # Placar e xG por time
    agg = df.groupby("team").agg(gols=("shot_outcome", lambda s: (s == "Goal").sum()),
                                 chutes=("shot_outcome", "size"),
                                 xg=("xg", "sum"))
    hg, ag = int(agg.loc[home, "gols"]), int(agg.loc[away, "gols"])

    fig.text(0.5, 0.965, f"{home}  {hg} × {ag}  {away}", color=TEXT,
             fontsize=25, fontweight="bold", ha="center")
    fig.text(0.5, 0.925, "Mapa de Chutes · Copa do Mundo 2022 · tamanho do círculo = xG",
             color=SEC, fontsize=12.5, ha="center")

    for side, team, xpos in [("l", home, 0.20), ("r", away, 0.80)]:
        a = agg.loc[team]
        fig.text(xpos, 0.075, team, color=TEXT, fontsize=15,
                 fontweight="bold", ha="center")
        fig.text(xpos, 0.037, f"{int(a.chutes)} chutes   ·   xG {a.xg:.2f}",
                 color=SEC, fontsize=12, ha="center")

    # Legenda (bolinha + rótulo lado a lado)
    for i, (lbl, col) in enumerate([("Gol", GOLD), ("No alvo", AQUA), ("Para fora", MUTED)]):
        x0 = 0.40 + i * 0.09
        fig.text(x0, 0.045, "●", color=col, fontsize=16, ha="center", va="center")
        fig.text(x0 + 0.016, 0.045, lbl, color=SEC, fontsize=11, ha="left", va="center")

    out = f"visualizations/shot_map_{match_id}.png"
    plt.savefig(out, dpi=150, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"  ✅ Salvo em: {out}")


if __name__ == "__main__":
    # Final da Copa 2022 — Argentina 3x3 França
    plot_shot_map(3869685, home="Argentina", away="France")
