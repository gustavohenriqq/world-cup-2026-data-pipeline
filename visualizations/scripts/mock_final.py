# -*- coding: utf-8 -*-
import math
from playwright.sync_api import sync_playwright

GOLD, GOLD_L, BLUE, BLUE_L = "#C98500", "#F0B542", "#3987E5", "#5BA3F5"

ESP_FLAG = "https://flagcdn.com/w320/es.png"
ARG_FLAG = "https://flagcdn.com/w320/ar.png"

STATS = [
    ("Posse de bola",     65.1, 34.9, "pct"),
    ("Finalizações",      20,   2,    "int"),
    ("Chutes no alvo",    12,   0,    "int"),
    ("Passes",            853,  464,  "int"),
    ("Precisão de passe", 89.4, 76.9, "pct"),
    ("Escanteios",        9,    4,    "int"),
    ("Faltas",            21,   25,   "int"),
    ("Cartões amarelos",  0,    4,    "int"),
]

# tipo: 'y' amarelo, 'r' vermelho, 'g' gol | iso da bandeira
TIMELINE = [
    ("41'",    "y", "Cartão amarelo",  "Lisandro Martínez",   "ar", False),
    ("52'",    "y", "Cartão amarelo",  "Leandro Paredes",     "ar", False),
    ("82'",    "y", "Cartão amarelo",  "Enzo Fernández",      "ar", False),
    ("90'+2'", "y", "Cartão amarelo",  "Cristian Romero",     "ar", False),
    ("90'+3'", "r", "Cartão vermelho", "Enzo Fernández",      "ar", False),
    ("106'",   "g", "GOL",             "Ferran Torres",       "es", True),
    ("111'",   "y", "Cartão amarelo",  "Alexis Mac Allister", "ar", False),
]

BALL = ('<svg width="17" height="17" viewBox="0 0 32 32" style="vertical-align:middle">'
        '<circle cx="16" cy="16" r="15" fill="#fff" stroke="#0A0E1A" stroke-width="1.4"/>'
        '<polygon points="16,8.5 20.8,12 19,17.6 13,17.6 11.2,12" fill="#0A0E1A"/>'
        '<path d="M16 3.5 L16 8.5 M28 12 L20.8 12 M23.6 25 L19 17.6 M8.4 25 L13 17.6 M4 12 L11.2 12"'
        ' stroke="#0A0E1A" stroke-width="1.1" fill="none"/></svg>')

def card_icon(kind):
    col = "#FBBF24" if kind == "y" else "#EF4444"
    return (f'<span style="display:inline-block;width:12px;height:16px;border-radius:2.5px;'
            f'background:{col};box-shadow:0 2px 6px {col}66;vertical-align:middle"></span>')

def event_icon(kind):
    return BALL if kind == "g" else card_icon(kind)

def fmt(v, kind):
    return (f"{v:.1f}".replace(".", ",") + "%") if kind == "pct" else str(int(v))

def cmp_rows():
    out = ""
    for label, e, a, kind in STATS:
        mx = max(e, a) or 1
        we, wa = e / mx * 100, a / mx * 100
        e_win, a_win = e > a, a > e
        e_fill = f"linear-gradient(90deg,{GOLD},{GOLD_L})" if e_win else "#3a4259"
        a_fill = f"linear-gradient(90deg,{BLUE_L},{BLUE})" if a_win else "#3a4259"
        out += (
            f'<div class="cmp">'
            f'<span class="cv" style="color:{"#fff" if e_win else "#7a839a"}">{fmt(e,kind)}</span>'
            f'<div class="barL"><span class="fi" style="width:{we:.0f}%;background:{e_fill}"></span></div>'
            f'<span class="cn">{label}</span>'
            f'<div class="barR"><span class="fi" style="width:{wa:.0f}%;background:{a_fill}"></span></div>'
            f'<span class="cv r" style="color:{"#fff" if a_win else "#7a839a"}">{fmt(a,kind)}</span>'
            f'</div>'
        )
    return out

def donut():
    r = 82
    C = 2 * math.pi * r
    esp = 65.1
    seg_e = C * esp / 100
    return f'''
    <svg width="232" height="232" viewBox="0 0 232 232">
      <defs>
        <linearGradient id="gg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="{GOLD_L}"/><stop offset="1" stop-color="{GOLD}"/>
        </linearGradient>
        <linearGradient id="bg2" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stop-color="{BLUE_L}"/><stop offset="1" stop-color="{BLUE}"/>
        </linearGradient>
        <filter id="glow"><feGaussianBlur stdDeviation="3" result="b"/>
          <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      </defs>
      <circle cx="116" cy="116" r="{r}" fill="none" stroke="#0d1424" stroke-width="24"/>
      <circle cx="116" cy="116" r="{r}" fill="none" stroke="url(#bg2)" stroke-width="24"
              stroke-dasharray="{C:.1f}" transform="rotate(-90 116 116)"/>
      <circle cx="116" cy="116" r="{r}" fill="none" stroke="url(#gg)" stroke-width="24"
              stroke-linecap="round" filter="url(#glow)"
              stroke-dasharray="{seg_e:.1f} {C-seg_e:.1f}" transform="rotate(-90 116 116)"/>
      <text x="116" y="108" text-anchor="middle" fill="#fff" font-size="40" font-weight="800" font-family="Archivo">65%</text>
      <text x="116" y="132" text-anchor="middle" fill="#8b93a7" font-size="13" letter-spacing="1">POSSE ESPANHA</text>
    </svg>'''

def timeline_rows():
    out = ""
    for minuto, kind, ev, jog, iso, is_goal in TIMELINE:
        cls = "tl goal" if is_goal else "tl"
        flag = f'<img class="fl" src="https://flagcdn.com/w40/{iso}.png">'
        out += (f'<div class="{cls}"><span class="min">{minuto}</span>'
                f'<span class="ico">{event_icon(kind)}</span>'
                f'<span class="ev">{ev}</span>'
                f'<span class="jog">{flag}{jog}</span></div>')
    return out

CSS = f'''
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800;900&family=Inter:wght@400;500;600;700&display=swap');
*{{margin:0;padding:0;box-sizing:border-box;font-family:"Inter",system-ui,sans-serif;}}
body{{width:1600px;background:#080B15;}}
.wrap{{position:relative;padding:0 0 30px;overflow:hidden;
  background:
    radial-gradient(1100px 420px at 15% -8%, rgba(201,133,0,.20), transparent 60%),
    radial-gradient(900px 380px at 88% -6%, rgba(57,135,229,.14), transparent 60%),
    #080B15;}}
.grid{{position:absolute;inset:0;background-image:
  linear-gradient(rgba(148,163,184,.04) 1px,transparent 1px),
  linear-gradient(90deg, rgba(148,163,184,.04) 1px,transparent 1px);background-size:52px 52px;
  -webkit-mask-image:linear-gradient(#000,transparent 70%);}}
.inner{{position:relative;padding:44px 52px 0;}}

/* header */
.k{{color:{GOLD_L};font-size:14px;font-weight:700;letter-spacing:6px;margin-bottom:10px;font-family:"Archivo";}}
h1{{font-family:"Archivo";font-size:60px;font-weight:900;color:#fff;line-height:1.02;letter-spacing:-1px;
  text-shadow:0 4px 40px rgba(201,133,0,.25);}}
h1 .em{{background:linear-gradient(90deg,{GOLD_L},{GOLD});-webkit-background-clip:text;background-clip:text;color:transparent;}}
.sub{{color:#9aa3b8;font-size:15.5px;margin-top:14px;font-weight:500;}}
.rule{{width:120px;height:5px;border-radius:3px;margin:22px 0 26px;
  background:linear-gradient(90deg,{GOLD},{GOLD_L},transparent);}}

.panel{{position:relative;border-radius:20px;padding:26px 30px;
  background:linear-gradient(158deg, rgba(28,38,62,.92), rgba(15,22,38,.92));
  border:1px solid rgba(255,255,255,.07);
  box-shadow:0 24px 60px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05);}}

/* HERO score */
.hero{{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:30px;margin-bottom:22px;padding:34px 48px;}}
.champbadge{{position:absolute;top:16px;left:50%;transform:translateX(-50%);
  color:#0A0E1A;background:linear-gradient(90deg,{GOLD},{GOLD_L});
  font-family:"Archivo";font-size:12px;font-weight:800;letter-spacing:3px;
  padding:6px 20px;border-radius:20px;box-shadow:0 6px 22px rgba(201,133,0,.5);}}
.team{{display:flex;flex-direction:column;align-items:center;gap:16px;}}
.team.esp{{position:relative;}}
.team.esp::before{{content:"";position:absolute;inset:-30px -20px;border-radius:50%;
  background:radial-gradient(circle, rgba(201,133,0,.30), transparent 68%);z-index:0;}}
.team img{{width:120px;border-radius:8px;position:relative;z-index:1;
  box-shadow:0 10px 34px rgba(0,0,0,.6);border:1px solid rgba(255,255,255,.14);}}
.team .nm{{font-family:"Archivo";font-size:26px;font-weight:800;color:#fff;letter-spacing:1px;position:relative;z-index:1;}}
.scoreblk{{display:flex;flex-direction:column;align-items:center;gap:16px;}}
.score{{display:flex;align-items:center;gap:22px;}}
.sc{{font-family:"Archivo";font-size:110px;font-weight:900;line-height:.9;
  width:130px;height:150px;display:flex;align-items:center;justify-content:center;border-radius:18px;
  background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.08);}}
.sc.win{{color:{GOLD_L};background:linear-gradient(160deg, rgba(201,133,0,.18), rgba(201,133,0,.02));
  border-color:rgba(201,133,0,.4);box-shadow:0 0 40px rgba(201,133,0,.25), inset 0 0 30px rgba(201,133,0,.08);}}
.sc.lose{{color:#e6e9f0;}}
.xx{{font-family:"Archivo";font-size:30px;color:#5b6577;font-weight:700;}}
.scorer{{display:flex;gap:26px;color:#c8cfdd;font-size:15px;font-weight:600;align-items:center;}}
.scorer b{{color:{GOLD_L};}}

/* GRID */
.cols{{display:grid;grid-template-columns:1fr 470px;gap:22px;align-items:start;}}
.panel h3{{font-family:"Archivo";color:#fff;font-size:18px;font-weight:800;margin-bottom:20px;
  display:flex;justify-content:space-between;align-items:baseline;}}
.panel h3 small{{color:#8b93a7;font-weight:500;font-size:12.5px;font-family:"Inter";}}

.cmp{{display:grid;grid-template-columns:58px 1fr 164px 1fr 58px;align-items:center;gap:14px;margin-bottom:17px;}}
.cv{{font-size:18px;font-weight:800;text-align:right;font-family:"Archivo";}}
.cv.r{{text-align:left;}}
.cn{{text-align:center;color:#aeb6c8;font-size:12.5px;font-weight:600;text-transform:uppercase;letter-spacing:.6px;}}
.barL,.barR{{height:18px;background:#0d1424;border-radius:5px;overflow:hidden;position:relative;
  box-shadow:inset 0 1px 3px rgba(0,0,0,.5);}}
.barL .fi{{position:absolute;right:0;height:18px;border-radius:5px;box-shadow:0 0 12px rgba(201,133,0,.3);}}
.barR .fi{{position:absolute;left:0;height:18px;border-radius:5px;}}
.legend{{display:flex;gap:26px;justify-content:center;margin-top:16px;padding-top:16px;
  border-top:1px solid rgba(255,255,255,.07);font-size:13.5px;}}
.legend span{{color:#c3c2b7;display:flex;align-items:center;gap:8px;font-weight:600;}}
.dot{{width:13px;height:13px;border-radius:4px;display:inline-block;}}

.donutwrap{{display:flex;justify-content:center;margin:2px 0 4px;}}

.tl{{display:grid;grid-template-columns:54px 24px 130px 1fr;align-items:center;gap:9px;
  padding:9px 12px;border-radius:9px;font-size:13px;margin-bottom:2px;}}
.tl:nth-child(even){{background:rgba(255,255,255,.02);}}
.tl.goal{{background:linear-gradient(90deg, rgba(201,133,0,.20), rgba(201,133,0,.04));
  border:1px solid rgba(201,133,0,.45);box-shadow:0 0 20px rgba(201,133,0,.12);}}
.tl .min{{color:#8b93a7;font-weight:700;font-family:"Archivo";}}
.tl .ico{{display:flex;align-items:center;}}
.tl .ev{{color:#c3c2b7;font-weight:600;}}
.tl .jog{{color:#e6e9f0;text-align:right;font-weight:500;display:flex;align-items:center;justify-content:flex-end;gap:8px;}}
.tl .fl{{width:22px;border-radius:3px;box-shadow:0 1px 4px rgba(0,0,0,.5);}}
.tl.goal .ev,.tl.goal .jog{{color:#fff;font-weight:800;}}

.story{{margin-top:22px;position:relative;padding:22px 28px 22px 30px;border-radius:16px;
  background:linear-gradient(158deg, rgba(28,38,62,.7), rgba(15,22,38,.7));
  border:1px solid rgba(255,255,255,.07);border-left:4px solid {GOLD};
  color:#c3c2b7;font-size:14.5px;line-height:1.6;}}
.story b{{color:#fff;}}
.story .qt{{font-family:"Archivo";color:{GOLD};font-size:15px;font-weight:800;
  display:block;margin-bottom:8px;letter-spacing:1px;}}

.foot{{display:flex;justify-content:space-between;align-items:center;margin-top:26px;
  padding:0 4px;color:#5b6577;font-size:12.5px;font-weight:500;}}
.foot b{{color:#8b93a7;font-weight:700;}}
'''

HTML = f'''<!DOCTYPE html><html><head><meta charset="UTF-8"><style>{CSS}</style></head>
<body><div class="wrap"><div class="grid"></div><div class="inner">

  <div class="k">A FINAL · COPA DO MUNDO 2026</div>
  <h1>Espanha conquista o mundo <span class="em">em Nova York</span></h1>
  <div class="sub">MetLife Stadium · East Rutherford, Nova Jersey&nbsp;&nbsp;·&nbsp;&nbsp;80.663 presentes&nbsp;&nbsp;·&nbsp;&nbsp;19 de julho de 2026</div>
  <div class="rule"></div>

  <div class="panel hero">
    <div class="champbadge">🏆 CAMPEÃ MUNDIAL</div>
    <div class="team esp"><img src="{ESP_FLAG}"><div class="nm">ESPANHA</div></div>
    <div class="scoreblk">
      <div class="score"><span class="sc win">1</span><span class="xx">×</span><span class="sc lose">0</span></div>
      <div class="scorer"><span>{BALL} <b>Ferran Torres</b> · 106'</span><span>{card_icon("r")} <b>Enzo Fernández</b> · 90'+3'</span></div>
    </div>
    <div class="team"><img src="{ARG_FLAG}"><div class="nm">ARGENTINA</div></div>
  </div>

  <div class="cols">
    <div class="panel">
      <h3>Comparação da partida <small>Espanha × Argentina</small></h3>
      {cmp_rows()}
      <div class="legend">
        <span><i class="dot" style="background:linear-gradient(90deg,{GOLD},{GOLD_L})"></i>Espanha</span>
        <span><i class="dot" style="background:linear-gradient(90deg,{BLUE_L},{BLUE})"></i>Argentina</span>
      </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:22px;">
      <div class="panel">
        <h3>Posse de bola</h3>
        <div class="donutwrap">{donut()}</div>
        <div class="legend">
          <span><i class="dot" style="background:linear-gradient(90deg,{GOLD},{GOLD_L})"></i>Espanha 65,1%</span>
          <span><i class="dot" style="background:linear-gradient(90deg,{BLUE_L},{BLUE})"></i>Argentina 34,9%</span>
        </div>
      </div>
      <div class="panel">
        <h3>Linha do tempo</h3>
        {timeline_rows()}
      </div>
    </div>
  </div>

  <div class="story">
    <span class="qt">A HISTÓRIA DO JOGO</span>
    A Espanha conquistou o mundo com autoridade: impôs seu jogo de posse (<b>65%</b>), criou
    <b>12 chances no alvo</b> e nunca deixou a Argentina respirar. A albiceleste resistiu com uma defesa
    heroica e <b>11 defesas do goleiro</b>, mas ruiu após a expulsão de Enzo Fernández. Coube a
    <b>Ferran Torres</b>, aos 106' da prorrogação, escrever o nome da Espanha na história.
  </div>

  <div class="foot">
    <span><b>DADOS:</b> ESPN · football-data.org · Copa do Mundo 2026</span>
    <span>Data pipeline &amp; dashboard · Gustavo Henrique</span>
  </div>

</div></div></body></html>'''

OUT = "C:/Users/Dell/Downloads/world-cup-2026/visualizations/mockups/mockup_final_2026.png"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1600, "height": 1100}, device_scale_factor=2)
    pg.set_content(HTML)
    pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(900)
    pg.screenshot(path=OUT, full_page=True)
    b.close()
print("ok ->", OUT)
