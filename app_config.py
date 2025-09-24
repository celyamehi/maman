# Configuration de développement
# Ce fichier contient les paramètres pour l'environnement de développement

# Configuration Supabase
SUPABASE_URL = "https://tuffjqrrukbktxipjkpd.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InR1ZmZqcXJydWtia3R4aXBqa3BkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTgzMDI3NzUsImV4cCI6MjA3Mzg3ODc3NX0.5kjuvDfSt-wFWcMcD0A3HuoxDukOXE3CmQH9XiqEs1o"

# Configuration Streamlit
STREAMLIT_CONFIG = {
    "theme": {
        "primaryColor": "#667eea",
        "backgroundColor": "#E8F4FD",
        "secondaryBackgroundColor": "#F0F8FF",
        "textColor": "#2C3E50"
    },
    "server": {
        "port": 8501,
        "enableCORS": False,
        "enableXsrfProtection": False
    }
}

# Configuration de l'application
APP_CONFIG = {
    "title": "Suivi Réparations IT",
    "version": "1.0.0",
    "author": "Équipe IT",
    "description": "Système automatisé de gestion des demandes de réparation"
}

# Messages d'erreur personnalisés
ERROR_MESSAGES = {
    "connection_failed": "Impossible de se connecter à Supabase",
    "invalid_data": "Données invalides",
    "database_error": "Erreur de base de données",
    "validation_error": "Erreur de validation"
}

# Messages de succès
SUCCESS_MESSAGES = {
    "request_created": "Demande créée avec succès",
    "request_updated": "Demande mise à jour avec succès",
    "data_exported": "Données exportées avec succès"
}
