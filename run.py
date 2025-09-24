#!/usr/bin/env python3
"""
Script de lancement pour l'application Suivi Réparations IT
"""

import subprocess
import sys
import os

def check_dependencies():
    """Vérifier que toutes les dépendances sont installées"""
    try:
        import streamlit
        import supabase
        import pandas
        import plotly
        print("✅ Toutes les dépendances sont installées")
        return True
    except ImportError as e:
        print(f"❌ Dépendance manquante: {e}")
        print("Installez les dépendances avec: pip install -r requirements.txt")
        return False

def launch_app():
    """Lancer l'application Streamlit"""
    if not check_dependencies():
        return False
    
    print("🚀 Lancement de l'application Suivi Réparations IT...")
    print("📱 L'application sera disponible sur: http://localhost:8501")
    print("🛑 Appuyez sur Ctrl+C pour arrêter l'application")
    
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"], check=True)
    except KeyboardInterrupt:
        print("\n👋 Application arrêtée")
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors du lancement: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("🔧 Suivi Réparations IT - Système de gestion des demandes")
    print("=" * 60)
    
    if launch_app():
        print("✅ Application fermée avec succès")
    else:
        print("❌ Erreur lors du lancement de l'application")
        sys.exit(1)
