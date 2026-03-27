from playwright.sync_api import sync_playwright, TimeoutError
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILE_DIR = os.path.join(BASE_DIR, "profile_x")  # perfil persistente
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

def stamp(name: str) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(ARTIFACTS_DIR, f"{ts}_{name}")

def main():
    with sync_playwright() as p:
        # ✅ Usar Chrome REAL del sistema (más estable que el Chromium empacado)
        context = p.chromium.launch_persistent_context(
            user_data_dir=PROFILE_DIR,
            channel="chrome",          # <- clave
            headless=False,
            viewport={"width": 1280, "height": 800},
            locale="es-MX",
            args=[
                "--start-maximized",
            ],
        )

        page = context.new_page()

        # Log simple para diagnóstico
        page.on("console", lambda msg: print(f"[console] {msg.type}: {msg.text}"))
        page.on("pageerror", lambda err: print(f"[pageerror] {err}"))

        # 1) Abre X
        page.goto("https://x.com", wait_until="load", timeout=60000)

        print("\n🔐 Login MANUAL:")
        print("1) Si te pide iniciar sesión, hazlo tú")
        print("2) Cuando veas tu FEED (timeline), regresa aquí")
        print("3) NO cierres la ventana\n")

        input("👉 Presiona ENTER cuando ya estés en tu feed...")

        # 2) Verificación rápida: ¿estamos en feed?
        url = page.url
        print(f"🌐 URL actual: {url}")

        # Toma evidencia siempre
        page.screenshot(path=stamp("estado.png"), full_page=True)

        # 3) Heurística básica: si hay banner azul, normalmente contiene “Could not log you in now”
        # (buscamos texto visible, sin OCR)
        body_text = page.inner_text("body")
        if "Could not log you in now" in body_text or "Please try again later" in body_text:
            print("❌ Detecté el mensaje de bloqueo temporal en la UI.")
            with open(stamp("body.txt"), "w", encoding="utf-8") as f:
                f.write(body_text)
            print("📸 Guardé screenshot y body.txt en ./artifacts")
        else:
            print("✅ No detecté el banner de bloqueo en texto.")
            print("✅ Tu sesión quedó guardada en el perfil persistente: ./profile_x")
            print("➡️ A partir de ahora, NO necesitas volver a loguearte en este perfil.")

        # No cierro el contexto rápido; lo cerramos ya que el perfil quedó guardado
        context.close()

if __name__ == "__main__":
    main()
