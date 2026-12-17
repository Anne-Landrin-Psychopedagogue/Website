# Référencement préparé le 22 octobre 2026

Adresse de référence : https://mystiplouf.github.io/Anne-LANDRIN-Psychopedagogue/

Les modifications sont locales. Aucune mise en ligne ni demande d’indexation n’a été effectuée. Les fichiers peuvent être préparés avant l’hébergement ; les moteurs ne peuvent consulter le site qu’une fois publié. Autoriser l’indexation et fournir un sitemap ne garantissent ni la présence ni la position dans les résultats.

## Mise à jour dans GitHub

1. Décompresser `anne-landrin-github.zip` et importer son contenu à la racine du dépôt `Anne-LANDRIN-Psychopedagogue`, au même niveau que `index.html`. Conserver les fichiers à plat. Les fichiers Markdown et LIRE-MOI sont des notices ; ils ne sont pas nécessaires au fonctionnement du site.
2. L’ancien `img-accueil.png` peut être retiré du dépôt : la page utilise désormais `img-accueil.webp`. Le PNG original est sauvegardé localement dans `work/backups/referencement-20261022`, hors de l’archive à publier.
3. Publier séparément le fichier `anne-landrin-racine-domaine/robots.txt` à l’adresse **https://mystiplouf.github.io/robots.txt**. Pour cela, utiliser la source GitHub Pages du dépôt utilisateur `mystiplouf.github.io` (le créer/configurer s’il n’existe pas). Mettre ce fichier seulement dans le dépôt du projet Anne Landrin ne suffit pas : un robots.txt situé dans un sous-dossier est ignoré. Si un fichier existe déjà à la racine, fusionner les groupes et conserver les autres règles/sitemaps ; ne pas l’écraser sans examen.
4. Après le déploiement, vérifier l’affichage des pages et l’accès à `sitemap.xml`, au robots.txt de l’hôte et aux images. Dans Google Search Console, ajouter la propriété de préfixe correspondant à l’adresse du site et soumettre le sitemap. La vérification de propriété sera à effectuer avec le compte du propriétaire.

Le sitemap à soumettre est : https://mystiplouf.github.io/Anne-LANDRIN-Psychopedagogue/sitemap.xml

## Contenu préparé

- Les quatre pages principales autorisent l’indexation et le suivi des liens. La page « Mentions légales et politique de confidentialité » (`mentions-legales.html`) reste en `noindex,follow` tant que son contenu est provisoire ; elle est absente du sitemap. Cela ne remplace pas sa finalisation. L’ancienne adresse `politique-confidentialite.html` redirige vers cette page (ancres conservées : `#formulaire`, `#instagram`, `#carte`).
- Une seule adresse canonique par page. L’accueil privilégie l’adresse terminant par `/`, même si la navigation utilise `index.html`.
- Titres et descriptions propres à chaque page, relus pour correspondre au contenu et à l’activité à Goven. Les moteurs peuvent choisir un autre extrait.
- Balises Open Graph et Twitter Card avec l’image de partage `partage-social.jpg` (1200 × 630). Chaque page utilise son titre, sa description et son adresse. Les plateformes peuvent conserver un ancien aperçu en cache après une mise à jour.
- Données structurées `WebSite`, `WebPage`/`ContactPage`, `LocalBusiness` et `Service` : identité, adresse, téléphone, e-mail, photo créditée, logo et Instagram. Aucun horaire, avis, note, coordonnées GPS ni qualification médicale n’a été inventé. Le type historique `ProfessionalService` est déprécié ; l’activité est décrite par `LocalBusiness` et le service par `Service`.
- Données `FAQPage` sur les pages Psychopédagogie et Accompagnements. Elles reprennent exactement les questions et réponses visibles, sans la réponse contenant encore une note sur les communes desservies. **Google a supprimé l’affichage enrichi des FAQ en mai 2026** : ce balisage ne promet donc pas d’accordéon dans les résultats de Google.

## Images

- Portrait : 748 × 838 pixels conservés ; 1 507 126 octets en PNG → 171 752 octets en WebP, soit environ 89 % de moins. Alt et crédit fournis conservés, affichage différé hors du premier écran, dimensions explicites.
- Icône d’onglet : arbre extrait du logo fourni, décliné en ICO et PNG 32/96 pixels ; icône Apple 180 pixels. Le logo complet du bandeau est conservé.
- Aperçu de partage : portrait, logo et présentation de l’activité, avec crédit à Malo LANDRIN. Environ 138 ko.

## Recherche autorisée, entraînement refusé

Le robots.txt fourni demande à `GPTBot`, `ClaudeBot`, `Google-Extended`, `Applebot-Extended` et `CCBot` de ne pas collecter/utiliser le contenu de ce projet selon leurs mécanismes documentés. Les interdictions ne concernent que le chemin `/Anne-LANDRIN-Psychopedagogue/`.

Les robots de recherche restent autorisés par défaut, notamment Googlebot, Bingbot, Applebot, OAI-SearchBot, Claude-SearchBot et PerplexityBot. Les requêtes déclenchées directement par un utilisateur ne sont pas toutes régies de la même manière par robots.txt.

Deux limites à connaître :

- Ces règles ne deviennent effectives qu’une fois le robots.txt publié à la racine de l’hôte, et seulement auprès des services qui les respectent. Elles ne bloquent pas techniquement tous les visiteurs et ne retirent pas d’éventuelles copies déjà collectées.
- Le refus de `Google-Extended` couvre l’entraînement de Gemini **et certains usages du contenu pour étayer ses réponses**. Il ne retire pas le site de Google Search. Le refus de `CCBot` évite de nouvelles collectes par Common Crawl, dont les archives ont aussi des usages autres que l’entraînement.

## Restant à confirmer

Les textes du site restent ceux de la maquette. En particulier : prix globaux des parcours, communes desservies à domicile, relecture du parcours professionnel et textes légaux définitifs. Les pages légales devront être complétées avant publication. Vérifier aussi la réception d’un message réel après la modification du destinataire dans Form.taxi, que le propriétaire effectue lui-même.

Si le nom de domaine change, actualiser les adresses absolues des balises canoniques, de partage, des données structurées, du sitemap et du robots.txt. La configuration source est centralisée dans `work/site-v4/seo.py` ; les titres/descriptions sont dans `build.py`.

## Références officielles consultées

- [Emplacement du fichier robots.txt](https://developers.google.com/crawling/docs/robots-txt/create-robots-txt)
- [Sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap)
- [Instruction noindex](https://developers.google.com/search/docs/crawling-indexing/block-indexing)
- [Données LocalBusiness](https://developers.google.com/search/docs/appearance/structured-data/local-business) et [type ProfessionalService déprécié](https://schema.org/ProfessionalService)
- [Suppression des résultats enrichis FAQ, mises à jour de mai/juin 2026](https://developers.google.com/search/updates)
- [Robots OpenAI](https://developers.openai.com/api/docs/bots)
- [Robots Anthropic](https://privacy.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler)
- [Google-Extended](https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers#google-extended)
- [Applebot et Applebot-Extended](https://support.apple.com/en-us/119829)
- [CCBot](https://www.commoncrawl.org/ccbot)
