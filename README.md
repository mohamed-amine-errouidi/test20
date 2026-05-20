# DataPulse v4 — Analytics Engine

Plateforme d'analyse de données e-commerce avec authentification, exports, et gestion avancée des imports.

## 🆕 Nouveautés v4

### Authentification
- Login / Register / Logout avec sessions sécurisées (Flask-Login)
- Vérification email obligatoire avant connexion
- Jetons itsdangerous expirant après 1 heure
- Renvoi contrôlé de l'email de vérification
- Chaque utilisateur voit uniquement ses propres imports
- Mots de passe hashés avec bcrypt

### Gestion des imports
- ✅ Supprimer un import (bouton ✕ dans l'historique)
- ✅ Renommer un import (bouton ✏️)
- ✅ Pagination (10 imports par page)

### Filtres dashboard
- ✅ Filtrer l'historique par période (date début → date fin)
- ✅ Comparer 2 imports côte à côte (bouton ⇄)
- ✅ Filtrer la tendance de CA par période

### Exports
- ✅ Exporter les KPIs + données en **Excel** (`/export/excel/<id>`)
- ✅ Exporter un rapport en **PDF** (`/export/pdf/<id>`) — nécessite `reportlab`
- ✅ Exporter le graphique en **PNG** (bouton ↓ PNG)

### Sécurité
- ✅ Protection CSRF sur tous les formulaires et appels API (Flask-WTF)
- ✅ Rate limiting : signup, login, vérification, renvoi email, upload (Flask-Limiter)
- ✅ Variables d'environnement propres via `.env`
- ✅ Cookie de session `HttpOnly` + `SameSite=Lax`
- ✅ Structure SMS OTP optionnelle via Twilio Verify

### Gestion des erreurs
- ✅ Validation fichier vide
- ✅ Format invalide bloqué côté serveur et client
- ✅ Messages d'erreur clairs (colonnes manquantes, format incorrect)

## 🚀 Installation

```bash
# 1. Cloner / dézipper le projet
cd analytics_app_v4

# 2. Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Configurer l'environnement
cp .env.example .env
# Éditer .env et définir SECRET_KEY, SECURITY_PASSWORD_SALT et SMTP

# 5. Lancer
python app.py
```

Ouvrir http://localhost:5000 → créer un compte → vérifier l'email → importer un fichier Excel/CSV.

## 📦 Structure

```
analytics_app_v4/
├── app.py              # Routes application analytics + initialisation Flask
├── analytics.py        # Traitement fichiers, calcul KPIs
├── config.py           # Configuration par environnement
├── extensions.py       # Extensions Flask partagées
├── models.py           # Modèles SQLAlchemy
├── auth/
│   └── routes.py       # Login, signup, verify email, resend, SMS OTP hooks
├── utils/
│   ├── email.py        # Envoi email HTML
│   ├── sms.py          # Structure OTP SMS optionnelle
│   └── tokens.py       # Jetons itsdangerous
├── migrations/
│   └── 001_add_verification_columns.sql
├── requirements.txt
├── .env.example
├── templates/
│   ├── auth.html       # Login / Register
│   ├── verification_status.html
│   ├── emails/
│   │   └── verify_email.html
│   ├── index.html      # Page d'upload
│   └── dashboard.html  # Dashboard analytics
└── uploaded_files/     # Fichiers originaux sauvegardés (créé auto)
```

## 🌐 Déploiement Production

### Render
1. Pousser sur GitHub
2. Créer un PostgreSQL Render et copier son `DATABASE_URL`
3. Créer un Web Service Python
4. Build command : `pip install -r requirements.txt`
5. Start command : `gunicorn app:app`
6. Ajouter les variables d'environnement ci-dessous
7. Définir `APP_BASE_URL=https://votre-service.onrender.com`

### Variables d'environnement obligatoires en prod
```
DATABASE_URL=postgresql://...
SECRET_KEY=<token aléatoire 32+ caractères>
SECURITY_PASSWORD_SALT=<autre token aléatoire 32+ caractères>
FLASK_ENV=production
APP_BASE_URL=https://votre-domaine.com
SESSION_COOKIE_SECURE=true
MAIL_SERVER=smtp...
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=...
MAIL_PASSWORD=...
MAIL_DEFAULT_SENDER="DataPulse <no-reply@votre-domaine.com>"
RATELIMIT_STORAGE_URI=redis://...
```

### Recommandations Render / SaaS
- Utiliser PostgreSQL, pas SQLite, en production.
- Ajouter Redis pour `RATELIMIT_STORAGE_URI`, sinon les limites sont par instance.
- Mettre `SESSION_COOKIE_SECURE=true` seulement derrière HTTPS, ce qui est le cas sur Render.
- Utiliser un domaine vérifié pour l'expéditeur email afin d'avoir SPF/DKIM/DMARC.
- Faire tourner les migrations avant de servir du trafic lorsque le schéma change.
- Ne jamais stocker `.env`, clés SMTP, tokens Twilio ou base de données dans Git.

### Migration SQLite → PostgreSQL
Changer `DATABASE_URL`, recréer les tables avec `python app.py` ou, pour une vraie prod, ajouter Flask-Migrate/Alembic avant le lancement public. Si vous mettez à jour une base existante, appliquez d'abord `migrations/001_add_verification_columns.sql`.

### Bonnes pratiques sécurité modernes
- Comptes inactifs jusqu'à vérification email.
- Messages d'erreur génériques pour éviter l'énumération de comptes.
- Bcrypt pour les mots de passe, avec politique minimale forte.
- Rate limiting sur endpoints sensibles.
- Cookies `HttpOnly`, `SameSite`, `Secure` en production.
- Secrets séparés : `SECRET_KEY` et `SECURITY_PASSWORD_SALT`.
- Liens de vérification courts, signés, et expirant après 1 heure.
- SMS OTP prêt à brancher comme facteur additionnel, idéalement après vérification email.

## 📋 Format fichier attendu

Colonnes requises : `Date`, `Produit`, `Prix`, `Quantité`, `Ville`, `Statut`

Télécharger le template : http://localhost:5000/template

## 🔜 Roadmap (à venir)
- [ ] Celery pour traitement asynchrone des gros fichiers
- [ ] Cache Redis sur les KPIs
- [ ] Flask-Migrate/Alembic pour migrations versionnées
- [ ] Activation complète 2FA SMS/TOTP
