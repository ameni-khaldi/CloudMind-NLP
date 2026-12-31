# CloudMind AI • M2DSSD

**Projet NLP terminé · Réalisé par Ameni Khaldi et Khaled Abdelltif | M2DSSD**

[Rapport technique illustré](Rapport_NLP.pdf) · [Soutenance](soutenance.html) · [Dépôt privé](https://github.com/ameni-khaldi/CloudMind-NLP)

![Interface de discussion](interface.png)

## Première installation depuis GitHub

Sous Windows x64 avec Python 3.11, exécuter dans PowerShell

    git clone https://github.com/ameni-khaldi/CloudMind-NLP.git
    cd CloudMind-NLP
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\models.ps1
    .\.venv\Scripts\python.exe engine.py 100000
    .\.venv\Scripts\python.exe server.py

Ouvrir http://127.0.0.1:8765. Pour les lancements suivants, seule la dernière commande est nécessaire. Le dépôt privé inclut le CSV simulé et le classifieur. Hugging Face héberge les modèles publics téléchargés une fois, sans compte ni jeton. Aucun service distant ne reçoit les questions.

![Tableau de bord](dashboard.png)

Projet 3 du cahier des charges NLP. CloudMind répond aux questions sur son utilisation et permet de rechercher des témoignages simulés. Le guide couvre aussi deux exemples de FAQ externes. Une escalade invite à contacter une personne sans envoyer de ticket.

## Archive CloudMind-local.zip

Le ZIP local contient déjà le CSV, le classifieur et son état. Sur une nouvelle machine, suivre les commandes de reproduction en sautant la copie du CSV et la commande legacy_import.py. Les modèles ONNX et GGUF se téléchargent avec models.ps1. Les index se reconstruisent avec engine.py. Pour tester les routes HTTP sans modifier le journal, exécuter `python test_http.py` après indexation. Pour refaire cette archive après génération du rapport, exécuter `python package_project.py`. Les fichiers de données restent exclus du dépôt Git par défaut.

## Choix du moteur

L'interface propose la recherche hybride par défaut. Sur les 38 questions de test à 100 000 lignes, elle renvoie 186 passages pertinents sur 190, contre 183 après reclassement. La différence tient à deux questions. Pour « service attitude », le reclassement fait passer le nombre de passages pertinents de 3 à 4. Pour « convenient neighborhood », il le fait passer de 4 à 0. La requête « distance to transport » obtient 4 passages pertinents dans les deux cas. Ces résultats dépendent des étiquettes synthétiques. Il faudrait confirmer le choix sur de nouvelles questions annotées indépendamment, car le jeu de test a servi à sélectionner le mode par défaut.

Le laboratoire NLP applique le classifieur existant à un texte en anglais. Le nuage de points compare la saisie aux 150 premières lignes par analyse en composantes principales. Il ne constitue pas un échantillon aléatoire. La discussion reste visible jusqu'au rechargement ou au démarrage d'une nouvelle discussion. Cette action ne supprime pas le journal local.

## Lancement local
Dossier déjà installé sous Windows, depuis D:\nlp dans PowerShell

    .\start.ps1

Ouvrir http://127.0.0.1:8765 et arrêter par Ctrl+C. Si PowerShell bloque le script, utiliser directement les trois dernières lignes de start.ps1. Le serveur local traite une demande à la fois. Les questions et votes persistent dans activity.db. Éviter toute donnée personnelle. Pour accélérer le dialogue, décocher Qwen. Le modèle GGUF est configurable via $env:GGUF.

## Reproduction complète depuis le projet Spark sur Windows x64 avec Python 3.11
Extraire dans un dossier vierge, y copier hotel_reviews_100k.csv de SHA256 C4B28F941177FC1EA191976E6DF1E6A0309CA5D6103AFB78A501D638B35BFD69. Conserver le projet Spark de confiance avec src/phase3.py et data/processed/phase3/*/pipeline/text_classifier_state.json. Le script extrait uniquement le code d'inférence et copie le dernier état. Aucune modification du projet initial.

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    .\models.ps1
    python legacy_import.py "D:\Big data project"
    python engine.py 1000
    python evaluate.py 1000
    python engine.py 100000
    python evaluate.py 100000
    python verify.py
    python server.py

Ne lancer qu'une indexation à la fois, serveur fermé. Après interruption relancer la même commande. Les transactions de 4096 lignes protègent les lots validés. Le changement de CSV reconstruit les métadonnées et conserve les vecteurs identiques. La taille demandée doit correspondre au corpus ou à un préfixe. Le fichier .faiss est publié après contrôle du nombre de vecteurs. Si le modèle manque, vérifier les empreintes avec models.ps1. En cas d'erreur DLL vérifier le runtime Visual C++ x64.

## Parcours
Essayer « CloudMind resume indexing after a crash », « What did guests say about cleanliness? », « What are the most frequent complaints? » et « What is the cancellation policy? ». Les filtres s'appliquent aux avis. Pour les plaintes sélectionner 1 et un thème principal. Les relances And / Et reprennent une question. L'anglais est conseillé pour MiniLM. La traduction française est limitée à un lexique. Les sources de guide.json sont des résumés internes et des aides Hilton et Google consultées le 28 décembre 2026. Aucune affiliation avec les 50 hôtels.

## Expériences
evaluate.py définit 12 questions de développement et 38 de test sur les aspects. Les fichiers cases*.json donnent les identifiants, pertinences et durées. Un avis est pertinent si l'un des deux thèmes correspond. Rappel calculé sur les textes distincts pertinents. Les résultats ne mesurent ni satisfaction réelle ni fidélité générative. verify.py mesure séparément le routage et le premier document sur 15 scénarios. Générer le PDF et les diapositives par python report_nlp.py puis python publish.py après ces tests. Voir PLAN.md pour le périmètre.
