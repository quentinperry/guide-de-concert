# Guides de concert

Deux guides, deux sites autonomes publiés depuis ce dépôt :

- [Grande messe en ut mineur](https://quentinperry.github.io/guide-de-concert/) (décembre 2026), à la racine du dépôt ;
- [Lobgesang et Joe Hisaishi](https://quentinperry.github.io/guide-de-concert/lobgesang/) (Cirque d'Hiver, 25 mai et 3 juin 2027), dans [`lobgesang/`](lobgesang/).

## Grande messe en ut mineur

Guide du spectateur pour la *Grande messe en ut mineur* de Mozart (avec Bizet et Rameau), par le chœur et l'orchestre de l'Académie du Palais royal, sous la direction de Jean-Philippe Sarcos.

Site : https://quentinperry.github.io/guide-de-concert/

Version anglaise : https://quentinperry.github.io/guide-de-concert/en/ (redirige vers `?lang=en`, l'adresse suit la langue choisie)

<img src="qr-code.svg" alt="QR code vers le guide" width="200"> <img src="qr-code-en.svg" alt="QR code to the English guide" width="200">

### Fichiers

- `guide.html` : source de la page.
- `index.html` : page autonome générée par `./build.sh`, publiée sur GitHub Pages à chaque push sur `main`.
- `qr-code.png` et `qr-code.svg` : QR code vers le site, à imprimer (le SVG reste net à toutes les tailles).
- `qr-code-en.png` et `qr-code-en.svg` : QR code vers la version anglaise.
- `en/index.html` : raccourci `/en/` qui ouvre le guide en anglais.
- `photo-concert-800.jpg`, `photo-concert-1600.jpg` : photo d'ouverture, en deux tailles (téléphone, bureau et écrans haute densité).
- `rameau-la-nuit-partition.pdf` : partition du chœur participatif.
- `icones/`, `favicon.ico`, `manifest.webmanifest` : icône de la web app (le chef au centre de la photo) et nom affiché sur l'écran d'accueil (« Messe en ut »).
- `partage.jpg`, `partage-en.jpg` : images d'aperçu (1200 × 630) affichées quand on partage le lien, en français et en anglais.
