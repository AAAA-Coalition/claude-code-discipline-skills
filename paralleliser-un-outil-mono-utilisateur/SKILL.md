---
name: paralleliser-un-outil-mono-utilisateur
description: Avant de lancer plusieurs instances d'un outil écrit pour un seul utilisateur (plusieurs expéditeurs de courriels, plusieurs agents sur le même clone git, plusieurs tâches qui écrivent dans le même dossier), et dès qu'un envoi en masse passe d'un à plusieurs exécutants. Cinq ressources partagées que le parallélisme réveille, et le contrôle après coup qui les attrape.
---

# Paralléliser un outil écrit pour un seul utilisateur

## D'où ça vient

Une journée de campagne : environ 400 courriels à rattraper. On passe d'un expéditeur à trois en parallèle, deux agents et une session de bureau, qui partagent le même serveur d'envoi. Le débit triple. En quelques heures, cinq défauts sont apparus. Aucun n'était nouveau : tous dormaient dans le code depuis des semaines, invisibles tant qu'un seul exécutant tournait.

## Les cinq défauts

**1. Un nom de fichier temporaire horodaté à la seconde.** L'outil déposait le corps du message dans `/tmp/mail_<AAAAMMJJHHMMSS>.txt` sur le serveur. Deux expéditeurs dans la même seconde écrivent dans le même fichier, et un destinataire reçoit le texte destiné à un autre. Avec un seul expéditeur, c'était impossible.
→ Tout nom temporaire porte un identifiant unique : GUID, PID ou `mktemp`. Cherchez `Get-Date`, `date +%s` et `/tmp/<nom fixe>` dans l'outil **avant** de le paralléliser.

**2. L'encodage du tuyau vers un programme natif.** Windows PowerShell 5.1 encode ce qu'il passe à `ssh` selon `$OutputEncoding`, en ASCII par défaut : « Türkiye » arrivait en « T?rkiye ». Le défaut ne touchait que les lettres dont le texte contient un accent. Personne ne l'avait vu avant que les envois ne grossissent.
→ `$OutputEncoding = New-Object System.Text.UTF8Encoding $false` en tête du script, puis vérifiez les **octets** reçus (`od -c`), pas l'affichage.

**3. Une erreur avalée qui devient un zéro.** Un export de messages IMAP perd sa connexion au rang 2. L'exception est attrapée, et chaque rang suivant affiche « 0 message ». Un zéro faux ressemble à un zéro vrai.
→ Une connexion par unité de travail. En cas d'échec, écrivez `ERREUR`, jamais `0`. Un compteur qui ne sait pas échouer n'est pas un compteur.

**4. Deux `git fetch` en même temps sur le même clone.** Message : « cannot lock ref refs/remotes/origin/main ». Les passages suivants réussissent, donc on croit à un hasard.
→ Un seul verrou (`flock`) pour **tous** les écrivains d'un clone : unités systemd, cron et scripts à la main.

**5. Un contrôle qui lit une copie locale en retard.** Un crochet de fin de tour signalait des demandes « sans réponse » alors que les réponses existaient, publiées depuis une autre machine. Il lisait une copie de travail en retard de plusieurs semaines.
→ Un contrôle lit l'état **publié** (`git ls-tree origin/main`, `git show origin/main:chemin`) après un fetch borné en durée. En cas d'échec, il revient à l'ancien comportement et le dit.

## Le contrôle après coup, qui les a tous trouvés

Ce n'est pas le journal d'envoi qui a trouvé ces défauts : il disait « ENVOI OK » partout. C'est la comparaison, lettre par lettre, entre le corps **réellement archivé** dans le dossier des messages envoyés, retrouvé par son Message-ID, et le texte prévu. 179 envois comparés ont donné un corps échangé et six accents perdus.

→ Après tout passage en parallèle, comparez le produit réel à l'intention, unité par unité, en commençant par les paires parties dans la même seconde.

## Ce qu'il ne faut pas en conclure

Il ne faut pas revenir à un seul exécutant. Le parallélisme était la bonne décision : un double envoi coûte moins cher qu'aucun envoi. La leçon est de chercher les ressources partagées **avant** de paralléliser, puis de contrôler le produit **après**.

## Contre-épreuve

- Lancez deux instances dans la même seconde avec deux corps différents : chacun doit arriver intact.
- Envoyez « Türkiye Rzeszów » et lisez les octets à l'arrivée.
- Coupez la connexion au milieu d'un export : la sortie doit dire ERREUR.
- Lancez deux fetch en même temps sur le clone : le second doit attendre, pas échouer.
- Mettez le contrôle sur une copie volontairement en retard : il doit voir la réponse publiée.
