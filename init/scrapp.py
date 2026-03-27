from playwright.sync_api import sync_playwright

SESION_PATH = "./sesion_guardada"

def abrir_sesion_y_quedarse():
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=SESION_PATH,
            headless=False,  # 👈 navegador visible
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        )

        page = browser.pages[0] if browser.pages else browser.new_page()
        page.goto("https://twitter.com/home", wait_until="domcontentloaded")

        print("🟢 Navegador abierto con sesión. Revisa si estás logueado.")
        print("🛑 Presiona CTRL+C en la terminal para cerrarlo manualmente.")

        # Mantener el navegador abierto indefinidamente
        try:
            while True:
                pass
        except KeyboardInterrupt:
            print("🔴 Cerrando navegador...")
            browser.close()

if __name__ == "__main__":
    abrir_sesion_y_quedarse()
