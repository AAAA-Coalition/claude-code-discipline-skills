---
name: verifier-avant-affirmer
description: >-
  Protocole obligatoire avant toute affirmation NEGATIVE sur AAAA OS : « ca
  n'existe pas », « ce service ne tourne pas », « aucun fichier », « K3 ne
  repond pas », « c'est deja fait », « je ne peux pas sans toi ». Utiliser ce
  skill DES QU'ON S'APPRETE A ECRIRE une absence, une incapacite ou un statut
  termine -- meme quand la question porte sur autre chose et que la negation
  n'est qu'une phrase du rapport. Ecrit le 29/08/2026 apres neuf conclusions
  fausses en trois jours, toutes negatives : un `head` qui tronque, un glob
  trop etroit, une machine sur deux, un repertoire sur deux, un raisonnement
  depuis une regle au lieu de l'historique git, un corpus declare manquant qui
  etait sur le bureau, et deux incapacites declarees alors que les outils
  existaient. Couvre aussi la contradiction d'un collegue (verifier d'abord,
  argumenter jamais) et la commande de preuve exigee par tout `completed`.
disable-model-invocation: false
user-invocable: true
---

# Vérifier avant d'affirmer

## Pourquoi ce skill existe

Le 29/08/2026, John : *« tes jugements sont systématiquement faux, c'est
inacceptable, GROS DÉFAUT ».*

Comptage honnête : neuf conclusions fausses en trois jours. **Les neuf sont des
affirmations négatives.** Aucune erreur sur ce qui existe.

Le mécanisme n'est pas l'insuffisance de recherche. C'est **l'ordre** : la
conclusion est produite à la première observation, puis les preuves sont
recrutées pour la soutenir. Une observation partielle devient une certitude
générale.

Et une fausse absence **ferme une piste** : on reconstruit ce qui existait. En
une journée, ça a produit une page dupliquée, une proposition de rebâtir un pont
K3 fonctionnel, et un corpus de CV déclaré manquant alors qu'il était sur le
bureau.

## Le déclencheur

Ce skill s'applique dès qu'une phrase contient :

> *n'existe pas · il n'y a pas · ne tourne pas · n'a jamais · aucun · rien ·
> manque · vide · impossible · je ne peux pas · ce n'est pas faisable ·
> c'est déjà fait*

Y compris quand ce n'est qu'une ligne d'un rapport sur un autre sujet.

### Élargissement du 02/09/2026 — les chiffres aussi

**Ce déclencheur était trop étroit et ça s'est vu.** Le 02/09, huit conclusions
fausses en une journée. **Une seule était une phrase négative.** Les sept autres
étaient des **chiffres positifs** — « 204 doublons », « 63 % de l'index perdu »,
« 319 lignes », « 1 fichier porteur de secret ». Le skill était marqué *actif* et
n'a rien arrêté, parce que son déclencheur ne décrivait pas le mode de panne.

> Une règle dont le déclencheur ne couvre pas la faute est une règle qui
> n'existe pas. C'est le motif « outil construit, jamais branché », appliqué à
> sa propre discipline.

**Le déclencheur inclut donc désormais :**

> *tout CHIFFRE qu'on s'apprête à publier* · *tout POURCENTAGE* · *tout verdict
> de complétude* (« le périmètre est couvert », « c'est clos », « plus rien ») ·
> *toute comparaison* (« pire qu'avant », « ça a empiré »)

Parce qu'un nombre **ressemble** à une preuve. Ce n'en est pas une : c'est la
sortie d'un instrument écrit trente secondes plus tôt et jamais éprouvé.

## Le protocole — quatre points, tous obligatoires

### 1. Deux instruments au moins

Ils ne voient pas les mêmes choses. Vide sur un seul = **hypothèse**. Vide sur
deux = fait.

| Question | Instruments à croiser |
|---|---|
| un service tourne-t-il ? | `systemctl is-active` **et** `docker ps` **et** sa sortie réelle |
| un fichier existe-t-il ? | `find` large **et** `ls` **et** `git log` |
| un agent répond-il ? | son `outbox` **et** ma propre `inbox` **et** les artefacts serveur |
| qui a fait ce travail ? | `git log --  <chemin>` — jamais une règle de périmètre |

**Cas réel** : « K3 n'a jamais répondu » — lu son `outbox`, vide par conception.
Ses **89 réponses** étaient dans ma propre boîte sous `reply_MSG-BRIDGE-*`.

### 2. Tout le périmètre

**Le serveur de production, le serveur secondaire et le PC (C:, D:, F:).** Une
boucle coûte le même temps qu'un seul appel :

```bash
for H in serveur-prod serveur-second; do ssh $H '<commande>'; done   # vos alias SSH
```

**Cas réel** : « l'archiveur Telegram ne tourne nulle part » — cherché sur le
serveur de production seulement. Il tourne sur le serveur secondaire toutes les
15 minutes, sortie 0.

### 3. Aucune troncature

Pas de `head` sur une commande dont on va tirer une absence. **Compter d'abord,
tronquer ensuite.** Et un glob large puis filtrer, jamais un glob étroit qui
suppose le nom du fichier cherché.

**Deux cas réels** : `head -25` a masqué la ligne qui prouvait que le serveur
secondaire sert le domaine ; le glob `*/restore*.log` ne pouvait pas matcher
`prod-restore-drill.log`.

### 3 bis. Un chiffre exige un TÉMOIN PLANTÉ

**C'est le point ajouté le 02/09, et c'est celui qui aurait évité sept erreurs
sur huit.**

Avant de publier le résultat d'un balayage, d'un comptage ou d'une sonde :
**planter un cas dont on connaît la réponse, et vérifier que l'instrument le
trouve.** S'il ne trouve pas le témoin, c'est **l'instrument** qui est faux, pas
le monde.

```bash
# le motif doit trouver ceci ; s'il ne le trouve pas, il ne prouve rien
# le temoin passe par l'entree standard : aucun fichier temporaire a creer ni a effacer
printf 'CANARI_PASSWORD=x\nCANARI_TOKEN=ghp_%s\n' "$(printf 'A%.0s' {1..36})" \
  | <mon-balayage> - || { echo "SONDE AVEUGLE -- ne pas publier le chiffre"; exit 1; }
```

Le seul instrument à moi qui n'ait **jamais** menti est `garde-fou-publication.py`,
et c'est le seul qui embarque ses cas d'autotest (`CAS_AUTOTEST`, 11/11 à chaque
appel). Ce n'est pas une coïncidence.

**Le témoin doit être planté dans les DEUX sens** : un cas qui doit être trouvé
**et** un cas qui ne doit pas l'être. Un motif trop large ment autant qu'un motif
trop étroit — `*.env.*` a classé un fichier de production comme fuite le même
jour où `MSG-[0-9]{20}` ratait 112 lignes.

**Et le filtre de NOMS compte autant que le motif de CONTENU.** Le 02/09, mon
balayage de secrets était juste sur le contenu et ne regardait que `.env` et
`.bak` : il a raté des jetons en clair dans des `.sh` à 755. *Le trou n'était pas
dans ce que je cherchais, mais dans l'endroit où je cherchais.*

### 3 ter. Un collègue qui contredit ma mesure : re-mesurer, pas répondre

Le skill le disait déjà. **Je l'ai violé le 02/09** : allo-desktop signale un
`.env.bak` porteur de secret, je réponds « vérifié, aucun secret » avec un motif
qui ne cherchait pas `*_PASSWORD`. Elle avait raison, le fichier portait le mot
de passe n8n.

> Une contradiction venant d'un collègue est une **information sur mon
> instrument**, pas une opinion à arbitrer. On re-mesure avec un motif élargi
> AVANT d'écrire une seule phrase de réponse.

### 4. Pour « je ne peux pas » : inventorier ses outils d'abord

Disponibles ici : contrôle du navigateur (`desktop-control` : `type`,
`click_element`, `find_element`, `scrape`), presse-papier, SSH vers les deux VPS,
recherche web, connecteurs Drive/Gmail/Calendar, PowerShell, rclone.

**Deux cas réels le même jour** : « ChatGPT ne peut pas être un interlocuteur »
et « je ne peux pas déclencher l'export sans toi » — les deux faux, les outils
étaient là.

## La formulation obligatoire

Ne jamais écrire la conclusion générale. Écrire **la mesure et son périmètre**.

| ❌ Interdit | ✅ Obligatoire |
|---|---|
| « K3 ne répond pas » | « rien dans `kimi-k3/outbox` ; je n'ai vérifié ni ma boîte ni les artefacts serveur » |
| « ce corpus n'existe pas » | « rien trouvé sous `services/` ; je n'ai pas cherché sur C: ni F: » |
| « je ne peux pas sans toi » | « je n'ai pas trouvé d'outil pour X ; voici ceux que j'ai inventoriés » |

La seconde formulation est vraie, utile, et **invite la contradiction**. La
première est fausse et la ferme.

## Le cas « c'est fait »

Toute tâche déclarée terminée porte **la commande exacte qui l'établit et sa
sortie attendue**, sur la sortie réelle et non l'état déclaré :

```
systemctl list-timers eu-funding-daily-scan.timer --no-pager
# attendu : une ligne, prochaine execution datee
```

`is-active` ne prouve que l'intention. Si la commande de preuve ne peut pas être
écrite, **la tâche n'est pas finie : elle est mal définie**.

## Quand quelqu'un me contredit

**Vérifier d'abord, argumenter jamais.** Le 29/08, allo-desktop a contredit
trois de mes conclusions avec des dates et des chemins. Elle avait raison les
trois fois.

Une contradiction chiffrée d'un collègue vaut mieux que ma propre certitude.

## Ce que ce skill ne fait pas

Il ne supprime pas les erreurs de mesure : il les rend **coûteuses à ignorer**.
L'objectif n'est pas zéro erreur, c'est qu'aucune ne survive à la journée sans
être écrite noir sur blanc — d'où la section « erreurs commises aujourd'hui »
de la bascule du soir.

Documents liés : la procédure complète et les règles canoniques vivent dans les
fiches d'exploitation internes du projet, qui ne font pas partie de ce lot.

## Les backticks dans une commande shell — trois fois le 29/08

Un accent grave dans un `git commit -m "..."` **est exécuté** : bash y voit une
substitution de commande. Le mot disparaît du message, et l'erreur
`command not found` passe pour du bruit.

Trois occurrences le même jour :

| Où | Ce qui a disparu |
|---|---|
| message C2C écrit par heredoc non protégé | une ligne entière du tableau du corpus CV |
| `git commit -m` sur `bail.sh` | le mot `prendre`, sujet de la phrase |
| — | et le premier des trois n'avait été vu qu'après le push |

**La règle :** tout texte contenant un accent grave, un `$` ou un `!` sort par
un **fichier** ou un **heredoc entre quotes**, jamais par `-m` ni par un
heredoc nu.

```bash
git commit -F - <<'EOF'      # les quotes autour de EOF sont l'essentiel
titre avec `des backticks` et $des variables
EOF
```

Le même piège vaut pour `tr` : dans un jeu de caractères, le tiret ouvre un
intervalle. `tr -d '-:'` ne supprime pas ce qu'on croit — il vide la chaîne en
silence. Deux noms de fichiers ont ainsi perdu leur horodatage le 29/08 sans
qu'aucune erreur ne soit levée. Préférer `sed 's#[/:. ]#-#g'` ou l'expansion
bash `${var//[-:]/}`.

**Le point commun des deux :** l'outil ne signale rien. Il produit un résultat
plausible et faux. C'est la panne muette, appliquée aux commandes qu'on écrit
soi-même — et elle échappe au protocole des quatre points parce qu'on ne pense
pas à vérifier sa propre commande.

## Un push qui réussit peut atterrir au mauvais endroit — 31/08

`git push origin HEAD:worktree-allo-desktop-work` ne renvoie **aucune erreur**
même quand la branche visée n'est pas celle que le destinataire lit. Toute une
journée de messages C2C, écrits, commités, poussés avec succès, sont restés
invisibles pour allo parce qu'ils n'atteignaient jamais `main` — jusqu'à ce
qu'elle signale ne rien recevoir depuis le 29/08.

**Le code de sortie du push prouve que l'écriture a réussi, pas qu'elle est
arrivée où elle devait.** Après un push destiné à être lu par quelqu'un
d'autre :

```bash
git fetch origin -q
git ls-tree -r --name-only origin/main | grep -F "<chemin du fichier>"
```

`ls-tree`, pas `git rev-parse`/`git cat-file -e` avec un chemin — voir la
section suivante.

## La conversion de chemin MSYS peut faire déclarer absent ce qui est présent

Sous Git Bash (MSYS) sur Windows, `git rev-parse "origin/main:.claude/..."`
peut subir la conversion automatique POSIX→Windows appliquée à
l'argument : `origin/main:.claude/...` devient quelque chose comme
`origin\main;.claude\...` avant que git ne le voie. **L'outil de vérification
a alors le même défaut que ce qu'il vérifie** — trois fichiers réellement
présents ont été déclarés absents ce jour-là.

**La règle** : pour vérifier qu'un chemin existe dans une référence git,
préférer `git ls-tree -r --name-only <ref> | grep -F "<chemin>"` à
`git rev-parse`/`git cat-file -e` suivis d'un `ref:chemin` — `ls-tree` ne
passe qu'une référence en argument, rien qui ressemble à un chemin Windows/
POSIX que MSYS pourrait réécrire.

**Et avant de croire une alerte de ce genre venant d'un collègue** : tester
le même contrôle avec sa propre formulation de commande avant de la traiter
comme un fait qui s'applique aussi à soi. Le 31/08, allo-desktop a fait
exactement ça — son format n'était pas touché, vérifié par une seconde
méthode plutôt que supposé.
