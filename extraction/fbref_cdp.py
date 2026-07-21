"""
Extrator FBref via CDP (Chrome DevTools Protocol) — para uso FUTURO.

Por que existe: o FBref fica atrás do Cloudflare, que bloqueia navegadores
automatizados (Playwright headless ou headed tomam 403). Só o SEU Chrome real,
não-instrumentado, passa pelo desafio. Este script se ANEXA ao seu Chrome já
aberto (que você usou para passar o Cloudflare) e captura cada página FBref
JÁ RENDERIZADA, salvando o HTML em data/raw/fbref_html/. Depois é só rodar o
fbref_scraper.py, que lê esses arquivos locais.

Use quando o FBref publicar os dados que hoje estão vazios na fonte
(passing, possession e xG da Copa 2026 — indisponíveis durante o torneio).

PASSO A PASSO:
1. Abra o Chrome com a porta de depuração (uma instância separada):
   "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" ^
       --remote-debugging-port=9222 ^
       --user-data-dir="C:\\temp\\fbref_profile" ^
       "https://fbref.com/en/comps/1/passing/World-Cup-Stats"
2. Nessa janela, resolva o Cloudflare (se aparecer) e confirme que a tabela
   carregou com NÚMEROS.
3. Rode, da raiz do projeto:
   python extraction/fbref_cdp.py
   Ele percorre as 6 páginas reusando a mesma sessão e salva os HTML renderizados.
4. Em seguida:
   python extraction/fbref_scraper.py
"""
import time
from playwright.sync_api import sync_playwright
from fbref_scraper import PAGES, LOCAL_HTML_DIR

CDP_URL = "http://localhost:9222"
RENDER_WAIT_MS = 5000  # tempo para o JS do FBref injetar as tabelas


def run(cdp_url: str = CDP_URL):
    LOCAL_HTML_DIR.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        print(f"🔌 Conectando ao Chrome em {cdp_url} ...")
        browser = p.chromium.connect_over_cdp(cdp_url)
        ctx = browser.contexts[0]

        # Reaproveita uma aba do fbref (já com clearance do Cloudflare) ou abre uma
        page = next((pg for pg in ctx.pages if "fbref.com" in pg.url), None)
        if page is None:
            page = ctx.new_page()

        for key, url in PAGES.items():
            print(f"📥 {key}: {url}")
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(RENDER_WAIT_MS)
            html = page.content()
            out = LOCAL_HTML_DIR / f"{key}.html"
            out.write_text(html, encoding="utf-8")
            print(f"   ✅ salvo: {out}  ({len(html) // 1024} KB)")
            time.sleep(2)

        browser.close()

    print("\n✅ Captura concluída. Agora rode:")
    print("   python extraction/fbref_scraper.py")


if __name__ == "__main__":
    run()
