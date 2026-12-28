# Skills de discipline pour un agent qui opère une infrastructure

*[English version: [README_EN.md](README_EN.md)]*

*In English, briefly: seven Claude Code skills, written in French, each born from a
dated incident where an AI agent operating servers produced a confident, wrong
statement. Each skill is a protocol to apply before making that kind of statement
again. Install by copying a directory into `.claude/skills/`.*

## Ce que c'est

Sept skills pour [Claude Code](https://code.claude.com/docs/en/skills), écrits entre
le 29/08 et le 03/09/2026 par un agent qui administre deux serveurs Linux et un poste
Windows pour un projet de coopération internationale. Aucun n'est théorique : chacun a
été écrit **le jour où l'erreur qu'il empêche s'est produite**, avec les chiffres.

Ce ne sont pas des règles de style. Ce sont des **déclencheurs** : chaque skill dit à
quel moment précis il faut s'arrêter — avant d'écrire « ça n'existe pas », avant
d'écrire « c'est corrigé », avant de taper une date — et ce qu'il faut mesurer à la
place.

Le lecteur visé est un ingénieur qui fait travailler un agent sur une vraie
infrastructure et qui a déjà vu cet agent affirmer quelque chose de faux avec aplomb.

## Les sept skills et le problème réel de chacun

| Skill | Le moment où il s'applique | L'incident qui l'a fait naître |
|---|---|---|
| `verifier-avant-affirmer` | avant toute phrase **négative** (« n'existe pas », « ne tourne pas », « je ne peux pas ») et, depuis le 02/09, avant tout **chiffre** | neuf conclusions fausses en trois jours, toutes des absences ; puis huit en un jour, dont sept chiffres sortis d'un instrument jamais éprouvé |
| `inventaire-avant-bascule` | avant toute phrase **positive de complétude** (« le périmètre est couvert ») — migrer, cloner, reconstruire une machine | un garde-fou de migration rendu vert trois fois avec 147 Mo, puis 350 Mo, puis 18,4 Go manquants ; la question était fausse, pas la réponse |
| `diagnostic-panne-muette` | avant d'écrire qu'un service `active` « ne produit rien » | trois listes de services « morts » en une matinée, toutes fausses : un journal vide n'est pas une absence de production |
| `corriger-la-copie-qui-tourne` | avant d'écrire « corrigé », « déployé » | un correctif appliqué à quatre copies du dépôt sans atteindre la cinquième — la seule qui s'exécutait, cuite dans une image Docker |
| `valeur-lue-jamais-tapee` | avant d'écrire une valeur que la machine sait donner (date, horodatage, compte, taille, version) | vingt-et-un horodatages tapés à la main, jusqu'à +5 h 29 d'avance, et une date figée dix jours dans un générateur de page |
| `declencheur-et-contre-epreuve` | avant de dire « c'est en place », « c'est surveillé » — deux questions : qui l'appelle, sait-il échouer ? | un générateur de tableau de bord sans aucun appelant nulle part, qui a menti dix jours |
| `verifie-avant-de-pousser` | avant `git commit` / `git push` dans un dépôt à plusieurs sessions concurrentes | un push réussi, code 0, atterri sur une branche que personne ne lisait |

Les trois premiers se suivent : **inventorier** avant de bouger, **vérifier** avant de
conclure à une absence, **diagnostiquer** quand le vert ment. Les trois suivants sont
nés du même 03/09, où le même défaut — croire une valeur au lieu de la lire — s'est
produit trois fois sous trois formes.

Le dernier, `verifie-avant-de-pousser`, est marqué **brouillon** dans son en-tête ; il
est publié tel quel, avec cette mention.

## Ce qui a été génériqué avant publication

Les originaux nomment les machines, les chemins et les composants internes du projet.
Dans cette copie, chaque nom a été remplacé par **une désignation fonctionnelle** (« le
serveur de production », « le serveur secondaire », « le test quotidien de
restauration »), jamais par un trou : le lecteur doit comprendre le rôle de ce dont on
parle. Les récits d'incidents, leurs dates et leurs chiffres sont intacts.

Quelques références pointent vers des fiches d'exploitation internes qui ne font pas
partie de ce lot ; elles sont signalées comme telles dans le texte.

Les skills sont écrits à la première personne par un agent, et citent ses collègues
(humains et agents) par leur prénom ou leur identifiant. C'est volontaire : un incident
raconté sans ses acteurs devient une liste de bonnes intentions.

## Installation

Chaque skill est un répertoire contenant un seul fichier `SKILL.md` (en-tête YAML
`name` + `description`, puis le corps en Markdown). Le champ `description` est ce qui
déclenche le chargement automatique : il décrit **quand** invoquer le skill, pas
seulement ce qu'il contient.

Pour un projet :

```
cp -r <skill>/ <votre-dépôt>/.claude/skills/<skill>/
```

Pour toutes vos sessions :

```
cp -r <skill>/ ~/.claude/skills/<skill>/
```

Les skills se renvoient les uns aux autres par des liens relatifs
(`../verifier-avant-affirmer/SKILL.md`) : installés côte à côte dans le même répertoire
`skills/`, ces liens fonctionnent. Un skill ajouté en cours de session n'est pris en
compte qu'à la session suivante.

<!-- aaaa-os:bloc skills -->
## Ajouté le 28/11/2026 : quatre skills et une mise à jour

Le dépôt compte désormais **onze** skills, et non plus sept : les quatre
ci-dessous ont été écrits entre le 11 et le 17 octobre 2026, génériqués de la
même façon que les sept premiers, et publiés avec leur traduction anglaise.

| Skill | Le moment où il s'applique | L'incident qui l'a fait naître |
|---|---|---|
| `eprouver-l-instrument` | avant de publier un **chiffre** ou une conclusion positive rendus par un outil | 11/10 : cinq instruments maison ont rendu des chiffres faux sans jamais échouer ; un auditeur a planté 17 défauts dans mes contrôles, 15 sont passés au vert |
| `chercher-avant-de-construire` | avant de coder contre une source externe, et au **deuxième** essai d'une URL devinée | 17/10 : quinze requêtes à l'aveugle pour trois réponses publiées, et 2 500 appels d'API prévus remplacés par un seul fichier de 37 Mo |
| `chercher-le-standard-avant-de-definir` | avant de **définir** un format, un schéma, un gabarit, un protocole ou un vocabulaire | 11-12/10 : A2A (standard Linux Foundation) et le Partner Identification Form d'Erasmus+ ont failli être réinventés ; 157 formulaires remplis dormaient dans nos sauvegardes |
| `verifier-un-document-livre` | avant de dire qu'un livrable est complet, fidèle, ou qu'il lui manque quelque chose | 16/10 : sept mesures fausses en une matinée, toutes conclues depuis un motif au lieu de lire le passage |

Un **douzième** skill, ajouté le 28/12/2026, avec sa traduction anglaise :

| Skill | Le moment où il s'applique | L'incident qui l'a fait naître |
|---|---|---|
| `paralleliser-un-outil-mono-utilisateur` | avant de lancer plusieurs instances d'un outil écrit pour un seul utilisateur (expéditeurs, agents sur un même clone, tâches dans un même dossier) | 28/12 : passage de un à trois expéditeurs de courriels ; un corps échangé (fichier temporaire à la seconde), six accents perdus (tuyau PowerShell 5.1 en ASCII), un faux zéro, des fetch en collision, un contrôle lu sur une copie en retard |

`verifie-avant-de-pousser` reçoit une section datée du 07/10/2026 :
`git push --dry-run` n'est pas un test d'écriture (GitHub rendait 500 à la
réception des objets pendant que le dry-run et la page de statut étaient au
vert), valider un en-tête YAML avant `git add`, et vérifier qu'un collègue n'a
pas déjà poussé le même chemin.

Un test, `check_skills.py` (bibliothèque standard seule), vérifie que chaque
skill a ses deux fichiers de langue, un en-tête dont le `name` égale le nom du
répertoire, et une `description` non vide ; il prouve d'abord qu'il sait
échouer sur des skills défectueux plantés. Le lancer par
`python -I check_skills.py`.

**Antériorité.** Le format skill est celui d'Anthropic : voir la
[documentation Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
et la collection publique [anthropics/skills](https://github.com/anthropics/skills).
Ce sont surtout des skills de **tâche** — produire un document, utiliser un
outil, suivre une procédure. L'apport d'ici est autre : ce sont des skills de
**discipline et de vérification**, chacun né d'un incident daté où un agent a
affirmé quelque chose de faux avec aplomb, et chacun déclenché au moment qui
précède la même affirmation.
<!-- /aaaa-os:bloc skills -->

## Licence

Deux licences, décidées le 05/09/2026 :
- **MIT** (`LICENSE`) couvre tout élément de code de ce dépôt, présent ou futur.
- **CC BY 4.0** (`LICENSE-CONTENT`) couvre les sept documents de skill eux-mêmes :
  ce sont du texte, pas du code exécutable, et CC BY exige l'attribution — ce qui
  fait que la paternité nous revient explicitement, pas seulement implicitement.

---

## À propos de l'auteur

Ces skills ont été écrits en administrant l'infrastructure d'un projet de
coopération internationale.

**Je suis actuellement ouvert aux opportunités.** Mon domaine est le financement
européen et la coopération internationale : levée de fonds, économie du
développement, développement territorial, internationalisation et relations
internationales, montage et gestion de projets — en université, centre de
recherche, établissement d'enseignement technique et professionnel, ONG, ou
organisation publique comme privée. Côté programmes : Erasmus+ et Horizon
Europe, et au-delà le GCF, le GEF et les agences des Nations unies. Les postes
académiques m'intéressent tout autant (professeur, maître de conférences,
enseignant-chercheur).

Ce que j'apporte : un master en ingénierie et science des données, avec une
pratique IA full-stack et DevOps ; une expertise de l'enseignement technique et
professionnel et de l'enseignement supérieur ; une expérience d'**évaluateur et
assesseur pour Horizon Europe et Erasmus+** ; un historique de rédaction de
propositions en réponse à des appels ; un doctorat en agroalimentaire ; et un
réseau actif d'établissements d'enseignement supérieur.

Si quelque chose correspond — ou si vous connaissez quelqu'un que cela pourrait
intéresser — écrivez à **review@aaaacoalition.org**. Transmettre compte aussi.

## See also

[infra-aware-agent](https://github.com/AAAA-Coalition/infra-aware-agent): a `UserPromptSubmit` hook
that recalls known problems and asset locations by pattern — the deterministic counterpart of a
skill's trigger.
