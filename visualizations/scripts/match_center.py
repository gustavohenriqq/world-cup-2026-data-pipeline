"""
Comparativo "cara a cara" de qualquer partida da Copa 2026 (dados ESPN).
Lê marts.fct_match_center e gera o gráfico estilo match centre.

Uso:  python visualizations/match_center.py            (final 2026)
      python visualizations/match_center.py 760517     (outro match_id)
"""
import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

BG   = "#0A0E1A"
HOME = "#3987E5"
AWAY = "#E66767"
TEXT = "#FFFFFF"
SEC  = "#C3C2B7"


def get_engine():
    u = os.getenv("POSTGRES_USER"); p = os.getenv("POSTGRES_PASSWORD")
    h = os.getenv("POSTGRES_HOST", "localhost"); d = os.getenv("POSTGRES_DB")
    return create_engine(f"postgresql+psycopg2://{u}:{p}@{h}:5432/{d}")


def plot_match(match_id: int | None = None):
    eng = get_engine()
    if match_id is None:  # padrão: a final
        match_id = pd.read_sql(text(
            "select match_id from marts.fct_match_center "
            "where fase ilike '%%Final%%' and fase not ilike '%%Semi%%' "
            "and fase not ilike '%%3rd%%' order by match_date desc limit 1"), eng).iloc[0, 0]

    df = pd.read_sql(text("select * from marts.fct_match_center where match_id = :m"),
                     eng, params={"m": int(match_id)})
    if df.empty:
        print(f"  ⚠️  Partida {match_id} não encontrada."); return

    h = df[df["home_away"] == "home"].iloc[0]
    a = df[df["home_away"] == "away"].iloc[0]

    stats = [
        ("Gols",              h.gols,               a.gols,               ""),
        ("Posse de bola",     h.posse_pct,          a.posse_pct,          "%"),
        ("Finalizações",      h.chutes,             a.chutes,             ""),
        ("No alvo",           h.chutes_no_alvo,     a.chutes_no_alvo,     ""),
        ("Precisão de passe", h.precisao_passe_pct, a.precisao_passe_pct, "%"),
        ("Escanteios",        h.escanteios,         a.escanteios,         ""),
        ("Desarmes",          h.desarmes,           a.desarmes,           ""),
        ("Faltas",            h.faltas,             a.faltas,             ""),
    ]

    fig, ax = plt.subplots(figsize=(11, 9))
    fig.set_facecolor(BG); ax.set_facecolor(BG)
    ax.set_xlim(0, 1); ax.set_ylim(0, len(stats)); ax.axis("off")

    fig.text(0.5, 0.962, f"{h.team_pt}  {int(h.gols)} × {int(a.gols)}  {a.team_pt}",
             color=TEXT, fontsize=22, fontweight="bold", ha="center")
    sub = f"{h.fase} · Copa do Mundo 2026 · {h.estadio}"
    if pd.notna(h.publico):
        sub += f" · {int(h.publico):,} torcedores".replace(",", ".")
    fig.text(0.5, 0.928, sub, color=SEC, fontsize=11.5, ha="center")
    fig.text(0.10, 0.892, h.team_pt, color=HOME, fontsize=13, fontweight="bold", ha="left")
    fig.text(0.90, 0.892, a.team_pt, color=AWAY, fontsize=13, fontweight="bold", ha="right")

    BAR_L, BAR_R = 0.13, 0.87
    for i, (label, hv, av, suf) in enumerate(stats):
        y = len(stats) - i - 0.62
        hv_f, av_f = float(hv or 0), float(av or 0)
        total = hv_f + av_f if (hv_f + av_f) else 1
        split = BAR_L + (BAR_R - BAR_L) * (hv_f / total)

        ax.text(0.5, y + 0.42, label, color=SEC, fontsize=11.5, ha="center", va="center")
        ax.barh(y, split - BAR_L, left=BAR_L, height=0.30, color=HOME,
                edgecolor=BG, linewidth=1.4)
        ax.barh(y, BAR_R - split, left=split, height=0.30, color=AWAY,
                edgecolor=BG, linewidth=1.4)
        fmt = lambda v: (f"{v:.1f}%" if suf == "%" else f"{int(v)}")
        ax.text(BAR_L - 0.02, y, fmt(hv_f), color=TEXT, fontsize=12.5,
                fontweight="bold", ha="right", va="center")
        ax.text(BAR_R + 0.02, y, fmt(av_f), color=TEXT, fontsize=12.5,
                fontweight="bold", ha="left", va="center")

    out = f"visualizations/match_center_{match_id}.png"
    plt.savefig(out, dpi=150, facecolor=BG, bbox_inches="tight")
    plt.close()
    print(f"  ✅ Salvo em: {out}")


if __name__ == "__main__":
    mid = int(sys.argv[1]) if len(sys.argv) > 1 else None
    plot_match(mid)
