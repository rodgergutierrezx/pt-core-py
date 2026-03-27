#%%
import sys

# Importación con manejo de errores
try:
    import torch
except ImportError:
    torch = None

try:
    import transformers
except ImportError:
    transformers = None

try:
    import tokenizers
except ImportError:
    tokenizers = None

# Diccionario de módulos requeridos
required = {
    "torch": torch,
    "transformers": transformers,
    "tokenizers": tokenizers
}

print("🔍 Verificando requisitos para inferencia con BERT...\n")

missing = []

# Revisión de estado y versiones
for name, module in required.items():
    if module is None:
        print(f"❌ {name} NO está instalado")
        missing.append(name)
    else:
        version = getattr(module, "__version__", "versión desconocida")
        print(f"✅ {name} instalado - versión {version}")

# Si falta algo, se termina
if missing:
    print("\n⛔ Faltan dependencias:")
    for pkg in missing:
        print(f" - {pkg}")
    print("\n👉 Instálalas con:")
    print("pip install " + " ".join(missing))
    sys.exit(1)

# Verificación de GPU (CUDA)
print("\n🧪 Verificando soporte de GPU...")
if torch.cuda.is_available():
    print("🔥 CUDA disponible - usando GPU:", torch.cuda.get_device_name(0))
else:
    print("⚠️ No hay GPU disponible - usando CPU")

print("\n✅ Entorno listo: puedes hacer inferencias con modelos BERT.")
