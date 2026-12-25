# Guides de concert

Ce dépôt génère des guides de spectateur statiques, bilingues et autonomes. Le code commun est partagé ; le contenu, les réglages et les images de chaque concert sont isolés dans son propre dossier.

Sites publiés :

- [Accueil](https://quentinperry.github.io/guide-de-concert/) : redirige vers l’unique programme ayant `active: true`, actuellement Lobgesang ;
- [Grande messe en ut mineur](https://quentinperry.github.io/guide-de-concert/mozart/) à `/mozart/` ;
- [Lobgesang et Joe Hisaishi](https://quentinperry.github.io/guide-de-concert/lobgesang/) à `/lobgesang/`.

## Architecture

```text
shared/                  Socle commun, ne contient aucun texte de concert
├── css/guide.css        Mise en page et composants
├── js/guide.js          Language, mode salle, navigation et lexique
└── templates/           Page, hero, navigation, playlist, footer, dock et redirections

sites/
├── _modele/             Point de départ pour un nouveau guide, ignoré par le build
├── grande-messe/
│   ├── site.json        Métadonnées, dates, navigation, playlist et configuration JS
│   ├── content.html     Contenus français et anglais propres au concert
│   ├── theme.css        Palette et variantes visuelles
│   └── assets/          Photos, icônes, QR codes et partition
└── lobgesang/
    ├── site.json
    ├── content.html
    ├── theme.css
    └── assets/

scripts/build.py         Build et validation de tous les sites
tests/                   Tests reproductibles
.github/workflows/       Build, tests puis déploiement GitHub Pages
```

Les pages générées restent des fichiers HTML autonomes : CSS, configuration et JavaScript sont incorporés au build. Elles ne dépendent donc pas de chemins vers `shared/` une fois publiées.

## Construire localement

Prérequis : Python 3.11+ ; Node.js est utilisé pour vérifier la syntaxe JavaScript lorsqu’il est disponible.

```sh
python3 scripts/build.py
python3 -m unittest discover -s tests -v
```

Le résultat est écrit dans `dist/`, qui est ignoré par Git. Pour prévisualiser :

```sh
python3 -m http.server 8000 --directory dist
```

Puis ouvrir `http://localhost:8000/` pour suivre la redirection active, `http://localhost:8000/mozart/` et `http://localhost:8000/lobgesang/` pour les guides dédiés.

Commandes utiles :

```sh
python3 scripts/build.py --site grande-messe
python3 scripts/build.py --output /tmp/guides-preview
```

Le build échoue si un asset local manque, si une ancre ou une cible de navigation est absente, si un identifiant est dupliqué, si un placeholder n’est pas résolu, si un script généré est invalide ou si le nombre de guides ayant `active: true` n’est pas exactement égal à un.

## Créer un nouveau guide

1. Copier `sites/_modele/` vers `sites/nom-du-concert/`.
2. Dans `site.json`, définir notamment :
   - `name` : identique au nom du dossier ;
   - `active` : `true` uniquement pour le programme à afficher depuis `/`, `false` pour tous les autres ;
   - `urlPath` : URL publique dédiée, par exemple `/nom-du-concert/` ;
   - `baseUrl` : origine du site GitHub Pages ;
   - les métadonnées FR/EN, le hero, la navigation, la playlist et le footer ;
   - `js.storagePrefix` : préfixe unique pour ne pas partager le `localStorage` avec un autre guide ;
   - les étapes de lecture et les termes du lexique dans `js`.
3. Remplacer `content.html` par les deux blocs `<main data-lang="fr">` et `<main data-lang="en">`. Les placeholders `{{playlist:fr}}` et `{{playlist:en}}` insèrent le composant commun de playlist.
4. Adapter `theme.css` et ajouter les images dans `assets/`. Le build copie tout ce dossier sans liste à maintenir.
5. Construire et tester. Le nouveau guide est ensuite découvert automatiquement grâce à son `site.json`.

Chaque guide utilise une `urlPath` dédiée. `/` et `/en/` sont réservés aux redirections vers l’unique guide ayant `active: true`. Pour changer de programme actif, passer l’ancien guide à `false` et le nouveau à `true` ; le build refuse zéro ou plusieurs guides actifs. Les adresses `/?lang=en` et `/#en` sont également redirigées vers la version anglaise du guide actif.

## Modifier un guide existant

- **Textes des œuvres** : `sites/<guide>/content.html`.
- **Dates, accès, liens, titres, métadonnées et playlist** : `sites/<guide>/site.json`.
- **Couleurs et variantes visuelles** : `sites/<guide>/theme.css`.
- **Styles communs à tous les guides** : `shared/css/guide.css`.
- **Comportement commun à tous les guides** : `shared/js/guide.js`.
- **Images et documents** : `sites/<guide>/assets/`.

Après modification, lancer le build et les tests avant de committer.

## Déploiement

Le workflow `.github/workflows/pages.yml` s’exécute sur `main` pour toute modification de `shared/`, `sites/`, `scripts/`, `tests/` ou du workflow. Il :

1. vérifie le JavaScript commun ;
2. construit dans `_site` et valide les liens, ancres, assets et scripts ;
3. exécute les tests ;
4. déploie uniquement `_site` avec GitHub Pages.

Sur une pull request vers `main`, le même workflow exécute les étapes 1 à 3 sans rien déployer.

Le build génère `/` et `/en/` comme redirections vers le guide actif, puis chaque guide à son URL dédiée avec sa variante `/en/`. Les fichiers `index.html` générés ne sont plus commités : ils sont produits à chaque build.
