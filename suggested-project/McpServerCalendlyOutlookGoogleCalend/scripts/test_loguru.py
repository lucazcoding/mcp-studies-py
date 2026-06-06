#!/usr/bin/env python3

import sys
print("Python path:")
for p in sys.path:
    print(f"  {p}")

print("\nTentando importar loguru...")
try:
    import loguru
    print("✅ loguru importado com sucesso!")
    print(f"Versão: {loguru.__version__}")
except ImportError as e:
    print(f"❌ Falha ao importar loguru: {e}")
    import traceback
    traceback.print_exc()