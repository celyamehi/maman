#!/usr/bin/env python3
"""
Script de test pour vérifier la connexion Supabase
"""

from supabase_manager import SupabaseManager
import sys

def test_supabase_connection():
    """Tester la connexion à Supabase"""
    print("🔗 Test de connexion à Supabase...")
    
    try:
        # Initialiser le gestionnaire Supabase
        supabase_manager = SupabaseManager()
        print("✅ Connexion à Supabase établie")
        
        # Tester la récupération des statistiques
        print("📊 Test de récupération des statistiques...")
        stats = supabase_manager.get_dashboard_stats()
        print(f"✅ Statistiques récupérées: {stats}")
        
        # Tester la récupération des demandes
        print("📋 Test de récupération des demandes...")
        requests = supabase_manager.get_all_requests()
        print(f"✅ {len(requests)} demandes trouvées")
        
        if not requests.empty:
            print("📄 Exemple de demande:")
            print(requests.head(1).to_string())
        
        print("\n🎉 Tous les tests sont passés avec succès!")
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        return False

def test_database_structure():
    """Tester la structure de la base de données"""
    print("\n🗄️ Test de la structure de la base de données...")
    
    try:
        supabase_manager = SupabaseManager()
        
        # Tester la création des tables
        print("🔧 Test de création des tables...")
        success = supabase_manager.create_tables()
        
        if success:
            print("✅ Tables créées/vérifiées avec succès")
        else:
            print("⚠️ Problème lors de la création des tables")
        
        return success
        
    except Exception as e:
        print(f"❌ Erreur lors du test de structure: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Test de l'application Suivi Réparations IT")
    print("=" * 50)
    
    # Test de connexion
    connection_ok = test_supabase_connection()
    
    # Test de structure
    structure_ok = test_database_structure()
    
    print("\n📋 Résumé des tests:")
    print(f"Connexion Supabase: {'✅ OK' if connection_ok else '❌ ÉCHEC'}")
    print(f"Structure BDD: {'✅ OK' if structure_ok else '❌ ÉCHEC'}")
    
    if connection_ok and structure_ok:
        print("\n🎉 L'application est prête à être utilisée!")
        print("🚀 Lancez l'application avec: python run.py")
    else:
        print("\n⚠️ Des problèmes ont été détectés.")
        print("🔧 Vérifiez votre configuration Supabase dans config.py")
        sys.exit(1)
