# DiabetoWeb - Application de Gestion des Patients Diabétiques

## Description

DiabetoWeb est une application web sécurisée développée pour les médecins, permettant de gérer efficacement les dossiers médicaux des patients et de bénéficier d'un outil d'aide à la décision basé sur l'intelligence artificielle pour prédire le risque de diabète.

## Fonctionnalités

### 🔐 Authentification Sécurisée
- Système de connexion pour les médecins
- Inscription de nouveaux comptes médecins
- Gestion des sessions sécurisées
- Hachage des mots de passe avec bcrypt

### 👥 Gestion des Patients
- Ajout de nouveaux patients avec données cliniques complètes
- Modification et suppression des dossiers patients
- Interface intuitive pour la saisie des données
- Validation des données d'entrée

### 🤖 Prédiction IA
- Modèle de machine learning pour prédire le risque de diabète
- Analyse basée sur 6 facteurs cliniques :
  - Niveau de glucose
  - Indice de masse corporelle (IMC)
  - Âge et sexe
  - Tension artérielle
  - Fonction pedigree
- Affichage du niveau de confiance de la prédiction

### 📊 Tableau de Bord
- Statistiques en temps réel
- Visualisation des patients récents
- Filtrage et tri des données
- Pourcentage de patients diabétiques

## Technologies Utilisées

- **Backend**: FastAPI (Python)
- **Frontend**: HTML, CSS, Bootstrap 5, JavaScript
- **Base de données**: PostgreSQL
- **Machine Learning**: Scikit-learn, Joblib
- **Authentification**: Passlib, bcrypt
- **Templates**: Jinja2

## Installation et Configuration

### Prérequis

- Python 3.8+
- PostgreSQL
- pip (gestionnaire de paquets Python)

### 1. Cloner le projet

```bash
git clone <repository-url>
cd diabapp
```

### 2. Créer un environnement virtuel

```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configuration de la base de données

1. Créer une base de données PostgreSQL :
```sql
CREATE DATABASE diabetoweb;
```

2. Copier le fichier de configuration :
```bash
cp env_example.txt .env
```

3. Modifier le fichier `.env` avec vos paramètres de base de données :
```env
DB_HOST=localhost
DB_NAME=diabetoweb
DB_USER=postgres
DB_PASSWORD=votre_mot_de_passe
DB_PORT=5432
SECRET_KEY=votre_cle_secrete_ici
```

### 5. Préparer le modèle ML

Le modèle XGBoost pré-entraîné `best_xgboost_model.pkl` doit être présent dans le répertoire du projet.

### 6. Lancer l'application

```bash
python main.py
```

L'application sera accessible à l'adresse : http://localhost:8000

## Structure du Projet

```
diabapp/
├── main.py                 # Application FastAPI principale
├── requirements.txt        # Dépendances Python
├── best_xgboost_model.pkl # Modèle XGBoost pré-entraîné
├── env_example.txt        # Exemple de configuration
├── README.md              # Documentation
├── templates/             # Templates HTML
│   ├── base.html          # Template de base
│   ├── login.html         # Page de connexion
│   ├── register.html      # Page d'inscription
│   ├── home.html          # Tableau de bord
│   ├── add_patient.html   # Formulaire d'ajout patient
│   └── patients.html      # Liste des patients
└── static/                # Fichiers statiques (CSS, JS)
```

## Utilisation

### 1. Créer un compte médecin
- Accéder à http://localhost:8000
- Cliquer sur "Créer un compte"
- Remplir le formulaire d'inscription

### 2. Se connecter
- Utiliser les identifiants créés
- Accéder au tableau de bord

### 3. Ajouter un patient
- Cliquer sur "Ajouter un Patient"
- Remplir les informations cliniques
- Le système analysera automatiquement les données avec l'IA

### 4. Consulter les patients
- Accéder à "Patients" pour voir la liste complète
- Utiliser les filtres pour trier les données
- Supprimer des patients si nécessaire

## Fonctionnalités Avancées

### Filtrage et Tri
- Filtrer par statut (diabétique/non diabétique)
- Trier par nom, âge, glucose, date
- Statistiques en temps réel

### Sécurité
- Mots de passe hachés
- Sessions sécurisées
- Validation des données
- Protection contre les injections SQL

### Interface Utilisateur
- Design responsive avec Bootstrap
- Interface intuitive et moderne
- Messages d'erreur clairs
- Confirmation pour les actions destructives

## API Endpoints

- `GET /` - Redirection vers login
- `GET /login` - Page de connexion
- `POST /login` - Authentification
- `GET /register` - Page d'inscription
- `POST /register` - Création de compte
- `GET /home` - Tableau de bord
- `GET /add` - Formulaire d'ajout patient
- `POST /submit` - Soumission patient + prédiction IA
- `GET /patients` - Liste des patients
- `GET /delete/{id}` - Suppression patient
- `GET /logout` - Déconnexion

## Base de Données

### Tables

#### doctors
- id (SERIAL PRIMARY KEY)
- username (VARCHAR(50) UNIQUE)
- email (VARCHAR(100) UNIQUE)
- password (VARCHAR(255))
- created_at (TIMESTAMP)

#### patients
- id (SERIAL PRIMARY KEY)
- doctor_id (INTEGER REFERENCES doctors)
- name (VARCHAR(100))
- age (INTEGER)
- sex (VARCHAR(10))
- glucose (INTEGER)
- bmi (DECIMAL(5,2))
- blood_pressure (INTEGER)
- pedigree (DECIMAL(5,2))
- result (INTEGER)
- created_at (TIMESTAMP)

#### predictions
- id (SERIAL PRIMARY KEY)
- patient_id (INTEGER REFERENCES patients)
- result (INTEGER)
- created_at (TIMESTAMP)

## Modèle de Machine Learning

Le modèle utilise un XGBoost Classifier pré-entraîné sur des données réelles de diabète. Il prend en compte :

- **Glucose** : Niveau de sucre dans le sang (mg/dL)
- **BMI** : Indice de masse corporelle (kg/m²)
- **Âge** : Âge du patient
- **Sexe** : Genre (0=Femme, 1=Homme)
- **Tension artérielle** : Pression sanguine (mmHg)
- **Pedigree** : Fonction génétique (0.0-3.0)

## Développement

### Ajouter de nouvelles fonctionnalités

1. Modifier `main.py` pour ajouter les routes
2. Créer les templates HTML correspondants
3. Mettre à jour la base de données si nécessaire
4. Tester les fonctionnalités

### Tests

```bash
# Lancer l'application en mode développement
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Support

Pour toute question ou problème :
1. Vérifier la configuration de la base de données
2. S'assurer que toutes les dépendances sont installées
3. Vérifier les logs de l'application

## Licence

Ce projet est développé dans le cadre d'un projet académique pour DiabetoWeb.

---

**Note** : Cette application est destinée à un usage éducatif et de démonstration. Pour un usage en production, des mesures de sécurité supplémentaires doivent être mises en place. 