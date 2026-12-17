# Instagram : mise à jour automatique des 3 dernières publications

## Comment ça marche

1. **Toutes les heures**, GitHub demande à Instagram les 3 dernières publications de @annelandrin.psychopedagogue.
2. S'il y a du nouveau, GitHub copie les images dans le site (`insta-auto-….jpg`) et met à jour la liste (`instagram.json`). Le site est ensuite reconstruit en 1 à 2 minutes.
3. **À chaque chargement de la page d'accueil**, les vignettes affichent cette liste. Une nouvelle publication apparaît donc sur le site au plus tard une heure (et quelques minutes) après sa mise en ligne sur Instagram.

Les images sont servies par le site lui-même : aucune connexion à Instagram et aucun cookie Instagram tant que le visiteur ne clique pas. La politique de confidentialité n'a pas à changer.

Tant que l'automatisation n'est pas active (ou si elle échoue), les trois anciennes vignettes du 15, 13 et 8 octobre 2026 restent affichées. Il ne faut donc pas supprimer les fichiers `instagram-2026-10-….jpg`.

## Fichiers concernés

| Fichier | Rôle |
|---|---|
| `.github/workflows/instagram.yml` | La tâche planifiée de GitHub (horaires, étapes). |
| `.github/scripts/instagram_feed.py` | Le programme qui interroge Instagram et prépare les images. |
| `script.js` (dernier bloc) | Affiche, sur la page, les publications enregistrées. |
| `instagram.json`, `insta-auto-….jpg` | **Créés et tenus à jour par GitHub uniquement.** Ils n'existent que dans le dépôt GitHub, pas dans ce dossier, et c'est voulu : s'ils étaient dans ce dossier, un prochain envoi sur GitHub remettrait d'anciennes publications (corrigé seul à l'heure suivante). |

---

## Mise en place (une seule fois, environ 30 minutes)

Les libellés des sites de Meta et de GitHub peuvent légèrement varier.

### Étape 1 : passer le compte Instagram en compte professionnel

Dans l'application Instagram : **Paramètres** → **Type de compte et outils** → **Passer à un compte professionnel** → choisir **Créateur** ou **Entreprise**. C'est gratuit et réversible.

### Étape 2 : créer l'application Meta et obtenir la clé d'accès

1. Sur [developers.facebook.com](https://developers.facebook.com/), se connecter avec un compte Facebook puis s'inscrire comme développeur (une vérification par SMS peut être demandée).
2. **Mes apps** → **Créer une app**. Choisir le cas d'usage **Gérer les messages et le contenu sur Instagram** (si on vous demande un type d'app : **Entreprise**). Nom : par exemple « Site Anne Landrin ».
3. Dans l'app : **Instagram** → **Configuration de l'API avec la connexion Instagram** → section **Générer des tokens d'accès** → **Ajouter un compte**, puis se connecter avec @annelandrin.psychopedagogue et accepter.
   - Si Meta demande d'abord d'ajouter le compte comme **testeur Instagram** : **Rôles de l'app** → **Rôles** → **Ajouter des personnes** → **Testeur Instagram** → saisir le nom du compte. Puis, dans Instagram : **Paramètres** → **Autorisations du site web** → **Apps et sites web** → **Invitations de testeur** → **Accepter**. Revenir ensuite au point 3.
4. Cliquer sur **Générer un token** à côté du compte, puis copier la clé (une longue suite de caractères). **Ne la communiquez à personne et ne la collez nulle part ailleurs que dans GitHub (étape 3).**

L'application peut rester en mode « Développement » : elle ne sert qu'à lire votre propre compte.

### Étape 3 : enregistrer la clé dans GitHub

Dans le dépôt **Anne-LANDRIN-Psychopedagogue** sur GitHub : **Settings** → **Secrets and variables** → **Actions** → **New repository secret**.

- **Name** : `INSTAGRAM_TOKEN`
- **Secret** : coller la clé de l'étape 2
- **Add secret**

Le secret est chiffré : personne (ni vous, ni les visiteurs) ne peut le relire ensuite, il peut seulement être remplacé.

### Étape 4 : envoyer les nouveaux fichiers sur GitHub

Envoyer comme d'habitude (**Add file** → **Upload files**) :

- le dossier **`.github`** entier, glissé tel quel pour garder ses sous-dossiers : on doit retrouver dans le dépôt `.github/workflows/instagram.yml` et `.github/scripts/instagram_feed.py` ;
- `script.js` et les pages HTML (leur lien vers `script.js` a changé de version) ;
- ce fichier et `LIRE-MOI.txt` si vous le souhaitez.

Ne pas envoyer le dossier `.claude` : il ne sert qu'aux aperçus sur cet ordinateur.

> Si GitHub refuse le dossier `.github` par glisser-déposer : **Add file** → **Create new file**, taper le nom `.github/workflows/instagram.yml` (les « / » créent les dossiers), coller le contenu du fichier, **Commit changes**. Recommencer pour `.github/scripts/instagram_feed.py`.

### Étape 5 (recommandée) : autoriser le renouvellement automatique de la clé

La clé Instagram est valable 60 jours. Chaque lundi, GitHub la prolonge de 60 jours. En général, Instagram garde la même clé et il n'y a rien d'autre à faire. Mais si Instagram en fournit une nouvelle, GitHub doit pouvoir l'enregistrer à la place de l'ancienne : il lui faut pour cela une autorisation.

1. Sur GitHub : votre photo (en haut à droite) → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
2. **Token name** : « Renouvellement clé Instagram ». **Expiration** : la durée la plus longue proposée (notez la date dans votre agenda).
3. **Repository access** → **Only select repositories** → **Anne-LANDRIN-Psychopedagogue**.
4. **Permissions** → **Repository permissions** → **Secrets** : **Read and write**. Rien d'autre.
5. **Generate token**, copier la clé obtenue, puis l'enregistrer comme à l'étape 3 sous le nom **`GH_SECRETS_TOKEN`**.

Sans cette étape, tout fonctionne quand même. Si un jour Instagram fournit une nouvelle clé, GitHub vous préviendra par e-mail : il suffira alors de refaire l'étape 2 (point 4) et de remplacer le secret `INSTAGRAM_TOKEN`.

### Étape 6 : premier lancement et vérification

1. Dans le dépôt : onglet **Actions**. Si GitHub affiche un message demandant d'activer les workflows, cliquer sur le bouton pour les activer.
2. À gauche : **Instagram** → bouton **Run workflow** → laisser **publications** → **Run workflow**.
3. Après environ une minute, une coche verte apparaît. Dans l'onglet **Code**, on voit `instagram.json` et trois images `insta-auto-….jpg`, avec le message « Instagram : mise à jour des dernières publications ».
4. Deux minutes plus tard, recharger la page d'accueil du site : les vignettes montrent les trois dernières publications, et la phrase sous les vignettes devient « Dernières publications du compte, mises à jour automatiquement. »

Ensuite, il n'y a plus rien à faire.

---

## En cas de problème

- **E-mail de GitHub « Run failed: Instagram »** : ouvrir l'onglet **Actions**, cliquer sur l'exécution en rouge et lire le message.
  - « Error validating access token (code 190) » ou « session has expired » : la clé Instagram n'est plus valable. Refaire l'étape 2 (point 4), puis remplacer le secret `INSTAGRAM_TOKEN` (**Settings** → **Secrets and variables** → **Actions** → crayon à côté du secret → **Update**).
  - Échec de « cle » le premier lundi : Instagram ne prolonge pas une clé de moins de 24 heures. C'est sans conséquence, la prolongation réussira la semaine suivante.
- Pour ne pas recevoir un e-mail par heure, une panne n'est signalée **qu'une fois par jour** (vers 8 h ou 9 h, heure de Paris). Les autres heures, l'exécution reste verte avec un simple avertissement.
- **Mettre l'automatisation en pause** : **Actions** → **Instagram** → **…** → **Disable workflow**. Le site garde les dernières publications enregistrées. **Enable workflow** pour reprendre.
- GitHub peut suspendre une tâche planifiée après 60 jours sans activité sur le dépôt. La tâche du lundi la réactive d'elle-même ; sinon, la réactiver comme ci-dessus.

## Bon à savoir

- Le bouton « Afficher les publications récentes » fonctionne toujours : au clic, il charge le module officiel d'Instagram (avec ses cookies, comme indiqué sur le site). Il devient facultatif, puisque les vignettes sont désormais à jour : il peut être retiré si vous le souhaitez.
- Sur une vidéo ou un reel, la vignette montre l'image de couverture ; sur un carrousel, la première image.
- Le texte de la publication (140 premiers caractères environ) sert de description de l'image pour les lecteurs d'écran.
- En ouvrant `index.html` directement depuis ce dossier, ce sont les anciennes vignettes qui s'affichent : c'est normal, la liste à jour n'existe que sur GitHub.
- Pour changer la fréquence : dans `.github/workflows/instagram.yml`, la ligne `cron: '23 * * * *'` (toutes les heures à la 23e minute). Par exemple `'23 */3 * * *'` pour toutes les 3 heures.
