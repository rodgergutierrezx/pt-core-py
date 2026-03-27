import sys
import os
import json
import logging

log_dir = os.path.join(os.path.dirname(__file__), "", "logs")
os.makedirs(log_dir, exist_ok=True)
log_path = os.path.join(log_dir, "entorno.log")

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_path),
        logging.StreamHandler(sys.stderr)
    ]
)

def verificar_entorno_bert():
    python_path = sys.executable
    logging.info(f"Python ejecutándose desde: {python_path}")

    in_venv = hasattr(sys, 'real_prefix') or (
        hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
    )
    venv_name = os.path.basename(os.path.dirname(python_path)) if in_venv else None

    if in_venv:
        logging.info(f"Estás dentro del entorno virtual: {venv_name}")
    else:
        logging.warning("No estás dentro de un entorno virtual.")

    try: import torch
    except ImportError: torch = None

    try: import transformers
    except ImportError: transformers = None

    try: import tokenizers
    except ImportError: tokenizers = None

    required = {
        "torch": torch,
        "transformers": transformers,
        "tokenizers": tokenizers
    }

    missing = []

    for name, module in required.items():
        if module is None:
            logging.error(f"{name} NO está instalado")
            missing.append(name)
        else:
            version = getattr(module, "__version__", "versión desconocida")
            logging.info(f"{name} instalado - versión {version}")

    tools_ok = len(missing) == 0

    if not tools_ok:
        logging.warning("Faltan dependencias: " + ", ".join(missing))

    gpu_available = False
    logging.info("Verificando soporte de GPU...")
    if torch and torch.cuda.is_available():
        gpu_available = True
        logging.info("CUDA disponible - usando GPU: " + torch.cuda.get_device_name(0))
    else:
        logging.info("No hay GPU disponible - usando CPU")

    isCorrect = in_venv and tools_ok

    response = {
        "venv": venv_name or python_path,
        "tools": tools_ok,
        "gpu": gpu_available
    }

    if isCorrect:
        logging.info("Entorno listo para desarrollo con BERT.")
    else:
        logging.warning("El entorno NO está listo para iniciar el desarrollo con BERT.")

    return response

if __name__ == "__main__":
    result = verificar_entorno_bert()
    print(json.dumps(result))  # Lo único que se manda al stdout