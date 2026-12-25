#!/bin/sh
# À lancer depuis le dossier lobgesang/. Génère index.html (document complet, hébergeable tel quel) à partir de guide.html.
SITE=https://quentinperry.github.io/guide-de-concert/lobgesang
{
  cat <<HEAD
<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="Le guide du spectateur du Lobgesang de Mendelssohn et des musiques de films de Joe Hisaishi, par le chœur et l'orchestre de l'Académie du Palais royal au Cirque d'Hiver.">
<meta name="theme-color" content="#0A060C">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="icones/favicon-32.png">
<link rel="apple-touch-icon" href="icones/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="Lobgesang">
<meta name="application-name" content="Lobgesang">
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
<meta property="og:title" content="Mendelssohn et Hisaishi au Cirque d'Hiver : le guide du spectateur">
<meta property="og:description" content="Les clés pour écouter le concert : le Lobgesang morceau par morceau, les paroles, les chansons de Totoro et de Ponyo, un lexique. 25 mai et 3 juin 2027, Paris.">
<meta property="og:image" content="$SITE/partage.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="LOBGESANG, Mendelssohn et Joe Hisaishi. Le chœur et l'orchestre de l'Académie du Palais royal sur la piste du Cirque d'Hiver.">
<meta name="twitter:card" content="summary_large_image">
</head>
<body>
HEAD
  cat guide.html
  printf '\n</body>\n</html>\n'
} > index.html
