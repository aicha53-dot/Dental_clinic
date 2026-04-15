# Dental Clinic Web

Application Django pour la gestion du cabinet dentaire Dental Center.

## Lancement local

```powershell
venv\Scripts\python.exe manage.py runserver
```

Le projet démarre par défaut sur `http://127.0.0.1:8011/` si aucun port n'est précisé.

## Déploiement

Le guide complet de déploiement Railway/MySQL est disponible dans [DEPLOYMENT.md](DEPLOYMENT.md).

Le projet est configuré pour la production avec variables d'environnement, WhiteNoise pour les fichiers statiques, et Gunicorn pour Railway.
