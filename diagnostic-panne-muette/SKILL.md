---
name: diagnostic-panne-muette
description: >-
  Diagnostiquer un service, un timer ou une chaîne de production dont on
  soupçonne qu'il ne produit rien — typiquement un service `active` dont le
  journal est vide. Utiliser ce skill DÈS QU'ON S'APPRÊTE À ÉCRIRE qu'un
  service « ne produit rien », « est muet », « est mort », « ne journalise
  pas », ou à dresser une liste de services suspects à partir de
  `journalctl`, de `systemctl list-timers` ou d'un détecteur de fraîcheur.
  Écrit le 31/08/2026 après trois faux diagnostics le même jour : un agent
  de messagerie déclaré mort sur la foi d'un journal vide alors que
  `Result=success` et qu'il avait tourné le matin même, 14 services du
  serveur secondaire signalés suspects par le même raisonnement et tous
  vivants, et 21 faux « muets » produits
  par un `.service` ajouté à un nom qui l'était déjà. Couvre aussi les
  pièges de sonde : `st_mtime` après un rsync, un `state.json` figé pris
  pour la sortie de la chaîne, et un service qui échoue sans rien écrire.
disable-model-invocation: false
user-invocable: true
---

# Diagnostiquer une panne muette

## Pourquoi ce skill existe

Le 31/08/2026, en une seule matinée, j'ai produit trois listes de services
« qui ne produisent rien ». **Les trois étaient fausses**, et la première a
été transmise à une autre session avant d'être rétractée par un erratum en
priorité haute.

Le mécanisme est toujours le même : **je confonds le silence de mon
instrument avec le silence du service.** Un journal vide n'est pas une
absence de production — c'est une absence de journal. Ce sont deux faits
différents, et un seul des deux est mesuré.

Ce skill est le pendant positif de `verifier-avant-affirmer` : celui-là
interdit d'écrire l'absence, celui-ci dit **quoi mesurer à la place**.

## Le déclencheur

Ce skill s'applique dès qu'une phrase du rapport contient :

> *ne produit rien · muet · mort · ne journalise pas · aucune sortie ·
> ne tourne pas vraiment · service actif mais inutile · silencieux depuis*

Y compris — surtout — quand c'est une **liste** de services. Une liste
fausse est plus coûteuse qu'une affirmation fausse : elle est crédible par
son volume.

---

## 1. `is-active` prouve l'intention, jamais le résultat

`active` signifie que systemd a lancé le processus et qu'il ne s'est pas
terminé en erreur. Pour un `Type=oneshot` avec `RemainAfterExit`, ça reste
`active` indéfiniment après une exécution unique. Ça ne dit rien de ce qui
a été écrit.

**Chercher une sortie réelle**, dans cet ordre de préférence :

| Ce qui prouve | Ce qui ne prouve pas |
|---|---|
| un fichier écrit, daté d'aujourd'hui | `systemctl is-active` |
| une ligne en base (`SELECT MAX(fetched_at)`) | `systemctl status` en vert |
| un message reçu dans une boîte | un timer qui apparaît dans `list-timers` |
| une requête HTTP loggée côté serveur | un `.service` présent dans `/etc/systemd/system` |

C'est exactement le principe de notre détecteur de chaînes muettes
(`chaines_muettes.py`, interne au projet, non inclus dans ce lot) :
chaque chaîne y est décrite **par son artefact** (fichier, motif glob, requête
SQLite) et par le délai au-delà duquel son silence devient anormal — jamais
par son unité systemd. Avant d'écrire une sonde à la main, regarder si la
chaîne y est déjà déclarée dans sa configuration (`chaines_muettes.json`).

## 2. Un journal vide ne prouve rien non plus

C'est l'erreur du 31/08. Beaucoup de services de ce parc ne journalisent
rien du tout et fonctionnent parfaitement. **Lire l'état systemd à côté du
journal, jamais le journal seul :**

```
systemctl show <unit> -p Result -p ExecMainStatus -p ExecMainExitTimestamp
```

Trois champs, trois informations que `journalctl` ne donne pas :

- `Result=success` — la dernière exécution s'est bien terminée ;
- `ExecMainStatus=0` — le code de sortie réel du processus ;
- `ExecMainExitTimestamp` — **quand**, ce qui distingue « n'a jamais tourné »
  de « a tourné ce matin ».

Un `Result=success` avec un timestamp du jour et un journal vide décrit un
service **qui marche et qui ne parle pas**. Ce n'est pas une panne, c'est un
défaut d'observabilité — deux problèmes de gravité très différente.

## 3. Ne compter comme suspect que ce qui n'a JAMAIS tourné

La seule catégorie qui mérite d'apparaître dans un rapport :
`ExecMainExitTimestamp` vide ou antérieur au dernier déclenchement attendu du
timer. Tout le reste est du bruit.

Formulation obligatoire, sur le modèle de `verifier-avant-affirmer` :

| ❌ Interdit | ✅ Obligatoire |
|---|---|
| « ces 14 services ne produisent rien » | « ces 14 services ne journalisent rien ; `Result=success` sur les 14, dernière exécution datée du jour » |
| « l'agent de messagerie est mort » | « `journalctl -u <agent>-mailbox-poller` est vide sur 24 h ; je n'ai pas encore regardé `systemctl show` ni sa boîte » |

---

## Les pièges, datés, avec ce qu'ils ont coûté

### 31/08/2026 — un agent de messagerie déclaré mort sur un journal vide
`journalctl` vide → « ne produit rien ». **Faux** : `Result=success` et
dernière exécution le matin même. Le constat était déjà **parti vers une
autre session** ; il a fallu un erratum en priorité haute pour le retirer.
Coût : la crédibilité de tout le rapport qui l'accompagnait.

### 31/08/2026 — 14 services du serveur secondaire signalés par le même raisonnement
Même instrument, même conclusion, **appliquée en série**. Les 14 sont
vivants. Ils ne journalisent rien et tournent parfaitement. Une erreur de
méthode répétée quatorze fois ne devient pas une preuve : elle devient une
liste.

### 31/08/2026 — 21 faux « muets » par un suffixe en trop
La dernière colonne de `systemctl list-timers` est **déjà** le nom du
service (`foo.service`), pas celui du timer. Y ajouter `.service` interroge
`foo.service.service`, qui n'existe pas — et systemd répond sans erreur
franche. **Résultat : 21 unités classées muettes qui n'existaient tout
simplement pas sous ce nom.** Vérifier le nom d'unité avant d'en tirer un
comptage.

### 25/08/2026 — `st_mtime` après un rsync ou un `tar -x`
Un fichier restauré porte la date d'**origine**, pas celle de son écriture.
Une sauvegarde parfaitement transférée cette nuit-là paraissait vieille de
trois mois. Le détecteur lit donc `st_ctime` (changement d'inode), qui date
l'écriture réelle sur l'hôte. Piège documenté en tête du détecteur.
*(Nuance Windows : `st_ctime` y est la date de création. Les sondes de
production visent des hôtes Linux.)*

### 28/08/2026 — la mauvaise sonde : `docmost-review-sync`
Le détecteur le classait MUETTE parce qu'il surveillait `state.json`, figé
au 29/07. Le service, lui, appelait l'API sans interruption — environ onze
appels par cycle de 60 secondes. **Il n'était pas muet : il s'emballait**,
parce que son fichier d'état ne progressait plus et qu'il recommençait
indéfiniment (garde d'idempotence manquante).
Et le contre-diagnostic était lui aussi partiellement faux : ces appels
étaient des `POST /api/comments/`, qui est l'endpoint de **lecture** — il y
avait 1 commentaire au total, pas 14 255.
**Trois lectures successives d'un même service. La leçon n'est pas « mieux
regarder » : c'est nommer l'artefact et prouver que c'est le bon artefact
avant de mesurer sa fraîcheur.**

### 28-29/08/2026 — le test quotidien de restauration, l'échec sans trace
`ExecMainStatus=1` : il échoue. Et il ne produit aucune sortie de journal.
Relancé à la main le lendemain, ses 12 contrôles passent. **L'échec était
transitoire et sa cause restera inconnue.** Réparer à l'aveugle un service
muet, c'est deviner — la première réparation à faire sur un service muet
est de le faire parler.

---

## Les états à distinguer, et il n'y en a que trois

Repris de `chaines_muettes.py`, et c'est la partie la plus importante :

- **PRODUIT** — l'artefact est plus récent que le seuil propre à la chaîne.
- **MUETTE** — l'artefact existe et n'a pas bougé depuis plus que le seuil.
- **INCONNUE** — impossible de vérifier : hôte injoignable, fichier absent,
  requête en erreur, unité introuvable.

**INCONNUE n'est pas MUETTE.** Une sonde cassée qui crie « panne de
production » recrée exactement le bruit qui fait qu'on cesse de regarder.
Les trois faux diagnostics du 31/08 étaient tous des INCONNUE présentées
comme des MUETTE.

Corollaire : le seuil est **propre à chaque chaîne**. Un scan quotidien muet
depuis deux jours est suspect ; une veille hebdomadaire muette depuis deux
jours est normale. Un seuil unique produit du bruit, et le bruit fait qu'on
cesse de regarder.

## La séquence, à exécuter dans cet ordre

1. **Nommer l'artefact** de la chaîne — quel fichier, quelle ligne, quel
   message prouve qu'elle a produit ? Si on ne sait pas le nommer, le
   diagnostic ne peut pas commencer.
2. **Mesurer sa fraîcheur** (`st_ctime`, `MAX(...)`, `ls -lt`), pas celle du
   journal.
3. **Si l'artefact est vieux** : `systemctl show -p Result -p ExecMainStatus
   -p ExecMainExitTimestamp` pour savoir si le service a seulement tourné.
4. **Croiser un second instrument** : `docker ps`, la boîte aux lettres, la
   base, la sortie HTTP. Vide sur un seul instrument = hypothèse.
5. **Sur les deux machines.** `for H in serveur-prod serveur-second` coûte le
   même temps qu'un seul `ssh`.
6. **N'écrire dans le rapport** que ce qui n'a jamais tourné, avec la mesure
   et son périmètre — jamais la conclusion générale.

## Interdits

Aucune commande `systemctl` d'écriture (`start`, `stop`, `restart`,
`enable`, `daemon-reload`) sur du partagé sans validation humaine explicite :
plan écrit, marqué `<ATTEND CONFIRMATION HUMAINE>` dans le journal de
passation de l'équipe, pas d'exécution. Le diagnostic est en lecture seule ;
la réparation ne l'est pas.

Documents liés : le détecteur `chaines_muettes.py` et sa configuration
`chaines_muettes.json` (internes au projet, non inclus dans ce lot), et le
skill [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md) pour la
formulation d'une absence.
