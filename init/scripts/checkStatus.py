import json
import torch

# Detectar GPU o CPU
if torch.cuda.is_available():
    dispositivo = {
        "tipo": "GPU",
        "nombre": torch.cuda.get_device_name(0),
        "cuda_version": torch.version.cuda
    }
else:
    dispositivo = {
        "tipo": "CPU"
    }

resultado = {
    "status": "OK",
    "device": dispositivo
}

print(json.dumps(resultado))
