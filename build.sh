#!/bin/sh
# Génère index.html (document complet, hébergeable tel quel) à partir de guide.html.
SITE=https://quentinperry.github.io/guide-de-concert
{
  cat <<HEAD
<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="Le guide du spectateur de la Grande messe en ut mineur de Mozart, avec Bizet, Rutter et Rameau, par le chœur et l'orchestre de l'Académie du Palais royal.">
<meta name="theme-color" content="#080706">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="icones/favicon-32.png">
<link rel="apple-touch-icon" href="icones/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="Messe en ut">
<meta name="application-name" content="Messe en ut">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="canonical" href="$SITE/">
<link rel="alternate" hreflang="fr" href="$SITE/">
<link rel="alternate" hreflang="en" href="$SITE/?lang=en">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Académie du Palais royal">
<meta property="og:locale" content="fr_FR">
<meta property="og:url" content="$SITE/">
<meta property="og:title" content="Mozart, Grande messe en ut mineur : le guide du spectateur">
<meta property="og:description" content="Les clés pour écouter le concert : le programme, chaque mouvement de la messe, les paroles et un lexique. 10, 13, 16 et 18 décembre, Paris.">
<meta property="og:image" content="$SITE/partage.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="MOZART, Grande messe en ut mineur. Jean-Philippe Sarcos dirige le chœur et l'orchestre de l'Académie du Palais royal.">
<meta name="twitter:card" content="summary_large_image">
</head>
<body>
HEAD
  cat guide.html
  printf '\n</body>\n</html>\n'
} > index.html
