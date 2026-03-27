from playwright.sync_api import sync_playwright
import json
import time
import re
import logging
import sys
import os

# =========================
# CONFIG LOGGING
# =========================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

logger = logging.getLogger(__name__)

# =========================
# PATHS ROBUSTOS
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

COOKIES_FILE = os.path.join(BASE_DIR, "../x_cookies_playwright.json")
OUTPUT_FILE = os.path.join(BASE_DIR, "tweets_output.json")

# =========================
# FUNCIONES AUXILIARES
# =========================
def leer_input():
    try:
        data = json.loads(sys.stdin.read())
        return data
    except Exception as e:
        logger.error(f"Error leyendo input JSON: {e}")
        sys.exit(1)

def extraer_id_tweet(href):
    m = re.search(r"/status/(\d+)", href)
    return m.group(1) if m else None

def extraer_username(href):
    m = re.match(r"/([^/]+)/status/\d+", href)
    return m.group(1) if m else None

# =========================
# MAIN
# =========================
def main():
    resultado = []

    # =========================
    # INPUT DINÁMICO DESDE NODE
    # =========================
    input_data = leer_input()

    query_text = input_data.get("query", "AMLO")
    since = input_data.get("since")
    until = input_data.get("until")
    limit = input_data.get("limit", 10)

    if not since or not until:
        logger.error("Los parámetros 'since' y 'until' son obligatorios")
        sys.exit(1)

    QUERY = f"{query_text} since:{since} until:{until}"

    # =========================
    # PLAYWRIGHT
    # =========================
    with sync_playwright() as p:
        logger.info("Iniciando navegador")

        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )

        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            locale="es-MX",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
        )

        # =========================
        # COOKIES
        # =========================
        if not os.path.exists(COOKIES_FILE):
            logger.error(f"No se encontró el archivo de cookies: {COOKIES_FILE}")
            sys.exit(1)

        logger.info("Cargando cookies")
        with open(COOKIES_FILE, "r") as f:
            context.add_cookies(json.load(f))

        page = context.new_page()

        def log_filter(msg):
            if "401" not in msg.text:
                logger.debug(f"Browser log: {msg.text}")

        page.on("console", log_filter)

        # =========================
        # URL
        # =========================
        search_url = (
            "https://x.com/search?"
            "q=" + QUERY.replace(" ", "%20") +
            "&src=typed_query&f=live"
        )

        logger.info(f"Navegando a {search_url}")
        page.goto(search_url, wait_until="domcontentloaded")

        try:
            page.wait_for_selector('article[data-testid="tweet"]', timeout=15000)
            logger.info("Tweets detectados correctamente")
        except Exception:
            logger.error("No se detectaron tweets. Posible bloqueo o cookies inválidas.")
            browser.close()
            sys.exit(1)

        seen_ids = set()

        logger.info("Iniciando extracción")

        # =========================
        # SCRAPING
        # =========================
        while len(resultado) < limit:
            articles = page.query_selector_all('article[data-testid="tweet"]')
            logger.info(f"Tweets detectados en pantalla: {len(articles)}")

            for a in articles:
                if len(resultado) >= limit:
                    break

                try:
                    link = a.query_selector('a[href*="/status/"]')
                    if not link:
                        continue

                    href = link.get_attribute("href")

                    tweet_id = extraer_id_tweet(href)
                    if not tweet_id or tweet_id in seen_ids:
                        continue
                    seen_ids.add(tweet_id)

                    username = extraer_username(href)

                    text_nodes = a.query_selector_all(
                        'div[data-testid="tweetText"] span'
                    )
                    content = " ".join(n.inner_text() for n in text_nodes).strip()
                    if not content:
                        continue

                    author = None
                    user_block = a.query_selector('div[data-testid="User-Name"]')
                    if user_block:
                        spans = user_block.query_selector_all("span")
                        for s in spans:
                            text = s.inner_text().strip()
                            if text and not text.startswith("@") and text not in ["·", "."]:
                                author = text
                                break

                    img = a.query_selector('img[src*="profile_images"]')
                    imagenPerfil = img.get_attribute("src") if img else None

                    time_tag = a.query_selector("time")
                    date = time_tag.get_attribute("datetime") if time_tag else None

                    resultado.append({
                        "idDelTweet": tweet_id,
                        "author": author,
                        "username": username,
                        "imagenPerfil": imagenPerfil,
                        "content": content,
                        "date": date
                    })

                    logger.info(f"Tweet almacenado: {tweet_id}")

                except Exception as e:
                    logger.warning(f"Error procesando tweet: {e}")

            logger.info("Realizando scroll")
            page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
            time.sleep(2)

        # =========================
        # GUARDAR ARCHIVO
        # =========================
        logger.info("Guardando resultados en archivo")

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(resultado, f, ensure_ascii=False, indent=2)

        browser.close()

    # =========================
    # OUTPUT FINAL PARA NODE
    # =========================
    print(json.dumps(resultado, ensure_ascii=False))


if __name__ == "__main__":
    main()