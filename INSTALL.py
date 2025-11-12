#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Guide d'installation et de configuration du projet.

Ce script offre un assistant interactif pour:
1. Vérifier les prérequis (Python version)
2. Installer les dépendances
3. Vérifier l'intégrité des modules
4. Tester l'exécution du pipeline
"""

import sys
import subprocess
import os

def print_header(text):
    """Affiche un en-tête formaté."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def check_python_version():
    """Vérifie la version de Python."""
    print_header("VÉRIFICATION DE PYTHON")
    version = sys.version_info
    print(f"Version Python détectée: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✓ Version compatible (3.8+)")
        return True
    else:
        print("❌ Version incompatible (requiert Python 3.8+)")
        return False

def check_pip():
    """Vérifie que pip est disponible."""
    print_header("VÉRIFICATION DE PIP")
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✓ pip détecté: {result.stdout.strip()}")
            return True
    except:
        pass
    
    print("❌ pip non trouvé ou non fonctionnel")
    return False

def install_dependencies():
    """Installe les dépendances du projet."""
    print_header("INSTALLATION DES DÉPENDANCES")
    
    packages = [
        ("pandas", "pandas >= 1.3.0"),
        ("yfinance", "yfinance >= 0.1.70"),
        ("scipy", "scipy >= 1.7.0"),
        ("nolds", "nolds >= 0.5.2"),
        ("matplotlib", "matplotlib >= 3.4.0"),
    ]
    
    print(f"Installation de {len(packages)} packages...")
    print("-" * 60)
    
    for package_name, package_spec in packages:
        print(f"\nInstallation de {package_name}...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", package_spec],
                         capture_output=True, check=True)
            print(f"✓ {package_name} installé")
        except subprocess.CalledProcessError as e:
            print(f"❌ Erreur lors de l'installation de {package_name}")
            print(f"   Détail: {e}")
            return False
    
    print("\n✓ Toutes les dépendances ont été installées")
    return True

def verify_modules():
    """Vérifie que tous les modules peuvent être importés."""
    print_header("VÉRIFICATION DES IMPORTS")
    
    modules = [
        ("pandas", "Manipulation de données"),
        ("yfinance", "Téléchargement Yahoo Finance"),
        ("scipy", "Fonctions statistiques"),
        ("nolds", "Calcul de Hurst"),
        ("matplotlib", "Visualisation"),
    ]
    
    all_ok = True
    for module_name, description in modules:
        try:
            __import__(module_name)
            print(f"✓ {module_name:15} ({description})")
        except ImportError:
            print(f"❌ {module_name:15} NON TROUVÉ")
            all_ok = False
    
    return all_ok

def check_project_structure():
    """Vérifie la structure du projet."""
    print_header("VÉRIFICATION DE LA STRUCTURE DU PROJET")
    
    files = [
        ("data.py", "Module de données"),
        ("features.py", "Indicateurs économophysiques"),
        ("main.py", "Pipeline principal"),
        ("hedgefund.py", "Moteur de trading"),
        ("utils/detect_market.py", "Détecteur de régimes"),
        ("utils/dashboard.py", "Dashboard"),
        ("utils/__init__.py", "Package utils"),
    ]
    
    all_exist = True
    for filepath, description in files:
        full_path = os.path.join(os.path.dirname(__file__), filepath)
        if os.path.exists(full_path):
            print(f"✓ {filepath:30} ({description})")
        else:
            print(f"❌ {filepath:30} MANQUANT")
            all_exist = False
    
    return all_exist

def test_execution():
    """Teste une exécution rapide du pipeline."""
    print_header("TEST D'EXÉCUTION")
    
    print("Test des imports du projet...")
    try:
        from data import get_data
        from features import calculate_features
        from utils import MarketRegimeDetector
        print("✓ Tous les modules du projet peuvent être importés")
        return True
    except Exception as e:
        print(f"❌ Erreur lors de l'import: {e}")
        return False

def main():
    """Fonction principale."""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  Assistant d'installation - Hedge Fund Adaptatif         ║")
    print("║  Économétrie Physique                                     ║")
    print("╚════════════════════════════════════════════════════════════╝")
    
    # Étape 1: Vérifier Python
    if not check_python_version():
        print("\n❌ Installation échouée: Python 3.8+ requis")
        sys.exit(1)
    
    # Étape 2: Vérifier pip
    if not check_pip():
        print("\n❌ Installation échouée: pip requis")
        sys.exit(1)
    
    # Étape 3: Installer les dépendances
    if not install_dependencies():
        print("\n❌ Installation des dépendances échouée")
        sys.exit(1)
    
    # Étape 4: Vérifier les imports
    if not verify_modules():
        print("\n⚠  Certains modules n'ont pas pu être importés")
        response = input("\nContinuer malgré tout? (y/n): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Étape 5: Vérifier la structure
    if not check_project_structure():
        print("\n⚠  Certains fichiers manquent du projet")
    
    # Étape 6: Tester l'exécution
    if test_execution():
        print_header("✓ INSTALLATION RÉUSSIE")
        print("""
Prochaines étapes:
1. Modifiez les actifs dans main.py si désiré
2. Exécutez: python main.py
3. Consultez README.md pour plus d'informations

Le premier téléchargement prendra 30-40 secondes.
Les exécutions suivantes seront < 5 secondes (cache local).
        """)
    else:
        print("\n❌ Installation échouée")
        sys.exit(1)

if __name__ == "__main__":
    main()
