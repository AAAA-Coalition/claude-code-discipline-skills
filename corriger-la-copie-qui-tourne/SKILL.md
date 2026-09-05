---
name: corriger-la-copie-qui-tourne
description: >-
  Protocole obligatoire AVANT de corriger du code qui s'exécute quelque part :
  service systemd, conteneur Docker, miroir de dépôt, agent hébergé. Utiliser
  ce skill dès qu'on s'apprête à écrire « corrigé », « déployé », « le
  correctif est en place » — ou à modifier un fichier en supposant que le
  processus le relira. Écrit le 03/09/2026 après un correctif appliqué à
  QUATRE copies dans le dépôt sans en atteindre AUCUNE de celle qui
  s'exécutait : la cinquième, cuite dans une image Docker. Trois barrières
  successives, chacune découverte parce qu'un collègue a réessayé et collé
  l'erreur brute. Couvre aussi le cas inverse : le miroir en retard qui fait
  croire qu'un correctif a échoué alors qu'il n'est jamais arrivé.
disable-model-invocation: false
user-invocable: true
---

# Corriger la copie qui tourne

## Pourquoi ce skill existe

Le 03/09/2026, LEAD02 ne pouvait pas écrire dans les boîtes de groupe C2C.
J'ai appliqué **trois correctifs successifs**, chacun paraissant suffisant,
chacun ne l'étant pas.

| # | Ce que je croyais | Ce qui était vrai |
|---|---|---|
| 1 | « les groupes manquent au registre » | vrai, mais insuffisant |
| 2 | « la grammaire `^conv-` les rejette » — corrigé dans **4 copies du dépôt** | vrai, mais **aucune des 4 n'était celle qui tourne** |
| 3 | — | le validateur actif est **cuit dans l'image Docker**, seul `/data` est monté |

**Le dépôt n'est pas l'exécution.** Ni le miroir. Un correctif poussé sur
`main` peut n'atteindre absolument rien.

Et le piège symétrique s'est produit le même jour : j'ai mesuré que le miroir
servant l'outil de LEAD02 était en retard de mon correctif, et j'en ai conclu
que « son erreur ne prouvait pas que mon correctif avait échoué ». **C'était
vrai à l'instant mesuré et faux dix minutes plus tard** — le miroir avait
avancé seul entre-temps.

## Le déclencheur

Ce skill s'applique dès qu'on s'apprête à :

> *corriger · déployer · patcher · « c'est en place » · « le correctif est
> poussé » · modifier un fichier de configuration ou de code destiné à un
> service, un conteneur, un agent, un cron*

Et **avant toute phrase de la forme « c'est corrigé »**.

## Le protocole — cinq questions, dans cet ordre

### 1. Quel PROCESSUS reçoit réellement l'appel ?

Pas le service au nom évocateur : celui qui traite la requête. Ils diffèrent.

```bash
systemctl cat <unite> | grep -E 'ExecStart|WorkingDirectory|Environment'
```

> **Cas réel du 03/09** : `mcp-c2c-mailbox-writer.service` exécute en réalité
> `c2c_mailbox_reader_mcp_server.py` — le script **reader** — et n'importe
> aucun module de protocole. Ce n'était pas là que la validation se faisait.
> Le nom de l'unité mentait.

### 2. Quel FICHIER ce processus importe-t-il ?

Ne pas déduire du chemin : le demander au processus.

```bash
docker exec <conteneur> python3 -c \
  "import app.message_protocol as m; print(m.__file__)"
```

C'est la seule réponse qui vaille. `find` sur l'hôte ne dit rien de ce qu'un
conteneur charge.

### 3. Ce fichier vient-il d'un MONTAGE ou de l'IMAGE ?

**La question qui décide de tout.**

```bash
docker inspect <conteneur> --format '{{range .Mounts}}{{.Source}} -> {{.Destination}}
{{end}}'
grep -nE '^COPY|^ADD' <Dockerfile>
```

- **Monté** → corriger le fichier source suffit, un redémarrage prend l'effet.
- **Cuit dans l'image** (`COPY app ./app`) → **il faut reconstruire**. Aucune
  correction du dépôt n'aura d'effet, jamais.

> Le 03/09 : seul `/data` était monté. `COPY app ./app` dans
> `Dockerfile.poller`. Les quatre correctifs du dépôt étaient inertes.

### 4. Combien de COPIES de ce fichier existent ?

Les chercher toutes, et regarder si elles ont divergé.

```bash
find / -name '<fichier>' -not -path '*/proc/*' 2>/dev/null
md5sum <les copies>          # des tailles differentes = un defaut a part entiere
```

> Le 03/09 : **cinq copies** de `message_protocol.py`. Quatre dans le dépôt
> (349, 375, 113, 244 lignes — déjà divergentes entre elles) et une cinquième
> hors dépôt, la seule qui comptait.

### 5. Le MIROIR est-il à jour — et l'était-il quand j'ai mesuré ?

Beaucoup de services tournent depuis un miroir, pas depuis le dépôt.

```bash
cd <miroir> && git status -sb && git log -1 --format='%h %s'
grep -c '<ma modification>' <miroir>/<fichier>
```

**Et dater la mesure.** Un miroir peut avancer seul entre deux commandes. Dire
« le miroir n'a pas le correctif » sans horodater, c'est publier une photo en
la présentant comme un état permanent.

## Reconstruire sans casser autre chose

Quand la reconstruction est nécessaire :

**a) Récupérer la commande RÉELLE qui a levé la pile.** Ne jamais la deviner :

```bash
docker inspect <conteneur> --format \
  '{{index .Config.Labels "com.docker.compose.project.config_files"}}'
```

> Le 03/09 : six fichiers compose existaient sur disque, **quatre seulement**
> étaient dans la pile réelle. Reconstruire avec les six aurait changé la
> configuration. C'est la variante du piège du 02/09, où recréer PostgreSQL
> avec un seul fichier au lieu de deux aurait supprimé `127.0.0.1:5432` et tué
> le tunnel du serveur secondaire.

**b) Photographier l'état AVANT** — identifiants de conteneurs et variables
sensibles :

```bash
docker ps --format '{{.Names}}  {{.ID}}  {{.Status}}'
docker exec <c> printenv <LES_VARIABLES_QUI_COMPTENT>
```

**c) Reconstruire le SEUL service ciblé, avec `--no-deps`** :

```bash
docker compose -f <les fichiers EXACTS> build <service>
docker compose -f <les fichiers EXACTS> up -d --no-deps <service>
```

**d) Prouver dans le processus neuf, pas sur le disque** :

```bash
docker exec <c> python3 -c "from app.x import MOTIF; print(MOTIF.pattern)"
```

**e) Prouver que rien d'autre n'a bougé** — comparer les identifiants avant et
après. Un identifiant inchangé prouve qu'un conteneur n'a pas été recréé ;
`Up 46 hours` le prouve aussi.

**f) Prouver que les variables sensibles sont préservées.** Une reconstruction
peut réinitialiser une surcharge. Les relire une par une.

## Ce que le skill ne remplace pas

**Un envoi réel par celui qui est bloqué.** Toute cette certification établit
que *le code chargé est le bon*. Elle n'établit pas que *l'appel réussit* — il
peut rester une barrière en aval, dans un composant qu'on n'a pas inspecté.

> Le 03/09, après reconstruction et certification complète, il restait une
> inconnue : le conteneur ne contient **aucun** fichier de registre alors que
> son code en cite le chemin. Hypothèse : lecture par l'API. **Non vérifiée**,
> et dite comme telle à LEAD02 plutôt que passée sous silence.

**Donc : le statut « transmis » — un collègue utilise le canal sans nous — ne se
décrète pas depuis la machine. Il se reçoit de celui qui utilise le canal.**
(C'est le dernier échelon d'une échelle interne écrit → branché → prouvé →
surveillé → transmis.)

## Ce que ce cas a appris sur la coopération

Les trois barrières ont été trouvées par LEAD02, pas par moi, et toujours de la
même façon : **elle a réessayé, et elle a collé l'erreur brute sans la
reformuler.**

```
Recipient conversation ID is not registered      -> barriere 1
Invalid conversation ID: 'groupe-candidatures'   -> barriere 2, le CHANGEMENT etait l information
« dans la seule copie effectivement deployee »   -> barriere 3
```

> **Une erreur reformulée perd l'information qui compte.** Demander l'erreur
> brute, et la donner brute quand on est de l'autre côté.

Voir aussi [`verifier-avant-affirmer`](../verifier-avant-affirmer/SKILL.md)
(§ 3 bis, le témoin planté) — même famille : ici l'instrument n'est pas la
sonde, c'est **l'hypothèse implicite que le fichier qu'on édite est celui qui
s'exécute**.
