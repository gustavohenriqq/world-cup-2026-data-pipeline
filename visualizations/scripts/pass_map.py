"""
Gera mapa de passes de um time numa partida específica.
Usa dados StatsBomb da Copa 2022.

Uso: python visualizations/pass_map.py
"""
import os
import ast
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


def get_passes(match_id: int, team_name: str) -> pd.DataFrame:
    engine = get_engine()
    query = text("""
        SELECT
            (location::json->>0)::float                AS x,
            (location::json->>1)::float                AS y,
            (pass_end_location::json->>0)::float       AS end_x,
            (pass_end_location::json->>1)::float       AS end_y,
            player,
            pass_outcome
        FROM raw.statsbomb_events
        WHERE type = 'Pass'
          AND match_id = :match_id
          AND team LIKE :team
          AND location IS NOT NULL
          AND location != 'nan'
    """)
    df = pd.read_sql(query, engine, params={
        "match_id": match_id,
        "team": f"%{team_name}%"
    })
    return df


def plot_pass_map(match_id: int = None, team_name: str = "Argentina"):
    # Se não passar match_id, escolhe automaticamente uma partida em que o time jogou
    if match_id is None:
        engine = get_engine()
        result = pd.read_sql(
            text("SELECT match_id FROM raw.statsbomb_events WHERE team LIKE :team LIMIT 1"),
            engine,
            params={"team": f"%{team_name}%"},
        )
        if result.empty:
            print(f"❌ Nenhuma partida encontrada para '{team_name}'. Rode a extração primeiro.")
            return
        match_id = int(result["match_id"].iloc[0])

    print(f"📊 Mapa de passes — {team_name} | Partida {match_id}")
    df = get_passes(match_id, team_name)

    if df.empty:
        print(f"  ⚠️  Nenhum passe encontrado para '{team_name}' na partida {match_id}")
        return

    # Separa passes completos e incompletos
    completed   = df[df["pass_outcome"].isna() | (df["pass_outcome"] == "nan")]
    incomplete  = df[~(df["pass_outcome"].isna() | (df["pass_outcome"] == "nan"))]

    pitch = Pitch(
        pitch_type="statsbomb",
        pitch_color="#1a1a2e",
        line_color="#cccccc",
        line_zorder=2,
    )

    fig, ax = pitch.draw(figsize=(14, 9))
    fig.set_facecolor("#1a1a2e")

    # Passa completos (azul)
    pitch.arrows(
        completed["x"], completed["y"],
        completed["end_x"], completed["end_y"],
        ax=ax, color="#4fc3f7", width=1.5, alpha=0.5,
    )

    # Passes incompletos (vermelho)
    pitch.arrows(
        incomplete["x"], incomplete["y"],
        incomplete["end_x"], incomplete["end_y"],
        ax=ax, color="#ef5350", width=1.5, alpha=0.7,
    )

    ax.set_title(
        f"Mapa de passes — {team_name} | Partida {match_id}",
        color="white", fontsize=15, pad=15
    )

    # Legenda manual
    ax.text(2, 78, f"✦ Completos: {len(completed)}", color="#4fc3f7", fontsize=11)
    ax.text(2, 73, f"✦ Incompletos: {len(incomplete)}", color="#ef5350", fontsize=11)

    output = f"visualizations/passes_{team_name.replace(' ', '_').lower()}_{match_id}.png"
    plt.savefig(output, dpi=150, bbox_inches="tight", facecolor="#1a1a2e")
    plt.close()
    print(f"  ✅ Salvo em: {output}")


if __name__ == "__main__":
    plot_pass_map(team_name="Argentina")
