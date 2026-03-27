from playwright.sync_api import sync_playwright
import time
import os
import json
import logging
from datetime import datetime
from urllib.parse import quote

# === Configuración de logs ===
fecha_hoy = datetime.now().strftime("%Y-%m-%d")
log_dir = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(log_dir, exist_ok=True)
log_path = os.path.join(log_dir, f"{fecha_hoy}.log")

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_path),
        logging.StreamHandler()
    ]
)

# === Ruta de sesión ===
SESION_PATH = os.path.join(os.path.dirname(__file__), "session_x")
os.makedirs(SESION_PATH, exist_ok=True)

def scrape_tweets(query, max_tweets=10):
    tweets = []

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=SESION_PATH,
            headless=True,
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        )
        page = browser.new_page()

        encoded_query = quote(query)
        url = f"https://twitter.com/search?q={encoded_query}&src=typed_query&f=live"
        logging.info(f"🔍 Navegando a: {url}")
        page.goto(url, wait_until="domcontentloaded")

        try:
            page.wait_for_selector("article div[lang]", timeout=15000)
        except Exception as e:
            logging.error("❌ No se encontraron tweets o la sesión falló.")
            page.screenshot(path="error_session.png")
            logging.info("🖼️ Captura guardada como error_session.png")
            browser.close()
            return {"status": "error", "mensaje": "No se encontraron tweets o sesión inactiva."}

        tweet_selector = "article div[lang]"
        seen = set()
        count = 0

        while len(tweets) < max_tweets:
            elements = page.query_selector_all(tweet_selector)
            for e in elements:
                text = e.inner_text().strip()
                if text and text not in seen:
                    seen.add(text)
                    tweets.append(text)
                    count += 1
                if len(tweets) >= max_tweets:
                    break
            page.mouse.wheel(0, 3000)
            time.sleep(1.5)

        browser.close()
        return {"status": "ok", "tweets": tweets}

if __name__ == "__main__":
    resultados = scrape_tweets("AMLO", 15)
    print(json.dumps(resultados, ensure_ascii=False))
