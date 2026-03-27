from playwright.sync_api import sync_playwright
import time
import random
import json
from urllib.parse import quote
import os

# === CONFIGURACIÓN ===
BUSQUEDA = "AMLO"
FECHA_INICIO = "2025-06-01"
FECHA_FIN = "2025-06-05"
MAX_TWEETS = 5
MAX_REPLIES = 1
TIEMPO_ESPERA = 2

# === ARCHIVO DE SALIDA ===
log_dir = os.path.join(os.path.dirname(__file__), "..", "tweets")
os.makedirs(log_dir, exist_ok=True)
ARCHIVO_SALIDA = os.path.join(log_dir, "tweets_con_respuestas_y_avatar.json")

def human_scroll(page, veces=1):
    for _ in range(veces):
        page.mouse.wheel(0, random.randint(1000, 3000))
        time.sleep(random.uniform(1.5, 3.5))

def scrapear_respuestas(page, tweet_url, max_respuestas):
    print(f"↪️ Entrando a: {tweet_url}")
    respuestas = []

    page.goto(tweet_url)
    try:
        page.wait_for_selector("article", timeout=15000)
    except:
        print("⚠️ No cargó el tweet individual")
        return []

    time.sleep(3)
    intentos = 0
    last_height = 0

    while len(respuestas) < max_respuestas and intentos < 10:
        articles = page.query_selector_all("article")

        for i, art in enumerate(articles[1:]):  # Saltamos el primero
            try:
                texto = art.inner_text()
                if texto and texto not in respuestas:
                    respuestas.append(texto)
                    print(f"   🗨️ Respuesta #{len(respuestas)} capturada")
                if len(respuestas) >= max_respuestas:
                    break
            except:
                continue

        human_scroll(page)
        new_height = page.evaluate("document.body.scrollHeight")
        if new_height == last_height:
            intentos += 1
        else:
            intentos = 0
            last_height = new_height

    return respuestas

def scrape_tweets(query, fecha_inicio, fecha_fin, max_tweets, max_replies):
    resultados = []
    busqueda_completa = f"{query} since:{fecha_inicio} until:{fecha_fin}"

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir="./session_x",
            headless=True,
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        )

        main_page = context.new_page()
        reply_page = context.new_page()

        main_page.set_extra_http_headers({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        })

        encoded_query = quote(busqueda_completa)
        url = f"https://twitter.com/search?q={encoded_query}&src=typed_query&f=live"
        print(f"🔍 Buscando tweets: {busqueda_completa}")
        main_page.goto(url)
        main_page.wait_for_selector("article", timeout=15000)
        time.sleep(4)

        intentos = 0
        last_height = 0

        # === PRIMERA FASE: solo recolectar tweets
        while len(resultados) < max_tweets and intentos < 15:
            articles = main_page.query_selector_all("article")

            for art in articles:
                try:
                    contenido = art.inner_text()
                    enlace = art.query_selector("a[href*='/status/']")
                    if not enlace:
                        continue
                    href = enlace.get_attribute("href")
                    tweet_url = f"https://twitter.com{href}"

                    if any(t["url"] == tweet_url for t in resultados):
                        continue

                    img_tag = art.query_selector("img[src*='profile_images']")
                    img_url = img_tag.get_attribute("src") if img_tag else None

                    print(f"🟢 Tweet #{len(resultados)+1} encontrado")
                    tweet = {
                        "url": tweet_url,
                        "contenido": contenido,
                        "imagen_usuario": img_url,
                        "respuestas": []  # Se llenará después
                    }
                    resultados.append(tweet)

                    if len(resultados) >= max_tweets:
                        break

                except Exception as e:
                    print(f"⚠️ Error capturando tweet: {e}")
                    continue

            human_scroll(main_page)
            new_height = main_page.evaluate("document.body.scrollHeight")
            if new_height == last_height:
                intentos += 1
            else:
                intentos = 0
                last_height = new_height

        # === SEGUNDA FASE: ahora sí, scrapear respuestas
        for tweet in resultados:
            respuestas = scrapear_respuestas(reply_page, tweet["url"], max_replies)
            tweet["respuestas"] = respuestas

        reply_page.close()
        context.close()

    with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Total de tweets extraídos: {len(resultados)}")
    print(f"📁 Guardados en: {ARCHIVO_SALIDA}")

if __name__ == "__main__":
    scrape_tweets(BUSQUEDA, FECHA_INICIO, FECHA_FIN, MAX_TWEETS, MAX_REPLIES)
