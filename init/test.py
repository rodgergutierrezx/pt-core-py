from playwright.sync_api import sync_playwright

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
        )

        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        )

        page = context.new_page()

        # 1️⃣ Abrir X
        page.goto("https://x.com", wait_until="domcontentloaded", timeout=60000)

        # 2️⃣ Esperar a que el botón "Iniciar sesión" sea visible
        page.wait_for_selector('text=Iniciar sesión', timeout=30000)

        # 3️⃣ Click en "Iniciar sesión"
        page.click('text=Iniciar sesión')

        # Pausa para ver el resultado
        page.wait_for_timeout(30000)

        browser.close()

if __name__ == "__main__":
    main()
