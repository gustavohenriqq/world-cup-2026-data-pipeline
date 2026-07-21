# 🌍 Copa do Mundo 2026 — Data Pipeline & Dashboard

Pipeline de dados **de ponta a ponta** da Copa do Mundo 2026: da extração em 6 fontes públicas até um **dashboard interativo de 11 páginas no Looker Studio**, hospedado 24/7 na nuvem. Análise de desempenho por **partida**, **jogador**, **seleção**, **goleiro** e **clima** — incluindo um "match centre" completo da final (🇪🇸 Espanha 1×0 Argentina 🇦🇷).

> Projeto de portfólio de **Engenharia de Analytics / Análise de Dados**: extração → modelagem dimensional (dbt) → nuvem → BI.

![Copa 2026 — A Final: Espanha 1x0 Argentina](visualizations/mockups/mockup_final_2026.png)

---

## 🛠️ Stack

| Camada | Tecnologia |
|---|---|
| Extração | Python · pandas · requests · statsbombpy · BeautifulSoup · Playwright (CDP) |
| Armazenamento | PostgreSQL 15 (Docker) |
| Transformação | **dbt-core** + dbt-postgres (staging → marts, com testes) |
| Gráficos de campo | mplsoccer · matplotlib |
| Nuvem / BI | **Neon** (Postgres serverless) + **Looker Studio** |
| Versionamento | Git + GitHub |

---

## 📡 Fontes de dados (6)

| Fonte | O que traz | Período | Acesso |
|---|---|---|---|
| **ESPN API** ⭐ | Estatísticas de partida (posse, passes, chutes, desarmes, escanteios), eventos (gols/cartões) e stats por jogador | Copa 2026 | API pública, **sem key** |
| **football-data.org** | Partidas, placar, árbitros, estádios, classificação de grupos | Copa 2026 | API grátis (key) |
| **FBref** | Stats acumuladas por jogador (gols, assist., chutes, desarmes, cartões) | Copa 2026 | Scraping + fallback offline / CDP |
| **StatsBomb Open Data** | Event-level com coordenadas x/y e xG (mapas de passe, chute, heatmap) | Copa 2022 | Gratuito, sem key |
| **Open-Meteo** | Clima por partida (temperatura, chuva, vento) | Copa 2026 | Gratuito, sem key |
| **Seed dbt** | Tradução PT-BR de seleções, posições e fases | — | CSV versionado |

> **⭐ ESPN — a virada do projeto:** as tabelas de *passing/possession* e *xG* do FBref não foram publicadas para 2026 durante o torneio, o que travava as métricas avançadas. A **API pública da ESPN** destravou ~85% de um dashboard estilo Opta para 2026: posse, passes, finalizações, desarmes, escanteios, cartões, timeline de eventos e stats por jogador — tudo sem chave de API.
>
> **Nota FBref:** o site fica atrás de Cloudflare; o scraper tem **fallback offline** (lê HTML salvo) e um extrator via **CDP** (`fbref_cdp.py`) que se anexa ao Chrome real para capturar páginas renderizadas.

---

## 🏗️ Arquitetura

```
6 fontes → raw (PostgreSQL local) → staging (dbt views) → marts (dbt tables)
                                                                 │
                                                        sync_to_cloud.py
                                                                 ▼
                                              Neon (Postgres serverless) → Looker Studio
```

Os dados finais ficam no **Neon**, então o dashboard fica **online 24/7** sem depender da máquina local.

---

## 📊 Tabelas finais (schema `marts`)

| Tabela | Grão | Conteúdo | Fonte |
|---|---|---|---|
| `fct_match_stats` | 1 linha / partida | Placar, fase, árbitro, estádio, pênaltis | football-data |
| `fct_match_center` | 1 linha / time / partida | 28 estatísticas (posse, passes, chutes, desarmes…) | ESPN |
| `fct_match_events` | 1 linha / evento | Timeline de gols/cartões (emoji + ordenação cronológica) | ESPN |
| `fct_team_tournament` | 1 linha / seleção | V/E/D, pontos, saldo, **aproveitamento** | football-data |
| `fct_team_advanced` | 1 linha / seleção | Posse média, precisão de passe, escanteios ganhos/cedidos, estilo, conversão | ESPN |
| `fct_player_tournament` | 1 linha / jogador | Gols, assist., chutes, desarmes, cartões, bandeira | FBref |
| `fct_goalkeepers` | 1 linha / goleiro | Defesas, **save %**, gols sofridos, defesas/jogo | ESPN |
| `fct_match_weather` | 1 linha / partida | Placar + clima no estádio (temp/chuva/vento) | Open-Meteo |
| `fct_final_2022` | event-level | Final da Copa 2022 (coordenadas x/y, xG) | StatsBomb |
| `dim_teams` | 1 linha / seleção | Classificação da fase de grupos | football-data |

---

## 📈 Dashboard (Looker Studio) — 11 páginas

| Página | Destaques |
|---|---|
| **Visão Geral** | Panorama do torneio: jogadores, gols, cartões, pênaltis, faltas |
| **Jogadores** (3 páginas) | Artilharia, garçons, eficiência de finalização, perfil defensivo, disciplina, pontaria |
| **Seleções** | Ranking de pontos, saldo de gols, aproveitamento, ataque × defesa |
| **Partidas** | Resultados, gols por fase, jogos com mais gols, empates × decididos |
| **Clima** ☀️ | Gols × temperatura, jogos na chuva (diferencial via Open-Meteo) |
| **Métricas Avançadas** | Posse, precisão de passe, escanteios ganhos/cedidos, estilo, posse × eficiência |
| **Goleiros** | Mais defesas, save %, menos vazados (por jogador, não por seleção) |
| **A Final** 🏆 | "Match centre" da final — placar, comparação, posse, timeline |

---

## 🚀 Como rodar

### 1. Pré-requisitos
Docker Desktop · Python 3.10+ · conta grátis em football-data.org · (opcional) conta grátis no Neon

### 2. Variáveis de ambiente
```bash
cp .env.example .env
# Preencha: senha do Postgres, key do football-data.org e (p/ nuvem) a NEON_DATABASE_URL
# ESPN e Open-Meteo não precisam de chave
```

### 3. Subir o banco
```bash
docker-compose up -d
docker-compose ps   # wc2026_postgres deve ficar "healthy"
```

### 4. Ambiente Python
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 5. Extração
```bash
python extraction/run_all.py            # StatsBomb + football-data + FBref
python extraction/espn_api.py           # estatísticas e eventos 2026 (ESPN)
python extraction/weather_openmeteo.py  # clima das partidas (Open-Meteo)
```
> No Windows, rode com `PYTHONUTF8=1` para os emojis não quebrarem o console.

### 6. dbt
```bash
cd dbt_project
dbt deps && dbt debug
dbt run && dbt test           # staging + 10 marts, com testes de qualidade
```

### 7. Publicar na nuvem
```bash
python extraction/sync_to_cloud.py   # copia os marts para o Neon
```
Depois conecte o Looker Studio ao Neon (conector PostgreSQL, SSL ativado).

### 8. Gráficos de campo (opcional)
```bash
python visualizations/scripts/heatmap_player.py   # heatmap de jogador (StatsBomb)
python visualizations/scripts/pass_map.py         # mapa de passes
python visualizations/scripts/shot_map.py         # mapa de chutes
```

---

## 📁 Estrutura de pastas

```
world-cup-2026/
├── extraction/                  # extractors Python
│   ├── espn_api.py              # ⭐ estatísticas e eventos 2026 (ESPN)
│   ├── football_data_api.py     # partidas/classificação 2026
│   ├── fbref_scraper.py         # stats por jogador 2026 (+ fallback offline)
│   ├── fbref_cdp.py             # captura FBref via Chrome real (CDP)
│   ├── statsbomb_extractor.py   # event-level Copa 2022
│   ├── weather_openmeteo.py     # clima por partida
│   ├── loader.py                # carrega no PostgreSQL local
│   ├── sync_to_cloud.py         # marts → Neon (nuvem)
│   └── run_all.py               # orquestra os extractors
├── dbt_project/
│   ├── models/staging/          # limpeza (views)
│   ├── models/marts/            # 10 tabelas dimensionais
│   ├── macros/                  # generate_schema_name (schemas limpos)
│   └── seeds/                   # traduções PT-BR
├── visualizations/
│   ├── scripts/                 # geradores Python (mplsoccer, mockups)
│   ├── analysis/                # gráficos de campo renderizados (heatmap, passes, chutes)
│   ├── mockups/                 # mockups de design de cada página
│   ├── banners/                 # banners e fundos das páginas
│   └── dashboard_assets/        # imagens embarcadas no dashboard (bandeiras, painel da final)
├── sql/init.sql                 # cria os schemas raw/staging/marts
├── docker-compose.yml
└── requirements.txt
```

---

## 🔎 Destaques de qualidade de dados

Alguns problemas encontrados e resolvidos durante o projeto (documentados como aprendizado):

- **Placares inflados por pênaltis:** `football-data` soma a disputa de pênaltis ao placar — corrigido usando tempo normal + prorrogação e rastreando o vencedor nos pênaltis à parte.
- **Aproveitamento:** fórmula corrigida de *% de vitórias* para *pontos / pontos possíveis* (times com empate estavam subcontados).
- **Save % dos goleiros:** a ESPN não preenche `shotsFaced`, então o save % usa `defesas / (defesas + gols sofridos)`.
- **Ordenação de timeline:** minuto `"90'+2'"` convertido em `90.02` para ordenar cronologicamente.
- **Bandeiras no Windows:** emojis de bandeira não renderizam no Windows → uso de imagens (`flagcdn`).

---

*Feito por Gustavo Henrique · dados públicos · Copa do Mundo 2026.*
