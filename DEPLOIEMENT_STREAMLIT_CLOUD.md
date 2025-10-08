# 🚀 Guide de Déploiement sur Streamlit Cloud

## 📋 Prérequis

✅ Votre code est déjà sur GitHub : `celyamehi/maman`  
✅ Vous avez un compte Supabase avec les credentials  
✅ Tous les fichiers nécessaires sont prêts

---

## 🎯 Étapes de Déploiement

### 1️⃣ Accéder à Streamlit Cloud

1. Allez sur : **https://share.streamlit.io/**
2. Connectez-vous avec votre compte GitHub
3. Cliquez sur **"New app"**

---

### 2️⃣ Configurer l'Application

Remplissez les informations suivantes :

- **Repository** : `celyamehi/maman`
- **Branch** : `main` (ou le nom de votre branche principale)
- **Main file path** : `app.py`
- **App URL** (optionnel) : Choisissez un nom personnalisé

---

### 3️⃣ Configurer les Secrets (IMPORTANT ⚠️)

1. Cliquez sur **"Advanced settings"**
2. Dans la section **"Secrets"**, collez le contenu suivant :

```toml
# Remplacez les valeurs par vos vraies credentials Supabase
SUPABASE_URL = "https://votre-projet.supabase.co"
SUPABASE_KEY = "votre_clé_anon_publique_ici"

# Configuration de l'environnement
ENVIRONMENT = "production"
DEBUG = "False"
LOG_LEVEL = "WARNING"
```

**📝 Comment trouver vos credentials Supabase :**
- Allez sur https://supabase.com/dashboard
- Sélectionnez votre projet
- Allez dans **Settings** > **API**
- Copiez :
  - **Project URL** → `SUPABASE_URL`
  - **anon public key** → `SUPABASE_KEY`

---

### 4️⃣ Déployer

1. Cliquez sur **"Deploy!"**
2. Attendez quelques minutes (2-5 minutes généralement)
3. Votre app sera disponible à : `https://votre-app-name.streamlit.app`

---

## 🔧 Après le Déploiement

### Vérifier que tout fonctionne

1. ✅ L'application se charge correctement
2. ✅ La connexion à Supabase fonctionne
3. ✅ Vous pouvez créer une nouvelle demande
4. ✅ Les graphiques s'affichent correctement

### En cas d'erreur

1. **Vérifiez les logs** dans Streamlit Cloud (bouton "Manage app" > "Logs")
2. **Vérifiez les secrets** (Settings > Secrets)
3. **Vérifiez que votre base Supabase** est accessible publiquement

---

## 🔄 Mises à Jour Futures

Chaque fois que vous faites un `git push` sur votre branche principale, Streamlit Cloud redéploiera automatiquement votre application ! 🎉

---

## 📊 Gestion de l'Application

### Accéder aux paramètres
- Allez sur https://share.streamlit.io/
- Cliquez sur votre application
- Utilisez le menu pour :
  - 📝 Modifier les secrets
  - 📊 Voir les analytics
  - 🔄 Redémarrer l'app
  - 🗑️ Supprimer l'app

### Limites du plan gratuit
- ✅ 1 app publique gratuite
- ✅ Ressources limitées mais suffisantes pour votre app
- ✅ Déploiements illimités

---

## 🆘 Support

Si vous rencontrez des problèmes :
1. Consultez la documentation : https://docs.streamlit.io/streamlit-community-cloud
2. Vérifiez les logs de l'application
3. Assurez-vous que tous les packages dans `requirements.txt` sont compatibles

---

## ✅ Checklist Finale

Avant de déployer, vérifiez :

- [ ] Le code est poussé sur GitHub
- [ ] Le fichier `requirements.txt` est à jour
- [ ] Vous avez vos credentials Supabase
- [ ] Le fichier `.streamlit/config.toml` existe
- [ ] Vous avez un compte sur Streamlit Cloud

---

**🎉 Bon déploiement !**
