from playwright.sync_api import sync_playwright
import json

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)

        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            locale="es-MX"
        )

        with open("x_cookies_playwright.json", "r") as f:
            cookies = json.load(f)

        context.add_cookies(cookies)

        page = context.new_page()
        page.goto("https://x.com/home", wait_until="load")

        page.wait_for_timeout(30000)
        browser.close()

if __name__ == "__main__":
    main()
