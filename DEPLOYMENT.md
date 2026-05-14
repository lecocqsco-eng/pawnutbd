# Guide de Déploiement - Pawnut

## Déploiement sur Render (Gratuit)

Render est un service gratuit qui permet de déployer des applications Python. C'est la meilleure option pour Pawnut.

### Étape 1: Créer un compte GitHub

1. Allez sur https://github.com et créez un compte gratuit
2. Créez un nouveau repository pour votre projet Pawnut

### Étape 2: Push votre code sur GitHub

Depuis votre terminal dans le dossier `pawnut`:

```bash
# Initialiser git
git init

# Ajouter tous les fichiers
git add .

# Commit
git commit -m "Initial commit - Pawnut SNC App"

# Ajouter le repository GitHub (remplacez VOTRE_USERNAME et VOTRE_REPO)
git remote add origin https://github.com/VOTRE_USERNAME/VOTRE_REPO.git

# Push
git branch -M main
git push -u origin main
```

### Étape 3: Déployer sur Render

1. Allez sur https://render.com
2. Créez un compte gratuit (vous pouvez utiliser votre compte GitHub)
3. Cliquez sur "New +" puis "Web Service"
4. Connectez votre compte GitHub si ce n'est pas déjà fait
5. Sélectionnez votre repository Pawnut
6. Configurez le service:
   - **Name**: pawnut-snc (ou ce que vous voulez)
   - **Region**: Frankfurt (le plus proche de la France)
   - **Branch**: main
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
7. Cliquez sur "Create Web Service"

### Étape 4: Attendre le déploiement

Render va:
- Cloner votre code
- Installer les dépendances
- Lancer l'application
- Vous donner une URL publique (ex: `https://pawnut-snc.onrender.com`)

Le déploiement prend environ 2-5 minutes.

### Étape 5: Utiliser l'application sur votre téléphone

Une fois le déploiement terminé:
1. Copiez l'URL fournie par Render (ex: `https://pawnut-snc.onrender.com`)
2. Ouvrez cette URL sur votre téléphone
3. Ajoutez-la à vos favoris ou créez un raccourci sur l'écran d'accueil

### Note importante sur le mode veille

Render met en veille les applications gratuites après 15 minutes d'inactivité. La première demande peut prendre 30-60 secondes pour démarrer. C'est normal pour le service gratuit.

### Variables d'environnement (Optionnel)

Si vous voulez utiliser l'API Gemini ou Google Sheets:

1. Dans Render, allez dans votre service
2. Cliquez sur "Environment"
3. Ajoutez les variables:
   - `GEMINI_API_KEY`: votre clé API Gemini
   - `GOOGLE_SHEETS_CREDENTIALS_PATH`: chemin vers le fichier credentials (nécessite un stockage externe)

### Alternative: ngrok (Test local)

Pour tester rapidement sans déployer:

1. Installez ngrok: https://ngrok.com/download
2. Lancez votre application localement: `python app.py`
3. Dans un autre terminal: `ngrok http 5000`
4. ngrok vous donnera une URL publique temporaire
5. Utilisez cette URL sur votre téléphone (expire quand vous fermez ngrok)

## Services Alternatifs

### Railway (Gratuit)
Similaire à Render, instructions similaires: https://railway.app

### PythonAnywhere (Gratuit)
Spécialisé pour Python: https://www.pythonanywhere.com

## Problèmes Courants

**L'application ne démarre pas:**
- Vérifiez que toutes les dépendances sont dans requirements.txt
- Vérifiez le fichier Procfile

**L'application est lente au démarrage:**
- Normal pour le service gratuit (mode veille)

**Erreur de dépendance:**
- Vérifiez que les versions dans requirements.txt sont compatibles
