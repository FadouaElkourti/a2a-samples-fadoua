#!/usr/bin/env python3
"""
Run All - Script para ejecutar todos los servidores del blog system.

Ejecuta:
1. Blog Agent (puerto 8001)
2. WorkIO Agent (puerto 8002)

Uso:
    python blog_system/run_all.py
"""
import os
import sys
import time
import subprocess
import signal


def run_agent(name, module, port):
    """Ejecuta un agente en un proceso separado."""
    print(f"\n🚀 Iniciando {name} en puerto {port}...")
    
    cmd = [
        sys.executable,
        "-m",
        module
    ]
    
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    return process


def main():
    """Función principal."""
    print("=" * 80)
    print("Blog System - Iniciando Todos los Servidores")
    print("=" * 80)
    
    # Cambiar al directorio del proyecto
    project_dir = "/home/fadoua/repos/github/a2a-samples"
    os.chdir(project_dir)
    
    # Agregar al path
    sys.path.insert(0, project_dir)
    
    processes = []
    
    try:
        # Iniciar Blog Agent
        blog_agent = run_agent(
            "Blog Agent",
            "blog_system.agents.blog_agent",
            8001
        )
        processes.append(("Blog Agent", blog_agent))
        time.sleep(3)
        
        # Iniciar WorkIO Agent
        workio_agent = run_agent(
            "WorkIO Agent",
            "blog_system.agents.workio_agent",
            8002
        )
        processes.append(("WorkIO Agent", workio_agent))
        time.sleep(3)
        
        print("\n" + "=" * 80)
        print("✅ Todos los servidores están corriendo!")
        print("=" * 80)
        print("\nServidores activos:")
        print("  • Blog Agent: http://localhost:8001")
        print("  • WorkIO Agent: http://localhost:8002")
        print("\nPara usar el cliente, ejecuta en otra terminal:")
        print("  python blog_system/client/client.py demo")
        print("  python blog_system/client/client.py interactive")
        print("\nPresiona Ctrl+C para detener todos los servidores")
        print("=" * 80 + "\n")
        
        # Monitorear procesos
        while True:
            for name, process in processes:
                # Leer y mostrar output
                line = process.stdout.readline()
                if line:
                    print(f"[{name}] {line.rstrip()}")
                
                # Verificar si el proceso terminó
                if process.poll() is not None:
                    print(f"\n❌ {name} se detuvo inesperadamente!")
                    raise KeyboardInterrupt
            
            time.sleep(0.1)
    
    except KeyboardInterrupt:
        print("\n\n🛑 Deteniendo todos los servidores...")
        
        for name, process in processes:
            print(f"  Deteniendo {name}...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
        
        print("\n✅ Todos los servidores detenidos")
        print("👋 ¡Hasta luego!\n")


if __name__ == '__main__':
    main()
