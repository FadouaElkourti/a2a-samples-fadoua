#!/usr/bin/env python3
"""
Script de verificación post-migración
Verifica que la estructura del proyecto esté correcta después de la separación
"""

import os
from pathlib import Path
from typing import List, Tuple

# Colores para output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def check_exists(path: Path, name: str) -> Tuple[bool, str]:
    """Verifica si un path existe"""
    exists = path.exists()
    status = f"{GREEN}✓{RESET}" if exists else f"{RED}✗{RESET}"
    return exists, f"{status} {name}: {path}"

def main():
    base_dir = Path(__file__).parent
    
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Verificación de Estructura Post-Migración{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    all_ok = True
    
    # Verificar estructura workshop
    print(f"{YELLOW}📚 Verificando Workshop:{RESET}")
    workshop_checks = [
        (base_dir / "workshop" / "README.md", "README del workshop"),
        (base_dir / "workshop" / "agents" / "streaming_agent", "Streaming agent"),
        (base_dir / "workshop" / "demos", "Directorio de demos"),
        (base_dir / "workshop" / "docs", "Directorio de docs"),
        (base_dir / "workshop" / "README_TUTORIAL.md", "Tutorial README"),
    ]
    
    for path, name in workshop_checks:
        exists, msg = check_exists(path, name)
        print(f"  {msg}")
        all_ok = all_ok and exists
    
    # Verificar estructura blog_system
    print(f"\n{YELLOW}📝 Verificando Blog System:{RESET}")
    blog_checks = [
        (base_dir / "blog_system" / "README.md", "README del blog"),
        (base_dir / "blog_system" / "agents" / "blog_agent", "Blog agent"),
        (base_dir / "blog_system" / "agents" / "workio_agent", "WorkIO agent"),
        (base_dir / "blog_system" / "client", "Cliente del blog"),
        (base_dir / "blog_system" / "orchestrator", "Orchestrator"),
        (base_dir / "blog_system" / "run_all.py", "Script run_all"),
    ]
    
    for path, name in blog_checks:
        exists, msg = check_exists(path, name)
        print(f"  {msg}")
        all_ok = all_ok and exists
    
    # Verificar archivos raíz
    print(f"\n{YELLOW}📄 Verificando Archivos Raíz:{RESET}")
    root_checks = [
        (base_dir / "README.md", "README principal"),
        (base_dir / "MIGRATION_SUMMARY.md", "Resumen de migración"),
        (base_dir / "CODE_OF_CONDUCT.md", "Código de conducta"),
        (base_dir / "CONTRIBUTING.md", "Guía de contribución"),
        (base_dir / "SECURITY.md", "Política de seguridad"),
    ]
    
    for path, name in root_checks:
        exists, msg = check_exists(path, name)
        print(f"  {msg}")
        all_ok = all_ok and exists
    
    # Verificar que NO existen archivos movidos en raíz
    print(f"\n{YELLOW}🔍 Verificando Limpieza (archivos que NO deben estar en raíz):{RESET}")
    should_not_exist = [
        (base_dir / "agents", "agents/ (movido a workshop/)"),
        (base_dir / "docs", "docs/ (movido a workshop/)"),
        (base_dir / "demo_agents.py", "demo_agents.py (movido a workshop/demos/)"),
        (base_dir / "test_agent.py", "test_agent.py (movido a workshop/demos/)"),
        (base_dir / "chat_interactivo.py", "chat_interactivo.py (movido a workshop/demos/)"),
    ]
    
    for path, name in should_not_exist:
        exists = path.exists()
        if not exists:
            print(f"  {GREEN}✓{RESET} Limpieza OK - {name}")
        else:
            print(f"  {RED}✗{RESET} ADVERTENCIA - Todavía existe: {name}")
            all_ok = False
    
    # Resumen final
    print(f"\n{BLUE}{'='*60}{RESET}")
    if all_ok:
        print(f"{GREEN}✅ ¡Verificación completa exitosa!{RESET}")
        print(f"{GREEN}   Todos los archivos están en su lugar correcto.{RESET}")
    else:
        print(f"{RED}❌ Verificación falló{RESET}")
        print(f"{RED}   Algunos archivos faltan o están en lugar incorrecto.{RESET}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    return 0 if all_ok else 1

if __name__ == "__main__":
    exit(main())
