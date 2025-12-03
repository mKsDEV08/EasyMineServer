#!/usr/bin/env python3
import subprocess
import sys
import re
import utils
import os

def run_cmd(command, capture=True):
    try:
        result = subprocess.run(command, shell=True, capture_output=capture, 
                                text=True, check=True)
        return result.stdout.strip() if capture else True
    except subprocess.CalledProcessError:
        return None
    
def check_sudo():
    """
    Verifica se o script está sendo executado com privilégios de sudo.
    
    Returns:
        bool: True se executado com sudo, False caso contrário
    """
    # Método 1: Verificar se o UID efetivo é 0 (root)
    if os.geteuid() == 0:
        return True
    
    # Método 2: Verificar variável de ambiente SUDO_USER
    if os.environ.get('SUDO_USER'):
        return True
    
    print("Você deve rodar esse script como sudo (ex: sudo python3 main.py)!")
    return False
    
def choose_minecraft_version():
    minecraft_version = str()
    version_valid = False

    while not version_valid:
        utils.print_minecraft_versions_grid(utils.minecraft_versions)
        minecraft_version = input("Selecione o número (0 a 46) da versão desejada: ")

        try:
            minecraft_version = int(minecraft_version)

            if minecraft_version < 0 or minecraft_version > 46:
                print("O número da versão selecionada tem que ser de 0 a 46")
                version_valid = False

            else:
                version_valid = True

        except:
            print("Digite um número válido!")
            version_valid = False

    minecraft_version = utils.minecraft_versions[minecraft_version]
    print(f"Versão selecionada: {minecraft_version}")

    return minecraft_version

def choose_java_version(minecraft_version):
    try:
        parts = minecraft_version.split('.')
        major = int(parts[0])
        minor = int(parts[1])
        patch = int(parts[2]) if len(parts) > 2 else 0
    except ValueError:
        print("❌ Formato de versão inválido. Use algo como '1.20.1' ou '1.8.8'.")
        sys.exit(1)

    if major == 1:
        if minor >= 20:
            if minor == 20 and patch < 5:
                return 17 # 1.20 até 1.20.4 usa Java 17
            return 21 # 1.20.5+ e 1.21+ usam Java 21
        elif minor >= 18:
            return 17 # 1.18 até 1.19.x usa Java 17
        elif minor == 17:
            return 17 # 1.17 tecnicamente pedia Java 16, mas roda bem no 17 (16 é EOL/difícil de achar)
        elif minor >= 16:
            return 11 # 1.16 usa Java 11
        else:
            return 8  # 1.8 até 1.15 usa Java 8
    
    return 17 # Fallback seguro


def verify_java_version(required_version=21):
    """Verifica, instala e configura a versão EXATA do Java especificada se necessário"""
    
    # Função auxiliar interna mantida apenas para comandos de sistema, não para verificar arquivos
    def run_cmd(command, capture=True):
        try:
            result = subprocess.run(command, shell=True, capture_output=capture, 
                                    text=True, check=True)
            return result.stdout.strip() if capture else True
        except subprocess.CalledProcessError:
            return None
    
    print(f"Verificando versão do Java (versão exata necessária: {required_version})...")
    
    output = run_cmd("java -version 2>&1")
    current_version = None
    
    if output:
        match = re.search(r'version "(\d+)', output)
        if not match: # Tenta formato antigo do Java 8 (1.8.0_xxx)
            match = re.search(r'version "1\.(\d+)', output)
        
        current_version = int(match.group(1)) if match else None
    
    if current_version == required_version:
        print(f"Java {current_version} já está instalado (versão exata). ✓")
        return
    
    if current_version:
        print(f"Java {current_version} encontrado, mas versão {required_version} é necessária")
    else:
        print(f"Java não encontrado. Versão {required_version} é necessária")
    
    print(f"Instalando OpenJDK {required_version}...")
    
    install_commands = [
        "sudo apt update",
        f"sudo apt install -y openjdk-{required_version}-jre openjdk-{required_version}-jdk"
    ]
    
    for cmd in install_commands:
        if not run_cmd(cmd, capture=False):
            print(f"Erro ao executar: {cmd}")
            sys.exit(1)
    
    # Busca instalações
    java_installations = run_cmd(f"find /usr/lib/jvm -name '*java-{required_version}-openjdk*' -type d 2>/dev/null")
    
    if not java_installations:
        print(f"Erro: Instalação do Java {required_version} não encontrada")
        sys.exit(1)
    
    java_path = None
    javac_path = None
    
    # CORREÇÃO AQUI: Usando os.path e lógica melhorada
    for installation in java_installations.split('\n'):
        if not installation.strip():
            continue
            
        possible_java_paths = [
            f"{installation}/bin/java",
            f"{installation}/jre/bin/java"
        ]
        
        possible_javac_paths = [
            f"{installation}/bin/javac",
            f"{installation}/jre/bin/javac" # Raro, mas possível
        ]
        
        # Verifica java usando python nativo
        for path in possible_java_paths:
            if os.path.isfile(path): # <--- Mudança principal
                java_path = path
                break
        
        # Verifica javac usando python nativo
        for path in possible_javac_paths:
            if os.path.isfile(path): # <--- Mudança principal
                javac_path = path
                break
        
        if java_path and javac_path:
            break
    
    if not java_path:
        print(f"Erro: Executável java não encontrado para Java {required_version}")
        print(f"Instalações encontradas: {java_installations}")
        sys.exit(1)
    
    if not javac_path:
        print(f"Erro: Executável javac não encontrado para Java {required_version}")
        sys.exit(1)
    
    print(f"Java encontrado em: {java_path}")
    print(f"Javac encontrado em: {javac_path}")
    
    print(f"Configurando Java {required_version} como padrão...")
    
    run_cmd(f"sudo update-alternatives --install /usr/bin/java java {java_path} 1", capture=False)
    run_cmd(f"sudo update-alternatives --set java {java_path}", capture=False)
    
    run_cmd(f"sudo update-alternatives --install /usr/bin/javac javac {javac_path} 1", capture=False)
    run_cmd(f"sudo update-alternatives --set javac {javac_path}", capture=False)
    
    # Verificação final
    final_java_output = run_cmd("java -version 2>&1")
    final_javac_output = run_cmd("javac -version 2>&1")
    
    if final_java_output:
        # Regex ajustado para pegar Java 8 (que aparece como 1.8.0) ou Java 9+ (que aparece como 9, 11, 17, 21)
        java_match = re.search(r'version "(?:1\.)?(\d+)', final_java_output)
        javac_match = re.search(r'javac (?:1\.)?(\d+)', final_javac_output) if final_javac_output else None
        
        final_java_version = int(java_match.group(1)) if java_match else None
        final_javac_version = int(javac_match.group(1)) if javac_match else None
        
        if final_java_version == required_version:
            print(f"Java {required_version} configurado com sucesso! ✓")
        else:
            print(f"Aviso: Java reporta versão {final_java_version}, mas esperávamos {required_version}. O BuildTools pode falhar.")
    else:
        print(f"Erro ao verificar instalação final")
        sys.exit(1)

    return java_path

def build_server_file(minecraft_version, java_path_override=None):

    if os.path.exists("server/server.jar"):
        print("Arquivo do server já encontrado!")
        return

    print("Baixando BuildTools.jar...")

    download_cmd = "wget -qO BuildTools.jar https://hub.spigotmc.org/jenkins/job/BuildTools/lastSuccessfulBuild/artifact/target/BuildTools.jar"
    
    if not run_cmd(download_cmd, False):
        print(f"Erro ao executar {download_cmd}")
        return
    
    java_executable = java_path_override if java_path_override else "java"
    
    build_cmds = [
        f"{java_executable} -jar BuildTools.jar --rev {minecraft_version} --final-name server.jar --o ./server"
    ]

    for cmd in build_cmds:
        if not run_cmd(cmd, False):
            print(f"Erro ao executar {cmd}")
            return

def create_run_script(java_path_override):
    print("Criando arquivo start.sh...")
    
    java_executable = java_path_override if java_path_override else "java"

    with open("server/start.sh", "w") as f:
        f.write(f"{java_executable} -Xms6G -Xmx6G -XX:+UseG1GC -jar server.jar nogui")

    if not run_cmd("chmod +x server/start.sh", False):
        print("Erro ao executar o comando: chmod +x server/start.sh")

def create_eula():
    print("Criando EULA...")

    with open("server/eula.txt", "w") as eula:
        eula.write("eula=true")

def install_playit():
    print("Installing Playit...")

    commands = [
        'curl -SsL https://playit-cloud.github.io/ppa/key.gpg | gpg --dearmor | sudo tee /etc/apt/trusted.gpg.d/playit.gpg >/dev/null',
        'echo "deb [signed-by=/etc/apt/trusted.gpg.d/playit.gpg] https://playit-cloud.github.io/ppa/data ./" | sudo tee /etc/apt/sources.list.d/playit-cloud.list',
        'sudo apt update',
        'sudo apt install -y playit',
        'playit setup',
        'sudo cp playit /etc/init.d/playit',
        'sudo chmod +x /etc/init.d/playit',
        'sudo service playit start'
    ]

    for cmd in commands:
        if not run_cmd(cmd, False):
            print(f"Erro ao executar o comando: {cmd}")

def main():
    """Função principal"""
    if not check_sudo(): return
    run_cmd("mkdir server")
    minecraft_version = choose_minecraft_version()
    java_version = choose_java_version(minecraft_version)
    print(f"Versão do java ideal: {java_version}")
    java_executable_path = verify_java_version(java_version)
    build_server_file(minecraft_version, java_executable_path)
    print("Limpando diretório...")
    utils.cleanup()
    create_run_script(java_executable_path)
    create_eula()
    install_playit()

if __name__ == "__main__":
    main()