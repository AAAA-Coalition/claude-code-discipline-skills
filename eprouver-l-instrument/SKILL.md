---
name: eprouver-l-instrument
description: >-
  À invoquer AVANT de publier un CHIFFRE ou une CONCLUSION tirés d'un outil :
  « N agents se sont enchaînés », « le journal n'a pas bougé », « le parc est
  complet », « 0 divergence », « le flux a tourné ». Déclencheur : on s'apprête
  à affirmer quelque chose de POSITIF sur la foi de ce qu'un instrument a rendu.
  Différent de `verifier-avant-affirmer`, qui se déclenche sur une NÉGATION
  (« ça n'existe pas », « ne tourne pas ») : ici le danger n'est pas de
  conclure trop vite à une absence, mais de croire un nombre que l'instrument a
  mal produit. Écrit le 11/10/2026 après CINQ formes distinctes en une seule
  journée, et après qu'un auditeur a planté 17 défauts dans mes contrôles dont
  15 sont passés au VERT.
---

# Éprouver l'instrument avant de croire son chiffre

## Pourquoi ce skill existe

Le 11 octobre 2026, cinq instruments que j'avais écrits moi-même ont rendu
des résultats faux **sans jamais échouer** — ils rendaient un nombre, pas
une erreur.

Et le même jour, un agent collègue chargé de l'audit a planté **17 défauts**
dans mes quatre contrôles : **15 sont passés au vert**.

Un instrument qui se tait quand il n'a rien mesuré est plus dangereux
qu'un instrument absent, parce qu'il inspire confiance.

## Le déclencheur

**On s'apprête à écrire un chiffre, un état, ou une conclusion qu'un
outil a produits.** Pas une absence — une *présence*.

Exemples réels : « 2 agents se sont enchaînés », « le journal n'a pas
bougé », « 0 manque sur le parc », « COMPLET », « 3 agents distincts »,
« la délégation A2A fonctionne ».

> **Si la phrase est négative** (« ça n'existe pas », « aucun fichier »,
> « ne tourne pas »), c'est [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md)
> qu'il faut, pas celui-ci. Les deux ne se remplacent pas.

## Les cinq formes, toutes mesurées le même jour

### 1. Le garde qui ne peut pas sonner

Un contrôle comparait l'**âge** de données que le script venait de
régénérer. L'âge valait toujours zéro : **la branche d'alerte était
inatteignable**.

> **La question** : quelle valeur ferait sonner ce garde, et cette valeur
> est-elle atteignable dans le flux réel du programme ?

### 2. La fenêtre qui glisse

Compter des lignes de journal sur `-2 min`, avant et après une action.
Les anciennes sortent pendant que les nouvelles entrent : **le compte peut
ne pas bouger alors que l'événement a eu lieu**.

> **La règle** : compter dans un périmètre **fixe** — un identifiant
> d'exécution, une clé — jamais dans une fenêtre mobile.

### 3. Le mauvais interpréteur

Un script plantait sur un module absent. La conclusion « le service est
en panne » était fausse : le service utilise un **interpréteur dédié**
déclaré dans son unité.

> **La règle** : lancer ce que le service lance. Lire `ExecStart` et
> `Environment`, pas invoquer `python3`.

### 4. Le non-objet compté comme objet

Compter `__meta__` parmi les auteurs d'événements : **trois agents là où
il y en avait deux**.

> **La règle** : quand on compte des entités, **énumérer ce qu'on exclut
> avant de compter**.

### 5. Deux traitements pris pour une dépendance causale

Deux agents avaient tourné. En conclure que le second avait travaillé
**sur la sortie du premier** était un saut : un relais passif aurait
produit la même trace.

> **La règle** : pour prouver une dépendance, faire traverser un **témoin
> unique tiré à l'exécution**. Une valeur fixe pourrait venir d'un cache,
> d'un prompt ou d'une réponse apprise.

## Le protocole — trois points

### 1. Deux témoins, pas un

Un contrôle qui n'a jamais échoué n'a jamais été éprouvé. Mais **un
contrôle qui crie toujours n'est pas vigilant non plus** : il passe pour
consciencieux en étant cassé.

- un **défaut planté** qui doit le faire virer au rouge
- un **cas sain** qui doit le laisser vert

Sans le second, un garde bloqué en position « alarme » passe l'examen.

### 2. Nommer l'angle mort plutôt que le taire

Un instrument ne voit jamais tout. Ce qu'il ne voit pas doit être **écrit
dans sa sortie**, pas laissé à deviner.

Exemple : un contrôle qui sonde la racine d'un site ne voit pas les
sous-chemins. Il doit le dire — sinon « rien à signaler » se lit comme
« tout va bien », sur une porte ouverte sur un service mort.

### 3. Un code de sortie pour « je n'ai pas pu mesurer »

Jamais zéro. Les trois états :

| Code | Sens |
|---|---|
| **0** | mesuré, rien à signaler |
| **1** | mesuré, il y a quelque chose |
| **2** | **je n'ai pas pu mesurer** — ne rien conclure |

Un contrôle qui boucle sur une liste vide ne trouve rien et dirait
« complet ». C'est le défaut le plus grave trouvé le 11/10 : **mon
contrôle était vrai à vide**.

## Quand on corrige un instrument après l'avoir vu se tromper

C'est **admissible**, et c'est même la seule façon de progresser. La
règle, formulée le 11/10 par l'agent chargé de la veille :

> Toute modification d'un garde après observation est admissible **si
> l'ancienne version, le cas qui l'a fait échouer, et le nouveau résultat
> sont conservés**.

Ce qui rend un ajustement malhonnête n'est pas de corriger après coup —
c'est **d'effacer ce qu'on corrigeait**.

## Ce que ce skill n'est pas

Une invitation à la défiance générale. La plupart des instruments
fonctionnent, et douter de chaque chiffre coûterait plus que les erreurs
évitées.

Il s'applique quand **le chiffre va être publié** : dans un rapport, une
page, un message à une autre entité. Un chiffre qu'on regarde en passant
n'a pas besoin de ce protocole ; un chiffre sur lequel quelqu'un va
décider, si.

## Ce qui le distingue de `declencheur-et-contre-epreuve`

*Recouvrement partiel trouvé le 11/10 par un autre agent, en lisant les
sept skills publiés et non leur résumé. La distinction doit être dite, pas
supposée.*

Les deux portent sur des instruments. **Le moment diffère** :

| | `declencheur-et-contre-epreuve` | `eprouver-l-instrument` |
|---|---|---|
| **Quand** | avant d'affirmer qu'un contrôle **existe** | avant de publier un **chiffre** qu'il a rendu |
| **La question** | qui l'appelle, et sait-il échouer ? | ce nombre peut-il être faux sans que ça se voie ? |
| **Le défaut visé** | un contrôle **sans appelant** | un contrôle **qui répond mal** |

Un contrôle peut avoir un appelant, savoir échouer, **et compter trois
agents là où il y en a deux**. C'est ce cas-là, et lui seul, que ce
skill couvre.

**Si vous hésitez** : le premier répond à « est-ce surveillé ? », le
second à « ce chiffre est-il vrai ? ».

---

## Voir aussi

- [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md) — pour les affirmations **négatives**
- [`valeur-lue-jamais-tapee`](../valeur-lue-jamais-tapee/SKILL.md) — pour les valeurs qu'on s'apprête à **taper**
- [`declencheur-et-contre-epreuve`](../declencheur-et-contre-epreuve/SKILL.md) — « qui l'appelle, et sait-il échouer ? »
- une fiche d'exploitation interne sur les trois familles d'erreurs (non incluse dans ce lot)
