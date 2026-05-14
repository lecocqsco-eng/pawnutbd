# Pawnut - Score de Nutrition Canine (SNC)

Application mobile-first pour évaluer la qualité nutritionnelle des aliments pour chien selon le protocole SNC v2.0. Idéale pour construire une base de données style Yuka pour chiens.

## Fonctionnalités

### Mobile-First Design
- � **Interface responsive**: Optimisée pour smartphone avec navigation en bas d'écran
- �📷 **Scanner de code-barres**: Champ dédié pour entrer/scanner les codes-barres
- 📝 **Nom du produit**: Champ pour identifier chaque produit
- 🏠 **Écran d'accueil**: Accès rapide au scan et à la saisie manuelle
- 📊 **Base de données locale**: Stockage automatique dans le navigateur (localStorage)
- 📋 **Historique des produits**: Vue de tous les produits scannés avec leurs scores

### Analyse Nutritionnelle
- 📷 **Analyse d'image**: Téléversez une photo de l'étiquette pour extraire automatiquement les informations nutritionnelles
- ✏️ **Édition manuelle**: Vérifiez et modifiez toutes les données extraites
- 📊 **Calcul SNC**: Score complet sur 100 points basé sur 10 composantes nutritionnelles
- 🤖 **IA intégrée**: Analyse des ingrédients avec Gemini 2.0 Flash (optionnel)

### Export de Données
- 📊 **Export Excel individuel**: Exportez un produit spécifique
- 📊 **Export base de données complète**: Exportez tous les produits scannés en un fichier Excel
- 📑 **Export Google Sheets**: Envoyez les données vers une feuille Google Sheets (optionnel)

## Installation

1. Installer les dépendances:
```bash
pip install -r requirements.txt
```

2. Installer Tesseract OCR (optionnel, pour l'analyse d'image):
   - Windows: Téléchargez et installez depuis https://github.com/UB-Mannheim/tesseract/wiki
   - Mac: `brew install tesseract`
   - Linux: `sudo apt-get install tesseract-ocr`

3. (Optionnel) Configurer l'API Gemini:
   - Créez un fichier `.env` basé sur `.env.example`
   - Ajoutez votre clé API Gemini

4. (Optionnel) Configurer Google Sheets:
   - Créez un compte service Google Cloud
   - Téléchargez le fichier JSON des credentials
   - Ajoutez le chemin dans `.env`

## Utilisation

1. Lancez l'application:
```bash
python app.py
```

2. Ouvrez votre navigateur sur `http://localhost:5000`

3. Sur mobile:
   - Entrez le code-barres du produit
   - Entrez le nom du produit
   - Prenez une photo de l'étiquette OU utilisez la saisie manuelle
   - Vérifiez et modifiez les données extraites
   - Calculez le score SNC
   - Le produit est automatiquement sauvegardé dans la base locale
   - Consultez l'historique dans l'onglet "Base"
   - Exportez la base de données complète en Excel

## Protocole SNC

Le Score de Nutrition Canine est basé sur 10 composantes:

1. **Protéines** (18 pts): Quantité, qualité et digestibilité
2. **Lipides** (8 pts): Quantité optimale
3. **Acides gras essentiels** (10 pts): LA, ALA, EPA+DHA, ratio Ω6:Ω3
4. **Glucides et fibres** (5 pts): Teneur en glucides et fibres
5. **Minéraux et ratio Ca:P** (15 pts): Calcium, phosphore, sodium
6. **Oligo-éléments** (9 pts): Zinc, fer, cuivre, sélénium, iode
7. **Vitamines** (6 pts): D3, A, E
8. **Qualité des ingrédients** (19 pts): Source protéique, splitting, transformation
9. **Densité énergétique** (5 pts): EM adaptée au type d'aliment
10. **Teneur en eau** (5 pts): Hydratation favorisée

Le score final est modulé par des facteurs de pénalité et de fiabilité.

## Structure du projet

```
pawnut/
├── app.py                      # Application Flask
├── snc_calculator.py          # Algorithme de calcul SNC
├── image_processor.py         # OCR et analyse d'image
├── index.html                 # Interface mobile-first
├── requirements.txt           # Dépendances Python
├── .env.example              # Exemple de configuration
└── README.md                 # Ce fichier
```

## Base de Données Locale

L'application utilise le localStorage du navigateur pour stocker:
- Tous les produits scannés
- Leurs scores SNC
- Leurs données nutritionnelles complètes
- Leurs codes-barres et noms

Cette base persiste entre les sessions et peut être exportée en Excel pour créer une base de données centrale style Yuka.

## Références

- FEDIAF 2024 - European Pet Food Industry Federation
- NRC 2006 - National Research Council
- WSAVA 2011 - World Small Animal Veterinary Association
- Atwater factors pour le calcul de l'énergie

## Licence

© 2026 Pawnut
