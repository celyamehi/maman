# 🔧 Suivi Réparations IT

Système automatisé de gestion des demandes de réparation de matériel informatique avec interface utilisateur moderne dans le style Apple et couleurs pastel.

## ✨ Fonctionnalités

### 📝 Gestion des demandes
- **Création de demande** : Formulaire intuitif pour saisir les informations de base
- **Numéro automatique** : Génération automatique des numéros de demande
- **Gestion des pièces** : Ajout dynamique de pièces avec calculs automatiques
- **Suivi du temps** : Enregistrement précis du temps de préparation
- **Statuts multiples** : En attente, En cours, En attente de pièces, Terminé

### 📊 Tableau de bord
- **Métriques en temps réel** : Statistiques des demandes en cours et terminées
- **Graphiques interactifs** : Évolution des demandes et répartition par type
- **Coûts totaux** : Suivi des dépenses en pièces et main d'œuvre
- **Temps moyen** : Analyse des performances de réparation

### 🔍 Consultation et suivi
- **Liste filtrée** : Recherche et filtrage par statut, priorité, nom
- **Actions rapides** : Modification, détails, export des demandes
- **Historique complet** : Suivi de toutes les interventions

### 📈 Rapports et analyses
- **Rapports mensuels** : Évolution des coûts et performances
- **Analyses par type** : Temps moyen par catégorie de matériel
- **Exports multiples** : PDF, Excel, CSV pour analyses externes

## 🚀 Installation

### Prérequis
- Python 3.8 ou supérieur
- Compte Supabase avec projet configuré

### Étapes d'installation

1. **Cloner le projet**
   ```bash
   git clone <url-du-repo>
   cd suivi-reparations-it
   ```

2. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configuration Supabase**
   - Ouvrir le fichier `config.py`
   - Remplacer `your_supabase_anon_key_here` par votre vraie clé API Supabase
   - L'URL est déjà configurée : `https://tuffjqrrukbktxipjkpd.supabase.co`

4. **Initialiser la base de données**
   - Lancer l'application : `streamlit run app.py`
   - Aller dans la section "⚙️ Configuration"
   - Cliquer sur "🔄 Initialiser la base de données"

5. **Lancer l'application**
   ```bash
   streamlit run app.py
   ```

## 🎨 Design et Interface

### Style Apple
- **Police** : SF Pro Display (police système Apple)
- **Animations** : Transitions fluides et effets de survol
- **Cards** : Bordures arrondies avec effet de profondeur
- **Boutons** : Dégradés et ombres portées

### Couleurs Pastel
- **Primaire** : Bleu pastel (#E8F4FD)
- **Secondaire** : Bleu ciel (#F0F8FF)
- **Accent** : Rose pastel (#FFE4E1)
- **Succès** : Vert pastel (#E8F5E8)
- **Attention** : Jaune pastel (#FFF8DC)

## 🗄️ Structure de la base de données

### Tables Supabase

#### `repair_requests`
- `id` : Identifiant unique
- `request_number` : Numéro de demande (unique)
- `requester_name` : Nom du demandeur
- `inventory_number` : Numéro d'inventaire
- `equipment_type` : Type de matériel
- `priority` : Priorité (Faible, Normale, Élevée, Critique)
- `status` : Statut actuel
- `problem_description` : Description du problème
- `total_cost` : Coût total des pièces
- `total_time_minutes` : Temps total en minutes
- `created_at` : Date de création
- `updated_at` : Date de mise à jour

#### `repair_parts`
- `id` : Identifiant unique
- `request_id` : Référence vers la demande
- `part_name` : Nom de la pièce
- `unit_price` : Prix unitaire
- `quantity` : Quantité utilisée
- `total_price` : Prix total (calculé)
- `created_at` : Date d'ajout

#### `work_time`
- `id` : Identifiant unique
- `request_id` : Référence vers la demande
- `hours` : Nombre d'heures
- `minutes` : Nombre de minutes
- `total_minutes` : Total en minutes
- `work_date` : Date du travail
- `created_at` : Date d'enregistrement

## 🔧 Utilisation

### Créer une nouvelle demande
1. Aller dans "➕ Nouvelle demande"
2. Remplir les informations obligatoires (nom, inventaire)
3. Ajouter les pièces utilisées avec leurs prix
4. Saisir le temps de préparation
5. Cliquer sur "💾 Enregistrer la demande"

### Consulter les demandes
1. Aller dans "📋 Liste des demandes"
2. Utiliser les filtres pour affiner la recherche
3. Cliquer sur les actions disponibles (Modifier, Détails, Exporter)

### Analyser les performances
1. Consulter le "📊 Tableau de bord" pour les métriques
2. Aller dans "📊 Rapports" pour les analyses détaillées
3. Exporter les données pour analyses externes

## 🔒 Sécurité

- **Clé API** : Stockée dans `config.py` (ne pas commiter)
- **Variables d'environnement** : Utilisation recommandée en production
- **Authentification** : Prévue pour les versions futures
- **Validation** : Contrôles sur tous les champs obligatoires

## 🚀 Déploiement

### Variables d'environnement
```bash
export SUPABASE_URL="https://tuffjqrrukbktxipjkpd.supabase.co"
export SUPABASE_KEY="votre_cle_api_ici"
```

### Docker (optionnel)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

## 📝 Développement

### Structure du projet
```
├── app.py                 # Application principale Streamlit
├── config.py              # Configuration Supabase
├── supabase_manager.py    # Gestionnaire de base de données
├── requirements.txt       # Dépendances Python
└── README.md             # Documentation
```

### Ajout de fonctionnalités
1. Modifier `supabase_manager.py` pour les opérations de base de données
2. Ajouter les nouvelles pages dans `app.py`
3. Mettre à jour les styles CSS si nécessaire
4. Tester avec des données réelles

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/nouvelle-fonctionnalite`)
3. Commit les changements (`git commit -m 'Ajout nouvelle fonctionnalité'`)
4. Push vers la branche (`git push origin feature/nouvelle-fonctionnalite`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 🆘 Support

Pour toute question ou problème :
- Ouvrir une issue sur GitHub
- Consulter la documentation Supabase
- Vérifier la configuration de la base de données

---

**Développé avec ❤️ en utilisant Streamlit et Supabase**
