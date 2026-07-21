# -*- coding: utf-8 -*-
import math
from playwright.sync_api import sync_playwright

GOLD, GOLD_L, BLUE, BLUE_L = "#C98500", "#F0B542", "#3987E5", "#5BA3F5"
ESP_FLAG = "https://flagcdn.com/w320/es.png"
ARG_FLAG = "https://flagcdn.com/w320/ar.png"

STATS = [
    ("Posse de bola", 65.1, 34.9, "pct"), ("Finalizações", 20, 2, "int"),
    ("Chutes no alvo", 12, 0, "int"), ("Passes", 853, 464, "int"),
    ("Precisão de passe", 89.4, 76.9, "pct"), ("Escanteios", 9, 4, "int"),
    ("Faltas", 21, 25, "int"), ("Cartões amarelos", 0, 4, "int"),
]
TIMELINE = [
    ("41'", "y", "Cartão amarelo", "Lisandro Martínez", "ar", False),
    ("52'", "y", "Cartão amarelo", "Leandro Paredes", "ar", False),
    ("82'", "y", "Cartão amarelo", "Enzo Fernández", "ar", False),
    ("90'+2'", "y", "Cartão amarelo", "Cristian Romero", "ar", False),
    ("90'+3'", "r", "Cartão vermelho", "Enzo Fernández", "ar", False),
    ("106'", "g", "GOL", "Ferran Torres", "es", True),
    ("111'", "y", "Cartão amarelo", "Alexis Mac Allister", "ar", False),
]
BALL = ('<svg width="17" height="17" viewBox="0 0 32 32" style="vertical-align:middle">'
        '<circle cx="16" cy="16" r="15" fill="#fff" stroke="#0A0E1A" stroke-width="1.4"/>'
        '<polygon points="16,8.5 20.8,12 19,17.6 13,17.6 11.2,12" fill="#0A0E1A"/>'
        '<path d="M16 3.5 L16 8.5 M28 12 L20.8 12 M23.6 25 L19 17.6 M8.4 25 L13 17.6 M4 12 L11.2 12"'
        ' stroke="#0A0E1A" stroke-width="1.1" fill="none"/></svg>')

def card_icon(k):
    c = "#FBBF24" if k == "y" else "#EF4444"
    return (f'<span style="display:inline-block;width:12px;height:16px;border-radius:2.5px;'
            f'background:{c};box-shadow:0 2px 6px {c}66;vertical-align:middle"></span>')
def eicon(k): return BALL if k == "g" else card_icon(k)
def fmt(v, k): return (f"{v:.1f}".replace(".", ",") + "%") if k == "pct" else str(int(v))

def cmp_rows():
    out = ""
    for label, e, a, k in STATS:
        mx = max(e, a) or 1
        we, wa, ew, aw = e/mx*100, a/mx*100, e > a, a > e
        ef = f"linear-gradient(90deg,{GOLD},{GOLD_L})" if ew else "#3a4259"
        af = f"linear-gradient(90deg,{BLUE_L},{BLUE})" if aw else "#3a4259"
        out += (f'<div class="cmp"><span class="cv" style="color:{"#fff" if ew else "#7a839a"}">{fmt(e,k)}</span>'
                f'<div class="barL"><span class="fi" style="width:{we:.0f}%;background:{ef}"></span></div>'
                f'<span class="cn">{label}</span>'
                f'<div class="barR"><span class="fi" style="width:{wa:.0f}%;background:{af}"></span></div>'
                f'<span class="cv r" style="color:{"#fff" if aw else "#7a839a"}">{fmt(a,k)}</span></div>')
    return out

def donut(sz=240):
    r = 84; C = 2*math.pi*r; seg = C*65.1/100
    return f'''<svg width="{sz}" height="{sz}" viewBox="0 0 232 232">
      <defs><linearGradient id="gg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GOLD_L}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>
      <linearGradient id="bb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE_L}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
      <filter id="gl"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
      <circle cx="116" cy="116" r="{r}" fill="none" stroke="#0d1424" stroke-width="24"/>
      <circle cx="116" cy="116" r="{r}" fill="none" stroke="url(#bb)" stroke-width="24" stroke-dasharray="{C:.1f}" transform="rotate(-90 116 116)"/>
      <circle cx="116" cy="116" r="{r}" fill="none" stroke="url(#gg)" stroke-width="24" stroke-linecap="round" filter="url(#gl)" stroke-dasharray="{seg:.1f} {C-seg:.1f}" transform="rotate(-90 116 116)"/>
      <text x="116" y="108" text-anchor="middle" fill="#fff" font-size="42" font-weight="800" font-family="Archivo">65%</text>
      <text x="116" y="132" text-anchor="middle" fill="#8b93a7" font-size="13" letter-spacing="1">POSSE ESPANHA</text></svg>'''

def tl_rows():
    out = ""
    for m, k, ev, jog, iso, g in TIMELINE:
        fl = f'<img class="fl" src="https://flagcdn.com/w40/{iso}.png">'
        out += (f'<div class="{"tl goal" if g else "tl"}"><span class="min">{m}</span>'
                f'<span class="ico">{eicon(k)}</span><span class="ev">{ev}</span>'
                f'<span class="jog">{fl}{jog}</span></div>')
    return out

CSS = f'''
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@600;700;800;900&family=Inter:wght@400;500;600;700&display=swap');
*{{margin:0;padding:0;box-sizing:border-box;font-family:"Inter",system-ui,sans-serif;}}
.card{{width:1080px;height:1350px;position:relative;overflow:hidden;
  background:radial-gradient(900px 380px at 12% -8%, rgba(201,133,0,.22), transparent 60%),
             radial-gradient(760px 340px at 90% -6%, rgba(57,135,229,.15), transparent 60%),#080B15;}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(rgba(148,163,184,.045) 1px,transparent 1px),
  linear-gradient(90deg, rgba(148,163,184,.045) 1px,transparent 1px);background-size:52px 52px;
  -webkit-mask-image:linear-gradient(#000,transparent 75%);}}
.in{{position:relative;padding:60px 56px;height:100%;display:flex;flex-direction:column;}}
.k{{color:{GOLD_L};font-size:16px;font-weight:700;letter-spacing:6px;font-family:"Archivo";margin-bottom:14px;}}
h1{{font-family:"Archivo";font-weight:900;color:#fff;line-height:1.03;letter-spacing:-1px;}}
h1 .em{{background:linear-gradient(90deg,{GOLD_L},{GOLD});-webkit-background-clip:text;background-clip:text;color:transparent;}}
.sub{{color:#9aa3b8;font-size:17px;margin-top:16px;font-weight:500;line-height:1.5;}}
.rule{{width:120px;height:5px;border-radius:3px;margin:24px 0;background:linear-gradient(90deg,{GOLD},{GOLD_L},transparent);}}
.panel{{position:relative;border-radius:22px;padding:30px 34px;
  background:linear-gradient(158deg, rgba(28,38,62,.92), rgba(15,22,38,.92));
  border:1px solid rgba(255,255,255,.07);box-shadow:0 24px 60px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.05);}}
.ph{{font-family:"Archivo";color:#fff;font-size:24px;font-weight:800;margin-bottom:22px;display:flex;justify-content:space-between;align-items:baseline;}}
.ph small{{color:#8b93a7;font-weight:500;font-size:15px;font-family:"Inter";}}

/* capa */
.hero{{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:20px;padding:44px 30px;}}
.champ{{position:absolute;top:20px;left:50%;transform:translateX(-50%);color:#0A0E1A;
  background:linear-gradient(90deg,{GOLD},{GOLD_L});font-family:"Archivo";font-size:13px;font-weight:800;
  letter-spacing:3px;padding:7px 22px;border-radius:20px;box-shadow:0 6px 22px rgba(201,133,0,.5);white-space:nowrap;}}
.team{{display:flex;flex-direction:column;align-items:center;gap:16px;position:relative;}}
.team.esp::before{{content:"";position:absolute;inset:-26px -14px;border-radius:50%;
  background:radial-gradient(circle, rgba(201,133,0,.32), transparent 68%);z-index:0;}}
.team img{{width:118px;border-radius:8px;position:relative;z-index:1;box-shadow:0 10px 34px rgba(0,0,0,.6);border:1px solid rgba(255,255,255,.14);}}
.team .nm{{font-family:"Archivo";font-size:24px;font-weight:800;color:#fff;letter-spacing:1px;position:relative;z-index:1;}}
.score{{display:flex;align-items:center;gap:14px;}}
.sc{{font-family:"Archivo";font-size:96px;font-weight:900;width:112px;height:132px;display:flex;align-items:center;justify-content:center;
  border-radius:16px;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.08);}}
.sc.win{{color:{GOLD_L};background:linear-gradient(160deg, rgba(201,133,0,.18), rgba(201,133,0,.02));
  border-color:rgba(201,133,0,.4);box-shadow:0 0 40px rgba(201,133,0,.25);}}
.xx{{font-family:"Archivo";font-size:26px;color:#5b6577;font-weight:700;}}
.scorer{{display:flex;flex-direction:column;gap:10px;align-items:center;margin-top:20px;color:#c8cfdd;font-size:16px;font-weight:600;}}
.scorer b{{color:{GOLD_L};}}

/* bars */
.cmp{{display:grid;grid-template-columns:56px 1fr 150px 1fr 56px;align-items:center;gap:12px;margin-bottom:16px;}}
.cv{{font-size:19px;font-weight:800;text-align:right;font-family:"Archivo";}}
.cv.r{{text-align:left;}}
.cn{{text-align:center;color:#aeb6c8;font-size:12.5px;font-weight:600;text-transform:uppercase;letter-spacing:.5px;}}
.barL,.barR{{height:19px;background:#0d1424;border-radius:5px;overflow:hidden;position:relative;box-shadow:inset 0 1px 3px rgba(0,0,0,.5);}}
.barL .fi{{position:absolute;right:0;height:19px;border-radius:5px;}}
.barR .fi{{position:absolute;left:0;height:19px;border-radius:5px;}}
.legend{{display:flex;gap:28px;justify-content:center;margin-top:18px;padding-top:18px;border-top:1px solid rgba(255,255,255,.07);font-size:15px;}}
.legend span{{color:#c3c2b7;display:flex;align-items:center;gap:8px;font-weight:600;}}
.dot{{width:14px;height:14px;border-radius:4px;display:inline-block;}}
.strip{{display:flex;justify-content:space-around;margin-top:22px;}}
.strip .b{{text-align:center;}}
.strip .n{{font-family:"Archivo";font-size:38px;font-weight:900;color:{GOLD_L};}}
.strip .l{{color:#9aa3b8;font-size:13px;font-weight:600;text-transform:uppercase;letter-spacing:.5px;margin-top:4px;}}

/* timeline */
.tl{{display:grid;grid-template-columns:66px 26px 1fr auto;align-items:center;gap:12px;padding:14px 16px;border-radius:11px;font-size:16px;margin-bottom:4px;}}
.tl:nth-child(even){{background:rgba(255,255,255,.02);}}
.tl.goal{{background:linear-gradient(90deg, rgba(201,133,0,.20), rgba(201,133,0,.04));border:1px solid rgba(201,133,0,.45);box-shadow:0 0 20px rgba(201,133,0,.12);}}
.tl .min{{color:#8b93a7;font-weight:700;font-family:"Archivo";}}
.tl .ico{{display:flex;align-items:center;}}
.tl .ev{{color:#c3c2b7;font-weight:600;}}
.tl .jog{{color:#e6e9f0;font-weight:600;display:flex;align-items:center;gap:10px;}}
.tl .fl{{width:26px;border-radius:3px;box-shadow:0 1px 4px rgba(0,0,0,.5);}}
.tl.goal .ev,.tl.goal .jog{{color:#fff;font-weight:800;}}
.story{{margin-top:22px;padding:26px 30px;border-radius:16px;background:linear-gradient(158deg, rgba(28,38,62,.7), rgba(15,22,38,.7));
  border:1px solid rgba(255,255,255,.07);border-left:4px solid {GOLD};color:#c3c2b7;font-size:16.5px;line-height:1.65;}}
.story b{{color:#fff;}}
.story .qt{{font-family:"Archivo";color:{GOLD};font-size:16px;font-weight:800;display:block;margin-bottom:10px;letter-spacing:1px;}}
.mid{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:24px;}}
.foot{{display:flex;justify-content:space-between;align-items:center;color:#5b6577;font-size:14px;font-weight:500;margin-top:24px;}}
.foot b{{color:#8b93a7;font-weight:700;}}
.pageno{{position:absolute;bottom:34px;right:44px;font-family:"Archivo";font-weight:800;color:#3a4259;font-size:15px;letter-spacing:1px;}}
'''

def wrap(header, body, pageno):
    return (f'<!DOCTYPE html><html><head><meta charset="UTF-8"><style>{CSS}</style></head>'
            f'<body><div class="card"><div class="grid"></div><div class="in">'
            f'<div class="top">{header}</div><div class="mid">{body}</div>'
            f'<div class="foot"><span><b>DADOS:</b> ESPN · football-data.org · Copa do Mundo 2026</span>'
            f'<span>Gustavo Henrique</span></div>'
            f'</div><div class="pageno">{pageno}</div></div></body></html>')

CARD1 = wrap(f'''
  <div class="k">A FINAL · COPA DO MUNDO 2026</div>
  <h1 style="font-size:58px;">Espanha conquista <span class="em">o mundo</span></h1>
  <div class="sub">MetLife Stadium · Nova York · 80.663 presentes<br>19 de julho de 2026</div>
  <div class="rule"></div>
''', f'''
  <div class="panel hero">
    <div class="champ">🏆 CAMPEÃ MUNDIAL</div>
    <div class="team esp"><img src="{ESP_FLAG}"><div class="nm">ESPANHA</div></div>
    <div style="display:flex;flex-direction:column;align-items:center;">
      <div class="score"><span class="sc win">1</span><span class="xx">×</span><span class="sc">0</span></div>
    </div>
    <div class="team"><img src="{ARG_FLAG}"><div class="nm">ARGENTINA</div></div>
  </div>
  <div class="scorer"><span>{BALL} <b>Ferran Torres</b> · 106' &nbsp;&nbsp;|&nbsp;&nbsp; {card_icon("r")} <b>Enzo Fernández</b> · 90'+3'</span></div>
''', "01 / 03")

CARD2 = wrap(f'''
  <div class="k">A FINAL · COMPARAÇÃO</div>
  <h1 style="font-size:44px;">Domínio <span class="em">absoluto</span></h1>
  <div class="rule"></div>
''', f'''
  <div class="panel">
    <div class="ph">Espanha × Argentina <small>na final</small></div>
    {cmp_rows()}
    <div class="legend">
      <span><i class="dot" style="background:linear-gradient(90deg,{GOLD},{GOLD_L})"></i>Espanha</span>
      <span><i class="dot" style="background:linear-gradient(90deg,{BLUE_L},{BLUE})"></i>Argentina</span>
    </div>
  </div>
  <div style="display:grid;grid-template-columns:1.15fr 1fr;gap:24px;align-items:stretch;">
    <div class="panel strip" style="flex-direction:column;justify-content:center;gap:20px;">
      <div class="b"><div class="n">65%</div><div class="l">Posse de bola</div></div>
      <div class="b"><div class="n">20</div><div class="l">Finalizações</div></div>
      <div class="b"><div class="n">0</div><div class="l">Sofridas no alvo</div></div>
    </div>
    <div class="panel" style="display:flex;flex-direction:column;align-items:center;justify-content:center;">
      <div class="ph" style="margin-bottom:6px;">Posse</div>
      {donut(220)}
    </div>
  </div>
''', "02 / 03")

CARD3 = wrap(f'''
  <div class="k">A FINAL · MOMENTOS</div>
  <h1 style="font-size:44px;">Como foi <span class="em">a decisão</span></h1>
  <div class="rule"></div>
''', f'''
  <div class="panel">
    <div class="ph">Linha do tempo</div>
    {tl_rows()}
  </div>
  <div class="story">
    <span class="qt">A HISTÓRIA DO JOGO</span>
    A Espanha impôs seu jogo de posse (<b>65%</b>), criou <b>12 chances no alvo</b> e nunca deixou a
    Argentina respirar. A albiceleste resistiu com <b>11 defesas do goleiro</b>, mas ruiu após a expulsão
    de Enzo Fernández. <b>Ferran Torres</b> decidiu aos 106' da prorrogação.
  </div>
''', "03 / 03")

OUT = "C:/Users/Dell/Downloads/world-cup-2026/visualizations/mockups"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    for name, html in [("carrossel_1_capa", CARD1), ("carrossel_2_comparacao", CARD2), ("carrossel_3_timeline", CARD3)]:
        pg.set_content(html)
        pg.wait_for_load_state("networkidle")
        pg.wait_for_timeout(700)
        pg.screenshot(path=f"{OUT}/{name}.png")
        print("card ->", name)
    b.close()
print("done")
