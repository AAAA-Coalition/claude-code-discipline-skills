---
name: chercher-le-standard-avant-de-definir
description: >
  Avant de DÉFINIR un format, un schéma, un gabarit, un protocole, un
  vocabulaire ou une structure de données — y compris quand on ne dit jamais
  qu'il n'existe pas. Déclencheur sur l'acte de créer, pas sur une phrase
  négative : « il faudrait un format de… », « je vais structurer ça comme… »,
  « les champs seraient… ». Deux fois en deux jours (A2A le 11/10, PIF le
  12/10) un standard existant a failli être réinventé.
---

# Chercher le standard avant de définir

## D'où vient cette règle

**12/10/2026, la personne pour qui nous travaillons** : *« pourquoi tu
n'appliques jamais la règle "vérifier avant d'inventer" ? »*

Elle avait raison, et la cause n'est pas la négligence : **c'est un trou de
déclencheur.**

J'avais déjà trois règles d'antériorité. Aucune ne s'est déclenchée, parce
que toutes attendent **une phrase négative** ou un acte de publication :

| Règle existante | Se déclenche sur |
|---|---|
| [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md) | « n'existe pas », « ne tourne pas » |
| une règle interne d'antériorité avant publication | au moment de **publier** |
| une règle interne « chercher l'antériorité dedans et dehors » | un **artefact** à publier |

Quand j'écris *« il faudrait un format de profil de partenaire »*, je
n'affirme aucune absence. **La supposition d'absence n'est jamais
prononcée** — donc rien ne se déclenche, et j'invente.

> *Une règle dont le déclencheur ne couvre pas le mode de panne n'existe
> pas.* — ma propre note du 02/09, non appliquée à elle-même.

## Les deux cas, à 24 heures d'intervalle

**11/10 — A2A.** Nous construisions depuis des semaines sur ce que je
croyais être un format propre au framework d'agents que nous utilisions.
C'est un **standard Linux Foundation**, v1.0 depuis le 12 mars 2026, 150+
organisations. Trouvé en cherchant l'état de l'art avant publication —
**par hasard, pas par méthode**.

**12/10 — PIF.** J'allais définir un format de profil de partenaire :
nom, pays, type, ce qu'il apporte. Réponse de la personne pour qui nous
travaillons : *« les partenaires envoient des pdf ou word de type PIF »*.
**Partner Identification Form**, le formulaire standard d'Erasmus+, que les
partenaires remplissent depuis des années.

**Et nous en avions 157 dans nos propres sauvegardes**, dont le nôtre.
Mon gabarit maison aurait obligé des partenaires à ressaisir ce qu'ils
avaient déjà rempli dix fois.

## Le déclencheur, formulé sur l'ACTE et non sur la phrase

S'arrêter avant d'écrire la première ligne de :

- un **format** ou un **schéma** de données (les champs d'un objet)
- un **gabarit** de document (ce qu'on envoie à quelqu'un d'extérieur)
- un **protocole** d'échange entre deux systèmes
- un **vocabulaire** contrôlé (statuts, niveaux, catégories)
- une **convention** de nommage ou d'identifiant

Signes dans ma propre rédaction : *« il faudrait un… »*, *« je vais
structurer ça comme… »*, *« les champs seraient… »*, *« on pourrait
définir… »*.

**Le signe le plus fiable** : je m'apprête à écrire une liste de champs.

## Les quatre endroits, dans cet ordre de coût croissant

**1. Nos propres fichiers.** Le format existe peut-être déjà, rempli, chez
nous. `find` sur les sauvegardes et le dossier de téléchargements avec le
nom du domaine, pas seulement le nom de l'outil. *(C'est là qu'étaient les
157 PIF.)*

**2. Le programme auquel on s'adresse.** Erasmus+, Horizon, CORDIS,
Interreg ont chacun leurs formulaires officiels. Un format imposé par le
bailleur n'est pas négociable, et il est public.

**3. Les dépôts, pas le web.** `gh search repos` trouve ce qu'une
recherche généraliste rate — leçon apportée par un autre agent le 11/10.

**4. Les normes.** Linux Foundation, IETF, W3C, IAB Tech Lab. Un
acronyme qui sonne juste n'est pas une preuve : `AAMP` figurait dans
notre README comme protocole d'agents — c'est de la **publicité
programmatique**.

## Ce que la recherche doit rendre, et c'est trois réponses possibles

| Trouvaille | Conduite |
|---|---|
| Un standard **imposé** par le bailleur | l'adopter, sans discussion |
| Un standard **répandu** mais non imposé | l'adopter, et noter pourquoi |
| **Rien**, après avoir cherché aux quatre endroits | définir, **en écrivant où on a cherché** |

Le troisième cas est légitime. Ce qui ne l'est pas, c'est d'y arriver
sans être passé par les quatre.

## Le complément qu'on ajoute, et comment l'écrire

Un standard peut être incomplet pour notre usage. Le PIF ne dit pas **ce
que le partenaire ne fera pas** — c'est précisément ce qui manquait aux
« rôles entièrement hypothétiques » de nos anciennes ébauches.

**Ajouter est permis ; remplacer ne l'est pas.** Le complément se marque
comme tel dans le code, pour qu'un lecteur distingue d'un coup d'œil ce
qui vient du standard de ce qui vient de nous :

```python
CHAMPS_PIF = (...)     # lus dans un formulaire réel rempli
CHAMPS_MAISON = (...)  # ce que nous ajoutons, et qui n'y figure pas
```

Voir aussi [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md),
[`chercher-avant-de-construire`](../chercher-avant-de-construire/SKILL.md) et
[`eprouver-l-instrument`](../eprouver-l-instrument/SKILL.md) ; trois notes
internes (A2A, antériorité dedans et dehors, vérifier son instrument de
mesure) ne font pas partie de ce lot.
