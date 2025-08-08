# 🚀 Guide de Configuration Rapide - DiabetoWeb

## Installation Express (5 minutes)

### 1. Prérequis
- Python 3.8+ installé
- PostgreSQL installé et en cours d'exécution
- Git (optionnel)

### 2. Configuration de l'environnement

```bash
# 1. Créer un environnement virtuel
python -m venv venv

# 2. Activer l'environnement virtuel
# Sur Windows:
venv\Scripts\activate
# Sur macOS/Linux:
source venv/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt
```

### 3. Configuration de la base de données

```bash
# 1. Copier le fichier de configuration
cp env_example.txt .env

# 2. Éditer le fichier .env avec vos paramètres PostgreSQL
# Exemple:
DB_HOST=localhost
DB_NAME=diabetoweb
DB_USER=postgres
DB_PASSWORD=votre_mot_de_passe
DB_PORT=5432
SECRET_KEY=ma-cle-secrete-123
```

### 4. Initialisation automatique

```bash
# 1. Créer la base de données
python setup_database.py

# 2. Vérifier le modèle ML
# Assurez-vous que best_xgboost_model.pkl est présent dans le répertoire

# 3. Lancer l'application
python run.py
```

### 5. Accès à l'application

Ouvrez votre navigateur et allez sur : **http://localhost:8000**

## 🔧 Dépannage

### Problème de connexion à la base de données
```bash
# Vérifier que PostgreSQL est en cours d'exécution
# Sur Windows:
net start postgresql-x64-15
# Sur macOS:
brew services start postgresql
# Sur Linux:
sudo systemctl start postgresql
```

### Erreur de dépendances
```bash
# Mettre à jour pip
python -m pip install --upgrade pip

# Réinstaller les dépendances
pip install -r requirements.txt --force-reinstall
```

### Port déjà utilisé
```bash
# Changer le port dans .env
PORT=8001
```

## 📋 Checklist de vérification

- [ ] Python 3.8+ installé
- [ ] PostgreSQL installé et en cours d'exécution
- [ ] Environnement virtuel créé et activé
- [ ] Dépendances installées
- [ ] Fichier .env configuré
- [ ] Base de données créée
- [ ] Modèle XGBoost présent (best_xgboost_model.pkl)
- [ ] Application accessible sur http://localhost:8000

## 🎯 Première utilisation

1. **Créer un compte médecin** : Cliquez sur "Créer un compte"
2. **Se connecter** : Utilisez vos identifiants
3. **Ajouter un patient** : Testez l'IA avec des données cliniques
4. **Consulter les statistiques** : Vérifiez le tableau de bord

## 📞 Support

Si vous rencontrez des problèmes :
1. Vérifiez les logs dans la console
2. Consultez le README.md complet
3. Vérifiez la configuration de votre base de données

---

**Note** : Cette application est destinée à un usage éducatif et de démonstration. 