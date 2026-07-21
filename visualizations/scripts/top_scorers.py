"""
Ranking visual de artilheiros da Copa 2026 (dados FBref via marts.fct_player_tournament).
Gera um gráfico de barras horizontal com tema dark. Salva PNG.

Uso: python visualizations/top_scorers.py
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager  # noqa: F401 (garante fontes disponíveis)
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

# Paleta (tema Dark Intelligence)
BG      = "#0a0e27"
EMERALD = "#34d399"
CYAN    = "#22d3ee"
TEXT    = "#e2e8f0"
MUTED   = "#94a3b8"


def get_engine():
    u = os.getenv("POSTGRES_USER")
    p = os.getenv("POSTGRES_PASSWORD")
    h = os.getenv("POSTGRES_HOST", "localhost")
    d = os.getenv("POSTGRES_DB")
    return create_engine(f"postgresql+psycopg2://{u}:{p}@{h}:5432/{d}")


def get_top_scorers(limit: int = 15) -> pd.DataFrame:
    query = text("""
        SELECT player_name, team, goals, assists, shots
        FROM marts.fct_player_tournament
        WHERE goals IS NOT NULL
        ORDER BY goals DESC, assists DESC
        LIMIT :limit
    """)
    return pd.read_sql(query, get_engine(), params={"limit": limit})


def plot_top_scorers(limit: int = 15):
    print(f"📊 Gerando ranking dos {limit} artilheiros da Copa 2026...")
    df = get_top_scorers(limit)
    if df.empty:
        print("  ⚠️  Nenhum dado em marts.fct_player_tournament. Rode o dbt primeiro.")
        return

    df = df.iloc[::-1].reset_index(drop=True)  # maior no topo do gráfico
    labels = [f"{r.player_name}  ({r.team})" for r in df.itertuples()]

    fig, ax = plt.subplots(figsize=(12, 8))
    fig.set_facecolor(BG)
    ax.set_facecolor(BG)

    bars = ax.barh(labels, df["goals"], color=EMERALD, edgecolor=CYAN, linewidth=0.6)

    # Rótulo de gols na ponta de cada barra
    for bar, gols in zip(bars, df["goals"]):
        ax.text(bar.get_width() + 0.08, bar.get_y() + bar.get_height() / 2,
                str(int(gols)), va="center", color=TEXT, fontsize=11, fontweight="bold")

    ax.set_title("Artilheiros — Copa do Mundo 2026", color="white", fontsize=18, pad=16, loc="left")
    ax.set_xlabel("Gols", color=MUTED, fontsize=11)
    ax.tick_params(colors=TEXT, labelsize=10)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="x", color="#1e293b", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.margins(x=0.08)

    output = "visualizations/top_scorers_2026.png"
    plt.tight_layout()
    plt.savefig(output, dpi=150, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"  ✅ Salvo em: {output}")


if __name__ == "__main__":
    plot_top_scorers(15)
