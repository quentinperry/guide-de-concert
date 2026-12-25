# Modèle de guide

Pour créer une nouvelle série :

1. Copier ce dossier dans `sites/` sous un nom court, par exemple `sites/nouveau-concert/`.
2. Dans `site.json`, changer `name`, `urlPath`, les métadonnées, le hero, la navigation, la playlist, le footer et la configuration `js`.
3. Remplacer `content.html` par les contenus français et anglais. Conserver les balises `main[data-lang]` et les placeholders `{{playlist:fr}}` / `{{playlist:en}}` si une playlist est utilisée.
4. Adapter `theme.css` et ajouter les fichiers dans `assets/`.
5. Lancer `python3 scripts/build.py`, puis `python3 -m unittest discover -s tests -v`.

Le dossier `_modele` est ignoré par le build. Une `urlPath` `/nouveau-concert/` publie le guide à `/nouveau-concert/` ; `/` est réservé au guide principal.
