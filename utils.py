import os
import shutil
from pathlib import Path

minecraft_versions = [
    "1.21.5", "1.21.4", "1.21.3", "1.21.1", "1.20.6",
    "1.20.4", "1.20.2", "1.20.1", "1.19.4", "1.19.3",
    "1.19.2", "1.19.1", "1.19", "1.18.2", "1.18.1",
    "1.18", "1.17.1", "1.17", "1.16.5", "1.16.4",
    "1.16.3", "1.16.2", "1.16.1", "1.15.2", "1.15.1",
    "1.15", "1.14.4", "1.14.3", "1.14.2", "1.14.1",
    "1.14", "1.13.2", "1.13.1", "1.13", "1.12.2",
    "1.12.1", "1.12", "1.11.2", "1.11.1", "1.11",
    "1.10.2"
]

WHITELIST = [
    "utils.py",
    "main.py",
    "server",
    ".git",
    "__pycache__",
    "playit"
]

def print_minecraft_versions_grid(versions):
    """Imprime as versões do Minecraft em uma grade de 5 colunas com índices (ordem: coluna por coluna)""" 
    
    print("Versões do Minecraft disponíveis:\n")
    
    # Calcula número de linhas necessárias
    num_rows = (len(versions) + 4) // 5  # Arredonda para cima
    
    for row in range(num_rows):
        formatted_versions = []
        
        for col in range(5):
            # Índice baseado na ordem coluna por coluna
            index = col * num_rows + row
            
            if index < len(versions):
                version = versions[index]
                formatted_versions.append(f"({index:2d}) {version}")
            else:
                # Espaço vazio se não há mais versões
                formatted_versions.append("")
        
        # Imprime a linha com formatação alinhada
        print("".join(f"{version:<15}" for version in formatted_versions))

    print("")

def cleanup():
    current_dir = Path.cwd()
    
    for item in current_dir.iterdir():
        if item.name not in WHITELIST:
            try:
                if item.is_dir():
                    shutil.rmtree(item)
                    print(f"🗑️ Pasta deletada: {item.name}")
                else:
                    item.unlink()
                    print(f"🗑️ Arquivo deletado: {item.name}")
            except Exception as e:
                print(f"❌ Erro ao deletar {item.name}: {e}")
        else:
            print(f"✅ Preservado: {item.name}")