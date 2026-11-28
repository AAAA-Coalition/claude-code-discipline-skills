---
name: verifier-un-document-livre
description: >
  À invoquer AVANT de dire qu'un document livré est bon, complet, fidèle à sa
  source — ou qu'il lui manque quelque chose. Déclencheurs : « la fiche est
  conforme », « rien ne manque », « le PDF a perdu du contenu », « cette
  section est vide », « le champ est absent », « X occurrences trouvées »,
  ou toute phrase qui juge un livrable sur la foi d'une extraction de texte
  ou d'un `grep`. Couvre les fiches d'appel, les PDF envoyés à des tiers,
  les schémas, les exports Word. Écrit le 16/10/2026 après SEPT mesures
  fausses en une matinée, toutes de la même forme.
---

# Vérifier un document livré

## Ce qui s'est passé le 16/10, et pourquoi ce skill existe

La personne pour qui nous travaillons a vérifié avec moi une fiche d'appel
à propositions, section par section, en me demandant de confirmer chaque
point dans le PDF. En cinq étapes j'ai produit **sept mesures fausses**. Les
voici, parce que leur ressemblance est tout le sujet :

| # | Ce que j'ai affirmé | La réalité |
|---|---|---|
| 1 | « le PDF perd du contenu » | 557 mots contre 558 |
| 2 | « les polices ne sont pas embarquées » | ce sont les 14 polices de base, tout lecteur les a |
| 3 | « le séparateur est cassé » | il rend parfaitement ; c'était mon extracteur |
| 4 | « 93 documents hors sujet » | mon glob débordait sur d'autres dossiers |
| 5 | « un seul titre français » | il y en a **deux** ; mon motif exigeait un « et/du/de » |
| 6 | « `budget_overview_json` est vide » | je cherchais la clé `actions`, elle s'appelle `budgetTopicActionMap` |
| 7 | « la fiche omet la règle Chine » | elle la porte **3 fois** ; mon `grep` tronquait |

**Une seule cause, sept fois : j'ai conclu depuis un MOTIF au lieu de lire le
PASSAGE.** Un `grep` qui rend 0 et un `grep` dont le motif est faux sont
indiscernables depuis la sortie.

Et une huitième, structurelle : mon premier test « 0 phrase absente » portait
sur une source **tronquée** — j'avais pris les pages 59-61 alors que l'appel
commence page 58, parce que le lecteur PDF de mon interlocuteur affiche le
numéro **imprimé** et `pdftotext` compte les pages **physiques**.

## Les cinq gestes

### 1. Regarder la page, pas seulement son texte

```
pdftoppm -png -r 110 -f 1 -l 1 document.pdf page
```
puis **lire l'image**. C'est le seul moyen de voir une page à 80 % blanche,
un titre dans la mauvaise langue, un chevauchement, une section annoncée et
vide. Aucune extraction de texte ne les montre.

Le 16/10, `pdftoppm` était installé depuis toujours. Je ne l'avais jamais
utilisé : j'avais vérifié que le PDF ne **fuyait** rien, jamais qu'il
**montrait** quelque chose.

### 2. Lire le passage avant d'annoncer une absence

Avant d'écrire « absent », extraire les 300 caractères autour de chaque
occurrence et les **lire**. Un `grep -c` qui rend 2 ne dit pas lesquelles ni
si le motif couvre la formulation réelle — « budget » ne trouve pas
« EU contribution », et `[^.]{0,80}China` tronque.

### 3. Borner une source sur son identifiant, jamais sur un numéro de page

Un identifiant apparaît **aussi dans la table des matières**. Une page de
bloc porte, en plus, un intitulé que seul le bloc possède (`Indicative
budget`, `Expected Outcome`, `Specific conditions`). Sans ce test, le
bornage part à la page 2.

Et le numéro imprimé n'est pas le numéro physique.

### 4. Planter un témoin, et refuser de conclure sans lui

Ajouter à la source une phrase qu'on sait absente du livrable. Si le contrôle
ne la voit pas, il est **aveugle** : il sort en `2` (NON MESURABLE) et ne
rend **aucun** verdict.

Un script de comparaison fiche/source (interne au projet, non inclus dans ce
lot) fait exactement ça. Le 16/10 il a refusé **deux fois** de conclure —
une fois parce que ses bornes débordaient sur l'appel suivant, une fois parce
que son témoin n'était pas détecté. Les deux fois, le refus était juste.

### 5. Connaître la limite de son propre contrôle

Le bornage à la page fait **déborder le contenu des voisins** : sur une
fiche, six phrases « manquantes » appartenaient en réalité à la fiche de
l'appel voisin dans le même PDF. Toute phrase rendue comme absente doit être
confirmée par une recherche de **phrase exacte** avant d'être appelée une
perte.

Un contrôle dont on ne sait pas énoncer la limite rend des chiffres qu'on ne
sait pas lire.

## Le signal qui doit arrêter net

**Quand une mesure contredit la personne qui a regardé le document, c'est la
mesure qu'il faut suspecter en premier.** Le 16/10, « 2 % de mots
manquants » contredisait la personne qui voyait des trous. Elle avait
raison : les trous étaient de la mise en page, que mon instrument ne voit
pas.

## Ce que ce skill ne remplace pas

Il ne dit rien de la justesse du **fond**. Une fiche peut être fidèle à sa
source et inutilisable — 82 % d'annexes génériques, le budget en page 7
quand on le cherche en page 1. La fidélité et l'utilité sont deux
vérifications distinctes, et seule la seconde demande un humain.

Voir aussi [`eprouver-l-instrument`](../eprouver-l-instrument/SKILL.md) et
[`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md).
