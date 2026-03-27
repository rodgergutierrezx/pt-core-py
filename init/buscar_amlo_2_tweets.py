from playwright.sync_api import sync_playwright
import json
import time
import re

COOKIES_FILE = "x_cookies_playwright.json"
OUTPUT_FILE = "amlo_2_tweets_full.json"

QUERY = "AMLO since:2025-12-01 until:2025-12-13"

def extraer_id_tweet(href):
    m = re.search(r"/status/(\d+)", href)
    return m.group(1) if m else None

def extraer_username(href):
    """
    Extrae el username REAL desde:
    /username/status/123456
    """
    m = re.match(r"/([^/]+)/status/\d+", href)
    return m.group(1) if m else None

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            locale="es-MX"
        )

        # Cookies
        with open(COOKIES_FILE, "r") as f:
            context.add_cookies(json.load(f))

        page = context.new_page()

        search_url = (
            "https://x.com/search?"
            "q=" + QUERY.replace(" ", "%20") +
            "&src=typed_query&f=live"
        )
        page.goto(search_url, wait_until="load")
        time.sleep(5)

        tweets = []
        seen_ids = set()

        while len(tweets) < 10:
            articles = page.query_selector_all('article[data-testid="tweet"]')

            for a in articles:
                if len(tweets) >= 10:
                    break

                try:
                    # Link del tweet (FUENTE DE VERDAD)
                    link = a.query_selector('a[href*="/status/"]')
                    if not link:
                        continue

                    href = link.get_attribute("href")

                    tweet_id = extraer_id_tweet(href)
                    if not tweet_id or tweet_id in seen_ids:
                        continue
                    seen_ids.add(tweet_id)

                    # Username CORRECTO
                    username = extraer_username(href)

                    # Contenido
                    text_nodes = a.query_selector_all(
                        'div[data-testid="tweetText"] span'
                    )
                    content = " ".join(n.inner_text() for n in text_nodes).strip()
                    if not content:
                        continue

                    # Author (filtrando basura visual)
                    author = None
                    user_block = a.query_selector('div[data-testid="User-Name"]')
                    if user_block:
                        spans = user_block.query_selector_all("span")
                        for s in spans:
                            text = s.inner_text().strip()
                            if text and not text.startswith("@") and text not in ["·", "."]:
                                author = text
                                break

                    # Imagen de perfil
                    img = a.query_selector('img[src*="profile_images"]')
                    imagenPerfil = img.get_attribute("src") if img else None

                    # Fecha
                    time_tag = a.query_selector("time")
                    date = time_tag.get_attribute("datetime") if time_tag else None

                    tweets.append({
                        "idDelTweet": tweet_id,
                        "author": author,
                        "username": username,
                        "imagenPerfil": imagenPerfil,
                        "content": content,
                        "date": date
                    })

                except Exception:
                    continue

            if len(tweets) < 2:
                page.mouse.wheel(0, 800)
                time.sleep(3)

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(tweets, f, ensure_ascii=False, indent=2)

        print(f"✅ Guardados {len(tweets)} tweets con datos completos")
        browser.close()

if __name__ == "__main__":
    main()
