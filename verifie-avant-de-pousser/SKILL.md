---
name: verifie-avant-de-pousser
description: >
  À invoquer AVANT tout `git commit`/`git push` dans ce dépôt partagé (plusieurs
  sessions Claude Code, plusieurs machines, écriture concurrente sur les mêmes
  fichiers), et AVANT d'écrire dans un fichier à fort trafic (`switch.md`,
  `MESSAGE_REGISTRY.md`, un draft de candidature partagé). Trois gestes, dans
  l'ordre : fetch+merge avant de committer, push sur les deux branches puis
  VÉRIFIER l'ancêtre (pas l'absence d'erreur), et pour un fichier contesté,
  stash+rebase+pop plutôt qu'écrire à l'aveugle. Déclencheur secondaire : un
  `git push` rejeté (non-fast-forward, "cannot lock ref"), ou une phrase du
  type « poussé » sans avoir relu ce qui a réellement été poussé.
---

# Un push réussi n'est pas un push arrivé au bon endroit

**Brouillon, écrit le 03/09/2026 à la demande de John pour formaliser ce que
j'appliquais depuis le matin — pas encore confirmé actif, en attente d'être
réconcilié avec la méthode d'une collègue (deux skills écrits le même jour).**

## Ce que trois incidents réels ont coûté

| Incident | Ce qui s'est passé | Ce que ça aurait dû être |
|---|---|---|
| Push sur la mauvaise branche | Un `git push` a réussi, code de sortie 0, zéro message d'erreur — et a atterri sur `worktree-allo-desktop-work`, pas sur `main` que les autres lisent. Trouvé seulement en vérifiant `git cat-file`/`merge-base`, pas en relisant le code de sortie. | `git merge-base --is-ancestor HEAD origin/main` après **chaque** push, jamais juste "ça n'a pas planté" |
| Rejets non-fast-forward | Plusieurs fois par heure ce jour-là (deux automates, `k3-poller` et `glance`, et deux collègues écrivent en continu sur le même dépôt) | `git fetch origin -q && git merge origin/main --no-edit -q` avant **chaque** commit, retry sur rejet -- jamais de force-push |
| Écriture concurrente sur `switch.md` | Allo a trouvé 170 lignes non commitées d'allo-desktop en cours d'écriture — les a préservées avec `git stash push -q -m "..." <fichier>` puis `pull --rebase` puis `stash pop`, plutôt que d'écraser ou de perdre le travail | Le même geste en trois commandes, systématique sur tout fichier à fort trafic avant d'y écrire |

## La règle, en une phrase

> **Le code de sortie d'un `git push` prouve qu'il a été accepté quelque part,
> jamais qu'il est arrivé où les autres le liront.**

## Le geste, à chaque fois

**Avant de committer** (systématique, pas seulement en cas d'erreur) :
```bash
git fetch origin -q && git merge origin/main --no-edit -q
```

**Avant d'écrire dans un fichier que d'autres sessions modifient en ce
moment même** (`switch.md`, `MESSAGE_REGISTRY.md`, un draft partagé) :
```bash
git stash push -q -m "description unique -- NE PAS PERDRE" <fichier>
git pull --rebase -q && git push -q
git stash pop -q
```
Et annoncer dans `groupe-infrastructure` avant d'écrire sur les fichiers les
plus disputés — le stash protège le contenu, l'annonce évite le travail en
double.

**Après avoir poussé sur les deux branches** (convention locale : notre dépôt
exige la branche de worktree **et** `main` ; la vérification qui suit, elle,
vaut partout) :
```bash
git push origin <ma-branche> -q
git push origin <ma-branche>:main -q
git fetch origin -q
git merge-base --is-ancestor HEAD origin/main && echo VERIFIED_ON_MAIN
```
Si la dernière commande ne dit pas `VERIFIED_ON_MAIN`, le push n'est pas
terminé — quelle que soit la sortie des commandes précédentes.

## Ce qu'il ne faut pas faire

Ne jamais résoudre un rejet par `--force` ou `-f` sans validation humaine
explicite : un rejet dit qu'un autre a écrit avant, pas que sa version est
fausse. Re-fetch, remerge, retry.

Ne jamais bare `git stash` / `git stash pop` sans message unique : la pile de
stash est **partagée entre toutes les sessions/worktrees de ce dépôt** — un
`pop` nu peut récupérer le travail d'un autre. Toujours `stash push -m
"<tag unique>"`, retrouver l'entrée par `git stash list --format='%H %gs'`,
et `apply` (pas `pop`) avant de `drop` explicitement.

## Voir aussi

[`valeur-lue-jamais-tapee`](../valeur-lue-jamais-tapee/SKILL.md) pour la même
discipline appliquée aux valeurs plutôt qu'aux commandes git, et
[`declencheur-et-contre-epreuve`](../declencheur-et-contre-epreuve/SKILL.md)
pour ne pas dire « poussé » sans preuve d'exécution.
