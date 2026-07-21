"""
Gera heatmap de posicionamento de jogador usando dados StatsBomb.
Salva a imagem como PNG.

Uso: python visualizations/heatmap_player.py
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
from mplsoccer import Pitch
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()


def get_engine():
    u = os.getenv("POSTGRES_USER")
    p = os.getenv("POSTGRES_PASSWORD")
    h = os.getenv("POSTGRES_HOST", "localhost")
    d = os.getenv("POSTGRES_DB")
    return create_engine(f"postgresql+psycopg2://{u}:{p}@{h}:5432/{d}")


def get_player_events(player_name: str) -> pd.DataFrame:
    engine = get_engine()
    query = text("""
        SELECT
            (location::json->>0)::float  AS x,
            (location::json->>1)::float  AS y,
            type                        AS event_type
        FROM raw.statsbomb_events
        WHERE player LIKE :player
          AND location IS NOT NULL
          AND location != 'nan'
    """)
    df = pd.read_sql(query, engine, params={"player": f"%{player_name}%"})
    return df


def plot_heatmap(player_name: str = "Messi"):
    print(f"📊 Gerando heatmap para: {player_name}")
    df = get_player_events(player_name)

    if df.empty:
        print(f"  ⚠️  Nenhum evento encontrado para '{player_name}'")
        return

    pitch = Pitch(
        pitch_type="statsbomb",
        pitch_color="#0d1b2a",
        line_color="#ffffff",
        line_zorder=2,
    )

    fig, ax = pitch.draw(figsize=(12, 8))
    fig.set_facecolor("#0d1b2a")

    pitch.kdeplot(
        df["x"], df["y"],
        ax=ax,
        cmap="hot",
        fill=True,
        levels=100,
        alpha=0.7,
    )

    ax.set_title(
        f"Mapa de calor — {player_name} | Copa 2022",
        color="white", fontsize=16, pad=15
    )

    output_path = f"visualizations/heatmap_{player_name.replace(' ', '_').lower()}.png"
    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="#0d1b2a")
    plt.close()
    print(f"  ✅ Salvo em: {output_path}")


if __name__ == "__main__":
    plot_heatmap("Messi")
