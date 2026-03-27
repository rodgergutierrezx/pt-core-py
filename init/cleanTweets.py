import json
import re
import os

def limpiar_regex(texto: str) -> str:

    texto = texto.lower()
    texto = re.sub(r"http\S+|www\S+|https\S+", "", texto)   # eliminar URLs

    texto = re.sub(r"\brt\b", "", texto)                    # eliminar 'RT'
    texto = re.sub(r"[^\w\s]", " ", texto)                  # eliminar signos de puntuación                   # eliminar números
    texto = re.sub(r"\s+", " ", texto).strip()              # eliminar espacios extra
    return texto

def procesar_json(ruta_json: str):

    with open(ruta_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    tweets_limpios = []
    for tweet in data:
        tweet_limpio = limpiar_regex(tweet["contenido"])
        respuestas_limpias = [limpiar_regex(r) for r in tweet.get("respuestas", [])]

        tweets_limpios.append({
            "url": tweet["url"],
            "texto_limpio": tweet_limpio,
            "respuestas_limpias": respuestas_limpias
        })

    return tweets_limpios

if __name__ == "__main__":
    log_dir = os.path.join(os.path.dirname(__file__), "..", "tweets")
    ARCHIVO_SALIDA = os.path.join(log_dir, "tweets_con_respuestas_y_avatar.json")
    resultado = procesar_json(ARCHIVO_SALIDA)

    # Guardar en un nuevo archivo limpio
    with open("tweets_limpios.json", "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=4)

    print("✅ Limpieza completada. Archivo guardado como tweets_limpios.json")
