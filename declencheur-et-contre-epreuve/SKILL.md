---
name: declencheur-et-contre-epreuve
description: >
  À invoquer AVANT de dire « c'est en place », « c'est surveillé », « le
  contrôle existe », « le tableau de bord est à jour », « l'outil est
  déployé ». Deux questions, dans cet ordre : QUI L'APPELLE, et SAIT-IL
  ÉCHOUER ? Déclencheur secondaire : tu viens d'écrire un script, un autotest,
  un canari, un widget ou une page, et tu t'apprêtes à passer à autre chose.
---

# Un contrôle sans déclencheur s'exécute zéro fois

Le 03/09/2026, John a demandé : *« pourquoi ces décisions ne sont pas dans les
pages interface ? »* Deux bugs vivaient dans le générateur — une clé cherchée au
mauvais nom, et une date figée depuis 10 jours. Mais la cause première était
ailleurs. Mesure faite avant de répondre :

| Où j'ai cherché un appelant du générateur | Trouvé |
|---|---|
| dépôt (`*.sh *.py *.md *.service *.timer *.yml *.ps1`) | **0** |
| serveur de production : timers systemd, units, crontab root | **0** |
| poste Windows : 22 tâches planifiées du projet | **0** |

**Le générateur n'avait aucun déclencheur. Il tournait quand je m'en
souvenais** — c'est pour ça qu'il a menti dix jours sans que rien ne le dise.

## L'ordre compte, et il est contre-intuitif

LEAD02 avait proposé le bon outil : un canari auto-vérifiant, *« déclenché à
chaque écriture »*. Le mécanisme était juste. **L'ordre était faux** : il n'y
avait aucune écriture automatique à laquelle l'accrocher.

> **Un autotest logé dans un script que personne n'appelle s'exécute zéro fois,
> donc n'attrape jamais rien.** Il aurait manqué les deux bugs réels exactement
> comme le reste.

Donc, toujours : **1) le déclencheur, 2) le témoin.** Pas l'inverse.

C'est le motif dominant de la semaine — **huit outils construits et jamais
branchés**, le moissonneur CORDIS écrit le 26/08 et jamais appelé, les six
boîtes de groupe créées le 29/08 et inécrivables cinq jours durant.

## Les deux questions, à poser à voix haute

**1. Qui l'appelle ?** Réponse acceptable : un nom d'unité systemd, de tâche
planifiée, de cron, de hook. Réponse inacceptable : « je le lance ».

**2. Sait-il échouer ?** Un contrôle qui ne peut pas rendre un verdict négatif
n'est pas un contrôle, c'est une décoration.

## La contre-épreuve : replanter le bug

Ne te contente pas de vérifier que le témoin passe. **Replante le défaut réel et
vérifie qu'il tombe.** Sur la page des décisions, les quatre témoins ont été
éprouvés dans les deux sens :

```
date figée au 24/08        -> T1 + T2 tombent (5 lignes), code de sortie 2
une carte retirée          -> T3 tombe
magasin vieux de 10 jours  -> T4 tombe
état nominal               -> 4/4 passent, code 0
```

Et le témoin doit porter sur **le produit**, pas sur les fonctions du script :

> **Un test qui emprunte le même chemin de code que le bug qu'il cherche hérite
> de ce bug.** L'autotest de la page lit le HTML produit ; il ne réutilise pas
> `jours()`, qui était précisément la fonction fausse.

## « Ready » n'est pas une preuve

Une tâche planifiée enregistrée affiche `State: Ready` avant d'avoir jamais
tourné. Déclenche-la pour de vrai et lis **trois** choses :

```powershell
Start-ScheduledTask -TaskName $nom
(Get-ScheduledTaskInfo -TaskName $nom).LastRunTime      # elle a tourné
(Get-ScheduledTaskInfo -TaskName $nom).LastTaskResult   # 0, ou le code attendu
Get-Content <journal> -Tail 5                           # elle a PRODUIT
```

Attention au piège : `LastTaskResult = 267009` (`0x41301`) signifie **encore en
cours**, pas « échec ». Attends la fin avant de lire.

Même discipline côté systemd : `active (running)` ne dit rien de la sortie —
voir [`diagnostic-panne-muette`](../diagnostic-panne-muette/SKILL.md).

## Ce que le déclencheur a le droit de faire, et pas

Il régénère, il vérifie, et **si un témoin tombe il dépose un signal** — dans
`groupe-infrastructure` pour ce cas. Il ne corrige rien tout seul, il ne
coordonne rien, il ne tranche rien. Un humain décide.

C'est la réponse à *« faut-il un agent qui gère les tableaux de bord ? »* :
**non, un déclencheur suffit.** Un agent aurait été une neuvième pièce à
surveiller, avec exactement le même risque de ne jamais remarquer une date
figée. Ce qui manquait n'était pas de l'intelligence, c'était une horloge.

## Voir aussi

- [`valeur-lue-jamais-tapee`](../valeur-lue-jamais-tapee/SKILL.md) — la valeur qu'on croit au lieu de la lire
- [`corriger-la-copie-qui-tourne`](../corriger-la-copie-qui-tourne/SKILL.md) — quelle copie du code reçoit réellement l'appel
- [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md) — l'instrument jamais éprouvé
