from playwright.sync_api import sync_playwright
import time

USUARIO = "RodgerGutierrex"
CONTRASENA = "Rodgertwitter0208"
SESION_PATH = "./sesion_guardada"

def login_con_interaccion():
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=SESION_PATH,
            headless=True,
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        )

        page = browser.pages[0] if browser.pages else browser.new_page()
        page.goto("https://twitter.com/login", wait_until="networkidle")

        try:
            page.wait_for_selector("input[name='text']", timeout=10000)
            page.fill("input[name='text']", USUARIO)
            page.keyboard.press("Enter")

            page.wait_for_selector("input[name='password']", timeout=10000)
            page.fill("input[name='password']", CONTRASENA)
            page.keyboard.press("Enter")

            print("🔐 Esperando carga de feed...")
            time.sleep(10)  # Deja que cargue bien
            page.screenshot(path="login.png")
            print("🖼️ Captura guardada como login.png")
            print("✅ Login exitoso. Simulando interacción...")

            page.mouse.wheel(0, 1000)
            time.sleep(5)
            page.screenshot(path="login-succes.png")
            print("🖼️ Captura guardada como login-succes.png")
            print("🟢 Sesión activa. Deja el navegador abierto unos segundos...")
            time.sleep(5)



        except Exception as e:
            print("⚠️ Error en login:", e)

        browser.close()
        print("🔒 Navegador cerrado. Sesión guardada en:", SESION_PATH)

if __name__ == "__main__":
    login_con_interaccion()
