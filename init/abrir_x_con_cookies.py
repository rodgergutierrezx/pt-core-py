import json
import time

INPUT_FILE = "sesion.json"
OUTPUT_FILE = "x_cookies_playwright.json"

def map_same_site(value):
    if not value:
        return "Lax"
    value = value.lower()
    if value in ["no_restriction", "none"]:
        return "None"
    if value == "strict":
        return "Strict"
    return "Lax"

with open(INPUT_FILE, "r") as f:
    chrome_cookies = json.load(f)

pw_cookies = []

now = int(time.time())

for c in chrome_cookies:
    # Saltar cookies sin valor
    if not c.get("name") or not c.get("value"):
        continue

    cookie = {
        "name": c["name"],
        "value": c["value"],
        "path": c.get("path", "/"),
        "secure": bool(c.get("secure", False)),
        "httpOnly": bool(c.get("httpOnly", False)),
        "sameSite": map_same_site(c.get("sameSite")),
    }

    # Dominio
    domain = c.get("domain")
    if domain:
        cookie["domain"] = domain.lstrip(".")

    # Expiración
    if c.get("expirationDate"):
        cookie["expires"] = int(c["expirationDate"])
    else:
        cookie["expires"] = now + 3600  # fallback 1h

    pw_cookies.append(cookie)

with open(OUTPUT_FILE, "w") as f:
    json.dump(pw_cookies, f, indent=2)

print(f"✅ Cookies normalizadas guardadas en {OUTPUT_FILE}")
print(f"🔢 Total cookies: {len(pw_cookies)}")
