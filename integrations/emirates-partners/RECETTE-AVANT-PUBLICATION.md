# Emirates Partners — Version A Prestige immersive
## Source verrouillée (confirmée par Guillaume le 23/12/2026)
- Version A présentée au client = dossier `projet-b/`, et NON l'ancien `projet-a/`.
- URL : https://lcacompagny-cloud.github.io/emirates-partners-preview/projet-b/
- Base immuable : `39ee5aeb0e92602c156052d2b136607d8638ca93` (V6.2).
- Branche de travail isolée : `finalisation-prestige-a`. Ne pas fusionner ni publier sans accord.
- Garder la photo nocturne, le thème bleu, le module d'accompagnement (5 capsules), les visuels avant/après, les sections, carrousels et animations. Les corrections ciblées portent uniquement sur les textes et contacts confirmés, les documents floutés, la sémantique, les polices locales et le formulaire.

## Prévalidation
`python3 integrations/emirates-partners/prepare-preview.py /chemin/nouveau-dossier` crée un site autonome de 13 pages, en simulation, non destiné à un hébergement public. Noindex ne constitue pas une protection d'accès.
`check-static.py`, `check-design.py`, `check-preview.py` contrôlent la structure, la version exacte, les références, la navigation mobile, les polices, le carrousel et le formulaire; `test.cjs` contrôle le serveur en simulation sans envoi d'e-mail.

## Avant publication (non rempli)
1. Le client achète le domaine en son nom (emiratespartners.ae envisagé). Creamatic configure DNS et HTTPS après autorisation.
2. Identité communiquée par le client et intégrée : Shicks FZ-LLC ; Trade License Number 47025536 ; Office 1607/2, Regal Tower, Business Bay, Dubai, UAE ; non enregistrée à la TVA à ce jour. Autorité de délivrance et validité de la licence non vérifiées. Faire valider les mentions légales, la confidentialité, les visuels et affirmations commerciales. Ne pas inventer les informations absentes.
3. Déployer Apps Script sous le compte Google du client, obtenir l'URL /exec, vérifier la réception et l'accusé par des données fictives autorisées. Aucun envoi réel à ce stade.
4. Faire signer l'autorisation de publication et l'attestation de responsabilité éditoriale. Ne pas considérer ce document comme un substitut aux obligations légales.
5. Générer le site de production sur la seule base Prestige A et finaliser les mentions légales, DNS/HTTPS, la livraison du formulaire, les balises canoniques, robots, sitemap et tests réels. Retirer le mode simulation et noindex seulement après validation.
6. Remettre les accès et faire signer la recette. Pas d'espace d'administration demandé.
