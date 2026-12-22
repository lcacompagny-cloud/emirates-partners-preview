# Raccordement du formulaire — Emirates Partners (projet A)

Le site de prévisualisation reste en simulation jusqu'au raccordement d'une URL de déploiement vérifiée. Aucun compte administrateur n'est nécessaire.

1. Avec le compte Google qui sera propriétaire et expéditeur des notifications (idéalement le compte professionnel du client, ou un compte Creamatic autorisé), ouvrir https://script.google.com/ et créer un nouveau projet. Ne pas réutiliser le script de création du questionnaire.
2. Copier le contenu de Code.gs dans le nouveau projet. Enregistrer.
3. Choisir la fonction autoriserEmiratesPartners et cliquer Exécuter. Autoriser MailApp. Ce contrôle ne transmet aucun e-mail.
4. Déployer > Nouveau déploiement > Application Web. Exécuter en tant que : moi ; Qui a accès : tout le monde (y compris visiteurs sans compte Google, si le compte le permet). Déployer. Copier l'URL terminée par /exec.
5. Transmettre l'URL à Creamatic. Creamatic vérifiera le GET, puis renseignera data-submit-endpoint du formulaire du projet A. Le site ne doit pas collecter de données réelles avant que les informations de confidentialité soient complétées et validées.
6. En accord avec le client, soumettre une demande de test depuis le site et vérifier réception et confirmation. L'envoi réel ne peut être vérifié à partir des tests simulés.

Le script envoie le détail uniquement à emirates.partners1@gmail.com et une confirmation générique à l'adresse du demandeur. Reply-To est configuré. Les e-mails proviendront du compte Google de déploiement ; ils ne sont pas envoyés au nom d'une autre adresse. Pas de base de données CRM, pas de stockage du contenu dans une feuille. Limitations : quota MailApp, 30 demandes par jour UTC, 4 par minute, 10 minutes par e-mail (cache), honeypot, validation serveur. Ces protections simples ne remplacent pas un CAPTCHA ou un filtrage avancé en cas d'abus. Les données restent dans les boîtes mail où elles sont envoyées. Aussi prévoir une politique de confidentialité conforme au traitement effectif.
