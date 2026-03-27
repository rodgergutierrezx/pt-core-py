from playwright.sync_api import sync_playwright

def guardar_sesion():
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir="./sesion_guardada",  # Carpeta donde se guarda la sesión
            headless=False
        )
        page = browser.new_page()
        page.goto("https://twitter.com/login")
        print("🔐 Inicia sesión manualmente. Cierra la ventana cuando hayas terminado.")
        page.wait_for_timeout(60000)  # Espera 1 minuto para que inicies sesión

if __name__ == "__main__":
    guardar_sesion()
