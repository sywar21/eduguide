# EduGuide TN — version finale locale

Plateforme web d’orientation universitaire construite avec **React + Flask + MySQL + scikit-learn**.

Cette version utilise la **base réelle 2025** et remplace l’ancien questionnaire par un **calculateur de score** dynamique selon la section du baccalauréat. Elle ajoute aussi un **chatbot d’orientation** qui répond selon la section, le score et le centre d’intérêt de l’élève.

## Fonctionnalités principales

- page d’accueil conservée et modernisée ;
- inscription / connexion JWT ;
- exploration des filières avec base réelle 2025 ;
- comparaison de filières ;
- **Calcul de score** : choix de la section du bac + saisie des notes selon les matières de la section ;
- matières communes + matières spécifiques par section ;
- suppression des intérêts et matières préférées de l’ancien questionnaire ;
- **Chatbot intelligent gratuit** : l’élève saisit sa section, son score et un intérêt principal pour recevoir une réponse adaptée, sans GPT payant ;
- historique des calculs sauvegardé quand l’utilisateur est connecté ;
- inférence améliorée des **villes** et **universités** à partir des données du guide ;
- SQL corrigé pour remplacer les intitulés génériques restants par de vrais noms de formations.

## Base de données

Le fichier principal à importer est :

```text
backend/database/eduguide.sql
```

Cette base contient les tables principales :
- `gouvernorats`
- `universites`
- `institutions`
- `bac_sections`
- `filieres`
- `filiere_scores`
- `utilisateurs`
- `candidatures`
- `messages_chatbot`

L’application crée aussi automatiquement ses tables applicatives :
- `analyses_orientation`
- `analyses_recommandations`

## Important

Comme la base réelle est déjà importée à la main, garde dans `backend/.env` :

```env
AUTO_BOOTSTRAP_DB=false
```

## Structure

```text
backend/
  app/
    ai/
    routes/
    services/
    text_utils.py
    models.py
    serializers.py
    bootstrap.py
  database/
    eduguide.sql
    schema.sql
frontend/
  src/
    api/
    components/
    context/
    pages/
    styles/
```

## 1) Lancement local

### Prérequis

- Python 3.10+
- Node.js 20+
- MySQL 8+

### 2) Import de la base MySQL

Dans MySQL Workbench :

```sql
DROP DATABASE IF EXISTS eduguide;
CREATE DATABASE eduguide CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE eduguide;
```

Puis ouvrir le fichier :

```text
backend/database/eduguide.sql
```

et exécuter tout le script.

### 3) Backend

```bash
cd backend
cp .env.example .env
python -m venv venv
source venv/bin/activate  # Linux/macOS
# ou venv\Scripts\activate sur Windows
pip install -r requirements.txt
python run.py
```

### 4) Frontend

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

### URLs

- Frontend : `http://localhost:5173`
- Backend : `http://127.0.0.1:5000`
- Health check : `http://127.0.0.1:5000/api/health`

## 5) Configuration `.env`

### `backend/.env`

```env
FLASK_ENV=development
SECRET_KEY=eduguide-secret-key
JWT_SECRET_KEY=eduguide-jwt-secret
DB_HOST=localhost
DB_PORT=3307
DB_NAME=eduguide
DB_USER=root
DB_PASSWORD=root
DATABASE_URL=
FRONTEND_URL=http://localhost:5173
AUTO_BOOTSTRAP_DB=false
```

### `frontend/.env`

```env
VITE_API_URL=http://127.0.0.1:5000/api
```

## 6) Pages importantes

- `/` Accueil
- `/programs` Filières
- `/compare` Comparaison
- `/score-calculator` Calcul de score
- `/chatbot` Chatbot intelligent gratuit
- `/history` Historique
- `/login` Connexion
- `/register` Inscription

## 7) Conseils Windows

Si PowerShell bloque l’activation du venv ou `npm` :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Puis relancer les commandes dans le même terminal.

## 8) Relancer plus tard en local

### Backend

```powershell
cd C:\Users\ghanm\Downloads\eduguide_final\backend
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
python run.py
```

### Frontend

```powershell
cd C:\Users\ghanm\Downloads\eduguide_final\frontend
npm.cmd run dev
```

## 9) Remarque sur le calcul de score

Le calculateur utilise une configuration par section du bac avec matières communes et matières spécifiques.
Le score affiché est ensuite confronté aux **formules d’admission des filières** stockées dans `filiere_scores` / `filieres`.

## 10) Données corrigées

Le SQL inclus dans ce projet a déjà été corrigé pour réduire les intitulés génériques et améliorer les noms affichés.
En plus, le backend applique une logique d’inférence pour mieux afficher les **villes**, **universités** et **titres de filières** quand les données importées sont incomplètes ou bruitées.


## 11) Chatbot gratuit

Le chatbot de cette version ne nécessite **aucune installation supplémentaire**.
Il fonctionne déjà avec :
- la base MySQL du projet ;
- des règles intelligentes côté Flask ;
- les données réelles des filières.

Donc, pour utiliser le chatbot, vous n’avez **rien d’autre à installer** que les prérequis normaux du projet :
- Python
- Node.js
- MySQL

Aucun compte OpenAI, aucune clé API, aucun Ollama ne sont nécessaires dans cette version.


### Avis étudiants

La fiche filière permet aux utilisateurs connectés de publier, modifier et supprimer leur propre avis avec une note de 1 à 5. Les autres avis restent visibles avec la moyenne globale.
