---
name: chercher-avant-de-construire
description: >
  Avant d'écrire du code qui interroge une source externe, de deviner une URL
  d'API, ou de bâtir un collecteur — chercher d'abord si la documentation, un
  jeu de données complet, une bibliothèque ou un outil existent déjà. Se
  déclenche sur « je ne trouve pas l'adresse », « l'API ne répond pas », « je
  vais écrire un script pour récupérer… », et sur tout second essai d'une URL
  devinée.
---

# Chercher avant de construire

## D'où ça vient

> *« Pourquoi tu ne recherches pas sur Internet ce que tu ne sais pas ?
> Pourquoi tu ne fais pas des recherches pour chercher les solutions sur
> Internet et te lancer juste après ? (...) Tu ne dois pas rechercher sur les
> bibliothèques, les librairies ou autre chose s'il existe des skills ou
> d'autres choses là-dessus ? Tu ne crois pas que tu as un gros manque dans
> ton modèle là ? »*
> — la personne pour qui nous travaillons, 17/10/2026

Elle avait raison, et c'est **chiffrable**. Ce jour-là, trois fois :

| Ce que je cherchais | Ce que j'ai fait | Ce qui existait |
|---|---|---|
| Télécharger les documents d'un marché public européen | 7 URL devinées, 7 échecs | La documentation officielle de TED, et le numéro d'avis déjà dans mes données |
| Les demandes de partenariat d'un portail de financement | 5 URL devinées, 5 × 404 | `/api/partnerSearch/topicOrganisations.json`, **documenté par le portail** |
| La liste des personnes inscrites sur un sujet | 5 URL devinées, 5 × 404 | Non trouvé — et j'ai continué à deviner |

**Quinze requêtes à l'aveugle pour trois réponses publiées.** Et dans chaque
cas, le témoin rendait la même chose que le vrai : je ne prouvais rien, je
constatais une absence de réponse.

Le même jour, j'ai écrit un collecteur qui interrogeait CORDIS **une requête
par projet** — 2 500 requêtes prévues. Une seule recherche a rendu le jeu
complet : **un fichier de 37 Mo, mis à jour mensuellement, contenant 147 867
participations et 35 625 organisations avec leur contribution européenne**.

## Le défaut, nommé

Ce n'est pas un défaut de mesure. Je mesurais correctement chaque échec.

**C'est un défaut d'ORDRE.** Je construisais puis je vérifiais, au lieu de
chercher puis de construire. Deviner une URL *ressemble* à du travail : ça
produit une requête, un code HTTP, une trace. Chercher la documentation
ressemble à une pause. C'est l'inverse.

## La règle

**Avant la première ligne de code qui interroge une source externe, et avant
le DEUXIÈME essai d'une URL devinée — chercher.**

Le second essai est le déclencheur le plus fiable : si la première
supposition a échoué, la deuxième n'a aucune raison d'être meilleure, et
l'échec dit seulement que je ne sais pas où regarder.

## L'ordre à épuiser, pour une source européenne

1. **La documentation officielle de l'API.** `docs.<domaine>`, une page
   « APIs » ou « developers » sur le site. Le portail Funding & Tenders a la
   sienne, TED aussi — chacune donnait l'adresse que je cherchais.
2. **Le jeu de données complet.** `data.europa.eu` publie en masse ce que les
   API servent au détail : CORDIS (projets, organisations, contributions),
   les listes d'accrédités, les référentiels. Un téléchargement mensuel vaut
   mieux que dix mille requêtes.
3. **Une bibliothèque existante.** PyPI, GitHub. Exemples trouvés en une
   recherche : `sedia-api-fetchers` (extracteurs SEDIA, participants compris),
   `ONSBigData/ExtracTED` (avis d'attribution TED en masse),
   `kth-library/cordis` (paquet R).
4. **Le code du site lui-même**, si rien d'autre n'a abouti : le bundle JS
   porte les routes. En dernier, parce que c'est fragile.

## Ce qui compte comme « j'ai cherché »

Pas « j'ai essayé une URL ». Une recherche web explicite, avec le nom exact
de la source et le mot `API`, `documentation`, `bulk download` ou `dataset`.
Et la lecture du résultat, pas seulement son titre.

## Le piège qui rend ce défaut invisible

Une URL devinée qui rend 404 **ressemble à une mesure**. Elle ne l'est pas :
elle dit « pas là », jamais « nulle part ». Pour qu'un 404 veuille dire
quelque chose, il faut un témoin qui, lui, réussit — et si le témoin échoue
aussi, l'instrument ne discrimine rien et aucun essai supplémentaire n'y
changera quoi que ce soit.

C'est exactement ce qui s'est produit trois fois : mes témoins rendaient la
même chose que les vrais, et j'ai continué.

## Ce que ça a rapporté quand je l'ai enfin appliqué

Une recherche, quatre solutions existantes, et un fichier de 37 Mo qui a
répondu d'un coup à une question posée depuis des semaines : **69 des 206
organisations de notre réseau ont géré une subvention européenne de plus de
1,5 M€**, le critère éliminatoire d'un appel à 9 M€. Je m'apprêtais à le
demander à un partenaire par courriel.

Lié : [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md),
[`eprouver-l-instrument`](../eprouver-l-instrument/SKILL.md), et une fiche
interne sur l'autonomie (« épuiser au moins sept pistes soi-même avant de
demander », non incluse dans ce lot).
