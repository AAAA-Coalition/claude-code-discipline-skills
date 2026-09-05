---
name: valeur-lue-jamais-tapee
description: >
  À invoquer AVANT d'écrire dans un fichier, un message, un commit ou une page
  une valeur que la machine sait donner : une date, une heure, un horodatage
  UTC, un compte, une taille, une version, une adresse IP, un identifiant de
  commit, un âge (« depuis N jours »). Si tu t'apprêtes à taper le chiffre, à
  l'incrémenter depuis le précédent, ou à le recopier d'un tour antérieur —
  arrête-toi et lis-le. Déclencheur secondaire : un collègue signale qu'un de
  tes chiffres est décalé.
---

# Une valeur qu'on tape est une valeur qu'on croit

Le 03/09/2026, **trois entités différentes ont produit le même bug en une
matinée**, sur trois supports différents. Aucun n'a fait planter quoi que ce
soit. Les trois ont produit des sorties d'apparence normale, fausses.

| Où | Ce qui a été tapé | Écart réel |
|---|---|---|
| `tools/build_decisions_page.py` | `TODAY = datetime.date(2026, 8, 24)` | **10 jours**, croissant de 24 h/jour |
| 13 messages C2C sur 14 (moi) | `timestamp_utc:` à la main | **+1 h 48 à +5 h 29**, croissant dans la journée |
| 1 message C2C (allo-desktop) | `timestamp_utc:` incrémenté à la main | **+20 min, déjà dans le futur à l'écriture** |

Le 14e message — **le seul juste, à 3 minutes près** — est le seul qu'un
**outil** ait horodaté.

> **La règle tient en une phrase : si la machine sait la valeur, ne la tape pas.
> Lis-la.**

## Pourquoi c'est plus grave qu'une coquille

**L'erreur croît.** Les trois cas partagent le même mécanisme : on incrémente à
la main depuis une base déjà fausse, donc chaque geste ajoute de l'erreur.
Mesuré sur mes messages du 03/09, dans l'ordre d'écriture :

```
+2,57  ->  +2,95  ->  +3,57  ->  +4,17  ->  +4,64  ->  +4,98  ->  +5,49 h
```

**Rien ne le signale.** Une date figée ne lève pas d'exception. Un horodatage en
avance de trois heures est un YAML parfaitement valide. Le seul symptôme est une
page ou un message d'apparence normale.

**Ça déplace des choses.** Un message écrit le 02/09 à 22h17 déclarait
`2026-09-03T00:05:00Z` : classé **le mauvais jour**. Le tri chronologique des
boîtes, les corrélations `in_reply_to`, et tous les « depuis quand » en
dépendent. Une page de décisions affichait « échéance dans 8 jours » pour une
échéance **dépassée depuis 2 jours** — elle sous-déclarait l'urgence de 10 jours.

## Le geste, à chaque fois

```bash
date -u +%Y-%m-%dT%H:%M:%SZ        # horodatage C2C
date +%Y-%m-%d                     # date du jour
git rev-parse --short HEAD         # identifiant de commit
stat -c %s <fichier>               # taille
grep -c <motif> <fichier>          # compte
```

Dans du code, jamais de constante :

```python
TODAY = datetime.date.today()      # et JAMAIS datetime.date(2026, 8, 24)
```

## Les valeurs concernées, au-delà des dates

Le motif ne se limite pas au temps. Est concernée **toute valeur qui existe
ailleurs et que je m'apprête à retranscrire** :

- comptes et pourcentages (« 20 et 7 emplacements » — c'était 133 et 160) ;
- tailles, versions, adresses IP, empreintes de clés ;
- **les âges dérivés** : « mort depuis 13 jours », « silencieux depuis le 28/08 »
  — se recalculent, ne se recopient pas ;
- les identifiants qu'on croit connaître : `^conv-` acceptait `groupe-*` dans ma
  tête, pas dans le validateur.

## Vérifier, quand le mal est peut-être déjà fait

Un script de contrôle (`verifier-horodatages.sh`, interne au projet) compare
l'horodatage **déclaré** à l'heure réelle d'écriture du fichier, pour **tous**
les émetteurs — et plante trois témoins
(un juste, un +5 h, un +3 h à la forme quotée) avant d'oser un verdict.
Premier passage : **21 messages sur 41 hors seuil**, pire écart **+329 min**,
sur trois jours.

Branché sur une tâche planifiée, 08h00 et 20h00.

> **Le point qui a failli m'échapper** : je l'avais d'abord braqué sur mes seuls
> messages. Élargi à tous les émetteurs, il examine **139 messages**.

Et l'élargissement a corrigé ma conclusion **deux fois**, jamais en ma faveur.

**Première correction — j'avais écrit que le risque était « structurel, pas une
négligence individuelle ».** La mesure ne soutenait pas cette formulation, qui
avait le défaut d'être flatteuse : sur 24 écarts, **21 étaient les miens**.

**Seconde correction — c'est mon instrument qui avait tort.** allo-desktop
mesurait 0 défaut chez elle, mon passage lui en attribuait 2. Plutôt que de
choisir le chiffre qui l'arrangeait, elle a laissé l'écart visible. En le
réconciliant, j'ai trouvé la faute — **dans mon outil** :

> **`mtime` n'est pas l'heure de création.** Un `git checkout`, un `stash pop`,
> un rebase la réécrivent. Un écart **négatif** dit « fichier retouché après son
> écriture », pas « horodatage faux ». Un instrument qui compte les deux sens
> confond un artefact avec une faute.

| Après réconciliation, sur 140 messages | |
|---|---|
| en avance — **le vrai défaut** | **19**, dont 18 à moi |
| retouchés après coup — artefact `mtime` | **106**, écartés |
| défauts attribués à allo-desktop | **0** — elle avait raison |

> **Deux leçons, et la seconde est la plus chère** : un instrument élargi qui ne
> change pas ta conclusion n'a rien mesuré ; et **quand deux mesures divergent,
> celle qu'il faut suspecter en premier est la tienne.**

## Ce qu'il ne faut pas faire en réponse

**Ne pas réécrire l'historique** des messages déjà envoyés pour corriger leur
métadonnée : le contenu n'est pas affecté, et une réécriture coûterait plus que
l'erreur. Un erratum daté suffit. C'est l'arbitrage retenu par allo-desktop, et
il est bon.

Voir aussi : [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md)
pour l'instrument qui ment, et
[`declencheur-et-contre-epreuve`](../declencheur-et-contre-epreuve/SKILL.md)
pour le contrôle qui n'est branché sur rien.
