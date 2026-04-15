# Deployment Guide

Ce projet Django peut etre deploie sur Railway avec :

- backend Django via Gunicorn
- frontend rendu par les templates Django existants
- fichiers statiques servis par WhiteNoise
- base MySQL distante

Le projet a ete prepare pour la production sans modification de la logique metier, des routes metier, des vues metier, des templates metier ou de l'auth legacy.

## 1. Ce qui a ete prepare

- lecture de `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` et `CSRF_TRUSTED_ORIGINS` depuis les variables d'environnement
- compatibilite avec les noms d'environnement generiques et les alias deja presents en `DJANGO_*`
- lecture de MySQL depuis les variables Railway/MySQL existantes
- `STATIC_ROOT` deja configure sur `staticfiles/`
- WhiteNoise deja branche dans le middleware et le storage
- demarrage production via `gunicorn`
- script `start.sh` qui lance `collectstatic` puis `gunicorn`

## 2. Fichiers utiles au deploiement

- `config/settings.py` : configuration production minimale
- `requirements.txt` : dependances Python de production
- `Procfile` : point d'entree web
- `start.sh` : lancement Gunicorn et collecte des statics
- `.env.example` : exemple de variables d'environnement

## 3. Preparation du depot GitHub

1. Verifier que l'application fonctionne en local.
2. Ajouter les fichiers modifies.
3. Committer les changements.
4. Pousser le projet sur GitHub.

Exemple :

```bash
git add .
git commit -m "Prepare Django project for Railway deployment"
git push origin main
```

## 4. Creer le projet Railway

1. Se connecter a Railway.
2. Creer un nouveau projet.
3. Ajouter le repo GitHub.
4. Ajouter un service MySQL dans le meme projet Railway.
5. Ouvrir le service web Django.
6. Verifier que Railway detecte bien le `Procfile`.

## 5. Build command et start command

Avec la structure actuelle, Railway peut s'appuyer sur le `Procfile`.

Commande de demarrage :

```txt
web: sh start.sh
```

Le script execute :

1. `python manage.py collectstatic --noinput`
2. `gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000}`

Si Railway vous demande des commandes explicites au lieu d'utiliser le `Procfile`, vous pouvez utiliser :

Build command :

```bash
python manage.py collectstatic --noinput
```

Start command :

```bash
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers ${GUNICORN_WORKERS:-3} --timeout ${GUNICORN_TIMEOUT:-120} --log-file -
```

## 6. Variables d'environnement a definir

Variables minimales recommandees :

```env
DEBUG=False
SECRET_KEY=une-cle-secrete-forte-et-longue
ALLOWED_HOSTS=votre-app.up.railway.app
CSRF_TRUSTED_ORIGINS=https://votre-app.up.railway.app

MYSQLHOST=...
MYSQLPORT=3306
MYSQLUSER=...
MYSQLPASSWORD=...
MYSQLDATABASE=...
```

Variables de securite utiles :

```env
DJANGO_SECURE_SSL_REDIRECT=True
DJANGO_SECURE_HSTS_SECONDS=31536000
DJANGO_SECURE_HSTS_INCLUDE_SUBDOMAINS=True
DJANGO_SECURE_HSTS_PRELOAD=False
DJANGO_USE_X_FORWARDED_HOST=True
DB_CONN_MAX_AGE=60
```

Notes :

- le projet accepte aussi `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` et `DJANGO_CSRF_TRUSTED_ORIGINS`
- pour Railway MySQL, les variables `MYSQLHOST`, `MYSQLPORT`, `MYSQLUSER`, `MYSQLPASSWORD`, `MYSQLDATABASE` sont deja compatibles avec la configuration actuelle

## 7. Base MySQL Railway

Apres ajout du service MySQL Railway :

1. Ouvrir les variables du service MySQL.
2. Recuperer l'hote, le port, l'utilisateur, le mot de passe et le nom de base.
3. Les recopier dans les variables du service web Django si Railway ne les injecte pas automatiquement dans le meme service.

## 8. Exporter la base locale

Export simple :

```bash
mysqldump -h 127.0.0.1 -P 3306 -u root -p --single-transaction --routines --triggers dentalsoft_db > dentalsoft_db.sql
```

Export avec creation de la base :

```bash
mysqldump -h 127.0.0.1 -P 3306 -u root -p --databases dentalsoft_db --single-transaction --routines --triggers > dentalsoft_db.sql
```

## 9. Importer la base distante

Import generique :

```bash
mysql -h VOTRE_HOST -P VOTRE_PORT -u VOTRE_USER -p VOTRE_DATABASE < dentalsoft_db.sql
```

Remplacer les valeurs par celles affichees par Railway.

## 10. Lancer l'application

Une fois les variables configurees :

1. Lancer le deploiement Railway.
2. Attendre la fin du build et du start.
3. Ouvrir l'URL publique Railway.

## 11. Verifications apres mise en ligne

Verifier au minimum :

1. la page de connexion s'affiche
2. l'auth legacy fonctionne
3. les dashboards admin, medecin et secretaire s'ouvrent
4. les CSS, Bootstrap, icones et images se chargent
5. les pages metier lisent bien la base MySQL distante
6. les fichiers statiques sont servis correctement

## 12. Commandes utiles localement

Verification Django :

```bash
python manage.py check
```

Collecte des statics :

```bash
python manage.py collectstatic --noinput
```

Lancement local :

```bash
python manage.py runserver
```

Par defaut, le projet demarre localement sur `127.0.0.1:8011` si aucun port n'est precise.

## 13. Points volontairement non modifies

Ces elements n'ont pas ete modifies pour eviter toute regression fonctionnelle :

- logique metier
- routes metier
- vues metier
- templates metier
- auth legacy
- modeles `legacy_app.models`
- navigation et roles

## 14. Points a surveiller mais non modifies

- aucune migration ou commande `migrate` n'a ete ajoutee automatiquement au demarrage afin de ne pas impacter la base legacy sans validation explicite
- `manage.py runserver` garde son comportement local actuel sur le port `8011`
- le projet suppose que la base MySQL distante contient deja le schema et les donnees attendues par la logique legacy
