"""
Comparativo "cara a cara" de uma partida — barras divididas proporcionalmente
entre os dois times (estilo match centre). Lê marts.fct_final_2022.

Uso: python visualizations/match_comparison.py
"""
import os
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

BG    = "#0A0E1A"
CARD  = "#131A2E"
HOME  = "#3987E5"   # Argentina
AWAY  = "#E66767"   # França
TEXT  = "#FFFFFF"
SEC   = "#C3C2B7"
MUTED = "#5b6577"


def get_engine():
    u = os.getenv("POSTGRES_USER"); p = os.getenv("POSTGRES_PASSWORD")
    h = os.getenv("POSTGRES_HOST", "localhost"); d = os.getenv("POSTGRES_DB")
    return create_engine(f"postgresql+psycopg2://{u}:{p}@{h}:5432/{d}")


def plot_comparison():
    df = pd.read_sql(text("select * from marts.fct_final_2022"), get_engine())
    if df.empty:
        print("  ⚠️  Sem dados em marts.fct_final_2022"); return

    h = df[df["team"] == "Argentina"].iloc[0]
    a = df[df["team"] == "France"].iloc[0]

    # (rótulo, valor casa, valor fora, sufixo)
    stats = [
        ("Gols",              h.gols,               a.gols,               ""),
        ("Posse de bola",     h.posse_pct,          a.posse_pct,          "%"),
        ("Finalizações",      h.chutes,             a.chutes,             ""),
        ("No alvo",           h.chutes_no_alvo,     a.chutes_no_alvo,     ""),
        ("xG (gols esperados)", h.xg,               a.xg,                 ""),
        ("Precisão de passe", h.precisao_passe_pct, a.precisao_passe_pct, "%"),
        ("Faltas",            h.faltas,             a.faltas,             ""),
    ]

    fig, ax = plt.subplots(figsize=(11, 8.2))
    fig.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(0, 1); ax.set_ylim(0, len(stats))
    ax.axis("off")

    # Cabeçalho
    fig.text(0.5, 0.955, f"{h.team_pt}  {int(h.gols)} × {int(a.gols)}  {a.team_pt}",
             color=TEXT, fontsize=22, fontweight="bold", ha="center")
    fig.text(0.5, 0.915, "Final · Copa do Mundo 2022 · fim de jogo",
             color=SEC, fontsize=12, ha="center")
    fig.text(0.10, 0.875, h.team_pt, color=HOME, fontsize=13, fontweight="bold", ha="left")
    fig.text(0.90, 0.875, a.team_pt, color=AWAY, fontsize=13, fontweight="bold", ha="right")

    BAR_L, BAR_R = 0.13, 0.87        # área útil da barra (em fração do eixo)
    for i, (label, hv, av, suf) in enumerate(stats):
        y = len(stats) - i - 0.62
        hv_f, av_f = float(hv), float(av)
        total = hv_f + av_f if (hv_f + av_f) else 1
        frac = hv_f / total
        split = BAR_L + (BAR_R - BAR_L) * frac

        # rótulo da estatística
        ax.text(0.5, y + 0.42, label, color=SEC, fontsize=11.5,
                ha="center", va="center")
        # barras
        ax.barh(y, split - BAR_L, left=BAR_L, height=0.30, color=HOME,
                edgecolor=BG, linewidth=1.4)
        ax.barh(y, BAR_R - split, left=split, height=0.30, color=AWAY,
                edgecolor=BG, linewidth=1.4)
        # valores nas pontas
        fmt = (lambda v: f"{v:.2f}") if label.startswith("xG") else \
              (lambda v: f"{v:.1f}{suf}" if suf == "%" else f"{int(v)}")
        ax.text(BAR_L - 0.02, y, fmt(hv_f), color=TEXT, fontsize=12.5,
                fontweight="bold", ha="right", va="center")
        ax.text(BAR_R + 0.02, y, fmt(av_f), color=TEXT, fontsize=12.5,
                fontweight="bold", ha="left", va="center")

    out = "visualizations/comparativo_final_2022.png"
    plt.savefig(out, dpi=150, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"  ✅ Salvo em: {out}")


if __name__ == "__main__":
    plot_comparison()
