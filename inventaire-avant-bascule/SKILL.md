---
name: inventaire-avant-bascule
description: >-
  A utiliser avant de deplacer, cloner ou reconstruire une machine -- migration
  VPS, clone pour un collegue, reprise apres sinistre, montage d'un
  environnement identique -- ET plus generalement des qu'on s'apprete a ecrire
  qu'un inventaire est COMPLET : « tous les services sont couverts », « le
  perimetre est verifie », « il ne reste rien a transporter », « la liste est
  exhaustive ». Contrairement a `verifier-avant-affirmer`, qui protege les
  affirmations NEGATIVES, ce skill protege les affirmations POSITIVES de
  completude : l'erreur n'y est pas de conclure trop vite a une absence, mais de
  croire qu'une source unique connait tout l'etat d'une machine. Ecrit le
  01/09/2026 pendant la migration du serveur de production vers sa machine de
  remplacement, apres trois angles morts trouves en une matinee, tous du meme
  type.
disable-model-invocation: false
user-invocable: true
---

# Inventaire avant bascule

## Pourquoi ce skill existe

Le 01/09/2026, un garde-fou de migration a rendu **vert** trois fois de suite
alors qu'il manquait, dans l'ordre :

| Vague | Ce qui manquait | Poids | Trouve par |
|---|---|---:|---|
| 1 | `/var/lib/tunnel-client`, `/root/<agent>-workspace` | 147 Mo | la question `WorkingDirectory` |
| 2 | `/usr/local/{bin,sbin,libexec}` | 350 Mo | l'ajout de la question `ExecStart` |
| 3 | volumes Docker nommes, `/etc/letsencrypt`, `/home/<compte-ops>` | 18,4 Go | l'abandon de systemd comme source |

**Les trois fois, l'erreur n'etait pas dans la reponse. Elle etait dans la
question.** Le garde-fou mesurait correctement. Il mesurait la mauvaise chose.

Et la vague 3 contenait une seconde base PostgreSQL que le plan appelait « la
base » au singulier de bout en bout. Symptome si on l'ignore : le service
demarre `active` sur une base vide, sans une seule erreur au demarrage.

## Le declencheur

Ce skill s'applique **avant** d'ecrire l'une de ces phrases :

- « le perimetre est complet / verifie / couvert » ;
- « tous les services sont pris en compte » ;
- « il ne reste plus rien a transporter » ;
- « l'inventaire est exhaustif » ;
- « la machine cible est identique a la source ».

Il s'applique aussi des qu'un **script** est cense produire cette garantie a
votre place. Un garde-fou herite des angles morts de qui l'a ecrit.

## La loi

> **Aucune source ne connait tout l'etat d'une machine.**
> Un inventaire construit sur une source unique est aveugle, et son silence
> ressemble exactement a une couverture complete.

Corollaire operationnel : **on ne cherche pas mieux, on cherche ailleurs.**
Ameliorer la requete adressee a systemd n'aurait jamais revele les volumes
Docker.

## Les huit sources, et ce que chacune ignore

Interroger **au moins six** avant de declarer un inventaire complet. Chaque
ligne dit ce que la source **ne peut pas** voir -- c'est cette colonne qui
travaille.

| # | Source | Commande | Aveugle a |
|---|---|---|---|
| 1 | systemd — repertoires | `systemctl show U -p WorkingDirectory` | les binaires eux-memes |
| 2 | systemd — binaires | `systemctl show U -p ExecStart` | tout ce qui n'est pas un service |
| 3 | cron, par utilisateur | `/var/spool/cron/crontabs/*` + `/etc/cron*` | ce qui est lance a la main |
| 4 | Docker — volumes **nommes** | `docker volume ls` puis `inspect --format '{{.Mountpoint}}'` | rien, mais **personne ne pense a la poser** |
| 5 | Docker — montages bind | `docker inspect --format '{{range .Mounts}}...'` | les volumes nommes |
| 6 | serveur web | `grep -rE 'root\|ssl_certificate' /etc/nginx/` | les certificats hors de son arbre |
| 7 | comptes et repertoires personnels | `/etc/passwd` (UID>=1000), `du -sh /home/*` | ce qui appartient a root |
| 8 | etat non-fichier | UID/GID, `iptables -S`, `sysctl`, `list-unit-files --state=enabled`, `findmnt`, `apt-mark showmanual` | tout le contenu |
| 9 | **caches d'execution** | `du -sh ~/.cache/* /var/cache/* \| sort -rh \| head` | rien -- mais personne ne pense a la poser |

### La neuvieme source a ete ajoutee le 01/09, apres coup

`litellm-gateway` echouait sur `prisma NotConnectedError`. Le moteur de
requetes Prisma est un binaire **telecharge au premier lancement** et range
dans `/root/.cache/prisma` + `/root/.cache/prisma-python` : **238 Mo**.

**Aucune des huit premieres questions ne pouvait le trouver.** Ce n'est ni un
repertoire de service, ni un binaire du PATH, ni un volume Docker, ni une
configuration. C'est un cache -- et un cache peut etre porteur.

### La requete qui remplace six diagnostics successifs

Interroger **toutes les directives porteuses de chemin**, pas seulement
`ExecStart`. Sur la migration du 01/09 : 153 chemins distincts, ecart residuel
**2**, la ou six pannes avaient ete diagnostiquees une par une.

```bash
{ systemctl list-unit-files --type=service --state=enabled --no-legend | awk '{print $1}';
  systemctl list-timers --all --no-legend --no-pager | awk '{print $NF}'; } | sort -u |
while read u; do
  case "$u" in ''|n/a|*@.service) continue;; esac
  systemctl show "$u" -p ExecStart -p ExecStartPre -p ExecStartPost -p ExecStop \
    -p EnvironmentFile -p Environment -p WorkingDirectory -p StateDirectory \
    -p ConfigurationDirectory -p ConditionPathExists -p AssertPathExists \
    -p BindPaths -p BindReadOnlyPaths -p ReadWritePaths --value 2>/dev/null
done | grep -oE '/[A-Za-z0-9._/@+-]{6,}' | grep -vE '^/(proc|sys|dev|run|tmp)/' | sort -u
```

### Les quatre pieges verifies le 01/09

**Le champ, pas la ligne.** `ExecStart` n'est pas une chaine, c'est une
structure : `{ path=X ; argv[]=... ; start_time=[n/a] ; status=0/0 }`. Un
`grep -oE '/[^ ;"]+'` y peche `/a]` dans `[n/a]`. Lire `path=` explicitement.

**Un `path=` relatif n'est pas un chemin absent.** Il est resolu depuis le PATH
de systemd : c'est un binaire de la distribution, et l'ecarter est correct.

**Le repertoire nomme « sauvegarde » peut heberger du code de production.** Une
exclusion qui raisonne sur le **nom** d'un repertoire, pas sur son **usage**,
ecarte 82 Mo de code vivant sans un message.

**Le leurre.** `/opt/tunnel-client` existait, vide depuis huit semaines ; le
vrai repertoire de travail etait `/var/lib/tunnel-client`. Un chemin qui
existe et qui porte le bon nom n'est pas une preuve.

## Le bruit tue le garde-fou

Premier essai de la question corrigee : **21 signalements, dont 19 faux** --
`/usr/lib/systemd`, `/usr/lib/apt`, `/usr/lib/sysstat`, fournis par la
distribution. Causes : un test d'egalite la ou il fallait un prefixe, et un
`startswith("/opt/x/")` qui ne reconnaissait pas `/opt/x` sans barre finale.

> **Un garde-fou qui crie sur du bruit finit par etre ignore, et c'est ainsi
> qu'on rate le vrai signal.** Il y en avait deux, noyes dans les dix-neuf.

Tenir une liste explicite de ce qui est **fourni par la distribution** et ne se
transporte donc jamais. Le silence sur ces chemins-la est un travail, pas une
negligence.

## Les regles de transport qui trahissent en silence

- **Ordre des regles rsync** : un `--include` doit **preceder** l'`--exclude`
  qui l'englobe. Rsync applique la premiere regle qui correspond ; inverses,
  l'inclusion est ecartee avant d'etre vue, **sans aucun message**.
- **`ssh` imbriques et stdin** : le `ssh` interne lance par `rsync -e` consomme
  stdin. Si le script arrive par un heredoc sur stdin, ce `ssh` avale la suite
  et le transport se tronque en silence. Ajouter `< /dev/null`.
- **Liens symboliques** : `/etc/letsencrypt/live/` n'est **que** des liens vers
  `archive/`. Copies en fichiers pleins, le renouvellement casse -- des mois
  plus tard, loin de la migration.
- **`--numeric-ids`** : preserve les proprietaires **par numero**. Si l'UID
  n'existe pas sur la cible, les fichiers appartiennent a un chiffre et tout
  service qui `User=` dessus refuse de demarrer.

## Ce qui se copie a chaud, et ce qui ne se copie pas

| Contenu | A chaud ? | Pourquoi |
|---|---|---|
| blobs adresses par contenu (modeles LLM, couches d'images) | **oui** | immuables |
| arborescence de code, configuration | oui, puis re-synchroniser | ecritures rares |
| **data directory d'une base** | **non** | copie pendant qu'elle ecrit = incoherente |

**Le point de non-retour n'est pas la bascule DNS. C'est la premiere ecriture
en base sur la cible.** Avant, revenir coute un enregistrement inverse. Apres,
deux bases divergent et il faut choisir laquelle perdre.

## La procedure

1. **Chercher l'anteriorite dans ses propres traces** (chez nous, un script
   qui interroge d'une seule commande les taches, la documentation et les
   memoires de l'agent) avec des motifs **separes**, jamais une phrase. Une
   requete etroite rend zero, et ce zero
   ne prouve rien.
2. **Interroger six sources au moins** dans le tableau ci-dessus, sur la
   **source** et sur la **cible**, et comparer.
3. **Terminer chaque bloc distant par `echo "[fin]"`** et verifier qu'on voit
   le marqueur. Sans lui, une sortie tronquee ressemble a une sortie vide.
4. **Faire auditer par quelqu'un qui n'a pas ecrit le garde-fou.** Les trois
   angles morts du 01/09 venaient tous de la meme personne que le garde-fou.
5. **Nommer ce qu'on ecarte sciemment.** 14 Go d'archives ont ete laisses sur
   place ce jour-la, et c'est dit. Une reduction de perimetre non annoncee se
   lit comme une couverture complete.
6. **S'arreter avant l'irreversible** et faire trancher un humain.

## Les verbes qui trompent — mesures du 01/09

Trois paires de verbes qui se ressemblent et ne font pas la meme chose. Les
trois ont produit une panne le jour de la bascule.

| On croit faire | Ce qui se passe reellement | Le bon verbe |
|---|---|---|
| `systemctl mask` sur une unite de `/etc/systemd/system` | **echoue** : `File … already exists` | `disable` |
| `systemctl enable` un timer | l'arme pour le prochain **demarrage**, ne le lance pas | `enable --now` |
| `docker compose up` | applique le fichier **declare** | `docker inspect` de la production dit comment elle tourne **reellement** |

Le second est le plus couteux : 19 timers `enabled`, **0 dans `list-timers`**,
et **0 ligne de sortie** sur sept watchdogs. Un `is-enabled` vert, une
production morte.

> **Verifier l'effet, jamais l'intention.** `is-enabled` dit une intention.
> `list-timers` et le journal disent un effet.

## Ce qui est partage hors des deux machines

C'est le danger le moins intuitif d'une bascule. Certaines ressources vivent
ailleurs et n'admettent **qu'un seul ecrivain**. Quand la cible recoit une copie
de l'identite de la source, les deux se les disputent -- **et la source, qu'on
garde comme filet, est abimee aussi.**

| Ressource | Ce qui arrive si les deux tournent |
|---|---|
| Jeton de bot (Telegram, Slack…) | deux `getUpdates` -> **409**, chacun vole les messages de l'autre, **des DEUX cotes** |
| Timer de renouvellement de certificat | course sur l'enregistrement TXT, quota de duplicats consomme |
| **Port distant ouvert par tunnel inverse** | `remote port forwarding failed for listen port N` |
| Runner CI auto-heberge | deux runners homonymes se disputent la file de jobs |
| Depot git partage | poussees concurrentes |

**Consequence sur l'ordre :** desarmer la source **AVANT** d'armer la cible. Il
y aura une fenetre de deux ou trois minutes ou aucune ne produit -- c'est le
prix pour n'en avoir jamais deux qui produisent.

**Et penser aux tunnels inverses** : ils tiennent des ports sur une *troisieme*
machine, et un `systemctl stop` de la liste evidente ne les inclut pas.

## Apres la copie a froid : l'ecart borne

Entre l'instant de la copie et l'instant du desarmement, **la source continue de
produire**. L'ecart est borne, mesurable, et **invisible si on ne compte pas**.

Sur la migration du 01/09 : **11 lignes sur 2 795 467**, ingerees pendant les
47 minutes separant les deux instants. Rejouees par `\copy` + table de transit
+ `INSERT … ON CONFLICT DO NOTHING`, pour qu'une reexecution ne double rien.

> Les deux bases repondaient. Les deux index fonctionnaient. **Seul le comptage
> revelait l'ecart.**

## Ce que ce skill ne fait pas

Il ne remplace pas [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md),
qui traite les affirmations negatives, ni
[`diagnostic-panne-muette`](../diagnostic-panne-muette/SKILL.md), qui traite un
service `active` qui ne produit rien. Les trois se suivent :
**inventorier** avant de bouger, **verifier** avant de conclure a une absence,
**diagnostiquer** quand le vert ment.
