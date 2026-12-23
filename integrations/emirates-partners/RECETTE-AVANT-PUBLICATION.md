# Emirates Partners — recette avant livraison (projet A)
État au 23 décembre 2026. Ne pas fusionner cette branche vers la branche publiée ni connecter le domaine sans accord final.

## Version à présenter
Le projet A éditorial/élégant (dossier `projet-a`) est la version retenue dans le dossier de finalisation. Le fichier racine historique du dépôt présente d'autres variantes ; il n'est pas le site à livrer.

Pour créer une prévisualisation autonome, utiliser :
`python3 integrations/emirates-partners/prepare-preview.py /chemin/nouveau-dossier`
Ouvrir index.html dans le dossier produit, de préférence via un serveur local. Le dossier est destiné à un examen privé ; ne pas le téléverser sur un serveur public. Il contient les 13 pages du projet A, les seuls assets requis, et conserve le noindex ainsi que le formulaire de simulation. Noindex ne constitue pas une restriction d'accès. Le dépôt source historique est public.

## Contrôles
- Coordonnées et WhatsApp confirmés ; aucun nom, numéro de licence ou adresse juridique inventé.
- Premier échange gratuit, disponibilité 24 h/24 et 7 j/7, délai de réponse habituel une heure.
- Visuels de documents fictifs floutés ; pas de vitrine d'équipe ni interface d'administration.
- `python3 integrations/emirates-partners/check-static.py /chemin/nouveau-dossier` : 13 pages, 509 références locales, aucun lien local manquant, vérifications titres, ancres, images, contacts et garde-fous.
- `node integrations/emirates-partners/test.cjs` : scénarios simulés serveur réussis, aucun courriel émis.
- `node --check assets/site.js` : syntaxe valide.
- `python3 integrations/emirates-partners/check-preview.py /chemin/nouveau-dossier` : recette navigateur à exécuter avec Playwright et Chromium disponibles (option EP_CHROMIUM_PATH). Réussie le 23/12 via GitHub Actions, run 51278660661, commit 4466cc2 : 52 cas (13 pages × 320/390/768/1440 px), chargement des polices, images, absence de débordement horizontal, menu mobile, parcours formulaire et simulation sans POST. Un défaut JavaScript du sélecteur des étapes a été corrigé. Reste la validation visuelle humaine sur appareils réels, notamment la typographie.
- Aucune garantie d'envoi réel tant que le déploiement Apps Script n'est pas raccordé.

## Conditions de mise en production (non remplies)
1. Faire réserver le domaine par le client, en son nom ou celui de son entité réelle. Pas de données personnelles du client à conserver dans le dépôt. Préparer les DNS seulement après confirmation du fournisseur et des paramètres effectifs ; ne pas modifier la zone sans autorisation.
2. Obtenir l'identification de l'exploitant, sa licence/autorité, son adresse, validation des mentions légales et de la confidentialité, des affirmations commerciales et des visuels. Le canevas actuel n'est pas publiable. Faire signer l'attestation de responsabilité éditoriale et l'autorisation de publication ; elles ne se substituent pas à la conformité.
3. Déployer Code.gs sous le compte Google du client, autoriser MailApp, obtenir l'URL /exec et contrôler la configuration. Tester avec des données fictives et une adresse de test autorisée. Vérifier la réception côté client et l'accusé, les erreurs, les quotas et la protection anti-abus. Ne pas exposer le formulaire aux visiteurs avant ces validations.
4. Générer le site de production à partir du projet A uniquement ; finaliser les deux pages légales et la confidentialité, retirer les éléments de simulation, configurer l'URL du formulaire, les URL canoniques, sitemap, robots et métadonnées adaptées au domaine effectivement réservé. Ne pas indexer les brouillons ou variantes.
5. Vérifier le domaine, HTTPS, navigation, accessibilité, performances et responsive en conditions réelles. Après accord de mise en ligne, activer la publication puis refaire la recette sur le domaine.
6. Remettre les accès et faire signer la recette finale. Pas d'interface d'administration demandée. Le client reste exploitant, Creamatic prestataire technique.

## Conception
Les styles existants sont conservés. Playfair Display et Inter sont désormais incluses localement (WOFF, 400/700, normal/italique, licences OFL fournies). Les poids intermédiaires utilisent les correspondances natives du navigateur ; comparaison visuelle encore nécessaire avant validation client.
