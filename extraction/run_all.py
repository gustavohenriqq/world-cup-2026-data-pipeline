"""
Script principal: roda todos os extractors em sequência.
Execute da raiz do projeto: python extraction/run_all.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

print("=" * 50)
print("🌍 PIPELINE COPA DO MUNDO 2026 — EXTRAÇÃO")
print("=" * 50)

# 1. StatsBomb — Copa 2022 (event-level para heatmaps e mapas)
print("\n[1/3] StatsBomb Open Data (Copa 2022 — event-level)")
print("-" * 40)
try:
    import statsbomb_extractor as sb
    matches = sb.extract_matches()
    sb.extract_lineups(matches)
    sb.extract_events(matches)
except Exception as e:
    print(f"❌ Erro StatsBomb: {e}")

# 2. football-data.org — estrutural Copa 2026
print("\n[2/3] football-data.org API (Copa 2026 — estrutural)")
print("-" * 40)
try:
    import football_data_api as fd
    import time
    fd.extract_matches()
    time.sleep(6)
    fd.extract_teams()
    time.sleep(6)
    fd.extract_standings()
except Exception as e:
    print(f"❌ Erro football-data.org: {e}")

# 3. FBref — métricas avançadas Copa 2026
print("\n[3/3] FBref Scraper (Copa 2026 — xG, xA, passes progressivos)")
print("-" * 40)
try:
    import fbref_scraper as fb
    fb.run_all()
except Exception as e:
    print(f"❌ Erro FBref: {e}")

print("\n" + "=" * 50)
print("✅ Extração concluída! Próximos passos:")
print("   cd dbt_project")
print("   dbt deps")
print("   dbt run")
print("   dbt test")
print("=" * 50)
