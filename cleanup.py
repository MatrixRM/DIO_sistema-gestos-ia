"""
Script de limpeza de arquivos temporários do projeto
"""
import os
import glob

print("=" * 60)
print("LIMPEZA DE ARQUIVOS TEMPORÁRIOS")
print("=" * 60)

# Arquivos a serem removidos
patterns = [
    "temp_*.png",
    "*.png",
    "__pycache__",
    "*.txt"
]

removed_count = 0

for pattern in patterns:
    files = glob.glob(pattern)
    for file in files:
        try:
            if os.path.isfile(file):
                os.remove(file)
                print(f"✓ Removido: {file}")
                removed_count += 1
            elif os.path.isdir(file):
                import shutil
                shutil.rmtree(file)
                print(f"✓ Removido diretório: {file}")
                removed_count += 1
        except Exception as e:
            print(f"✗ Erro ao remover {file}: {e}")

print("=" * 60)
print(f"Total de arquivos/pastas removidos: {removed_count}")
print("=" * 60)
