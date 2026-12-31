"""Regenerate the French technical report from local evaluation files."""
from pathlib import Path
import json
import pymupdf as pdf

doc=pdf.open()
navy=(.06,.16,.25)
green=(.02,.42,.37)
def page(title,subtitle):
    global p
    p=doc.new_page(width=595,height=842)
    p.draw_rect((0,0,595,9),fill=green,color=None)
    p.insert_text((42,47),'CLOUDMIND     /     MASTER DSSD     +     NLP                                    PROJET 03',color=green,fontname='hebo')
    p.insert_text((42,98),title,fontsize=25,fontname='hebo',color=navy)
    p.insert_text((42,126),subtitle,fontsize=12,color=green)
    p.draw_line((42,789),(553,789),color=green)
    p.insert_text((42,811),f'Ameni Khaldi et Khaled Abdelltif | M2DSSD                                                    {len(doc):02}',color=navy)
def block(y,title,body):
    p.insert_text((42,y),title,fontsize=15,color=green,fontname='hebo')
    end=p.insert_textbox((42,y+12,553,780),body,fontsize=11,lineheight=1.42,color=navy)
    assert end>=0
page('Un assistant de support local','CloudMind   /   Recherche documentaire et analyse de 100 000 avis simulés')
block(175,'Problème et périmètre',"Un utilisateur doit pouvoir dépanner la recherche, comprendre les scores et explorer les thèmes des plaintes. Une réponse sur le fonctionnement du logiciel nécessite un guide technique. Une tendance nécessite un calcul sur les lignes concernées. Un avis isolé peut illustrer une expérience, mais ne permet pas de déduire les conditions de réservation.")
p.insert_image((42,280,553,590),filename='interface.png')
block(630,'Utilisation',"Le navigateur affiche la discussion, les sources et les votes. Les filtres se cumulent sur les avis. Le tableau de bord résume les données et le laboratoire illustre la tokenisation, le sentiment et une projection ACP. Le serveur traite une demande à la fois sur la boucle locale. Les questions persistent dans activity.db. La discussion visible est temporaire.")
page('Architecture et indexation','Un index de passages et une base relationnelle partagent les mêmes lignes.')
for i,t in enumerate(['CSV + guide','Prétraitement','FAISS + FTS5','Chat + SQL']):
    x=42+i*131
    p.draw_rect((x,162,x+112,205),fill=navy,color=None)
    p.insert_text((x+8,188),t,fontsize=10,color=(1,1,1))
    if i<3:p.draw_line((x+112,183),(x+131,183),color=green,width=2)
block(250,'1   /   Corpus et provenance',"hotel_reviews_100k.csv couvre 50 hôtels et 70 134 textes distincts. Les textes anglais sont simulés. Le système conserve les occurrences pour les statistiques et déduplique les résultats de recherche. guide.json réunit six fiches CloudMind, deux résumés Hilton et deux aides Chrome avec leurs URL. Les trois domaines sont interrogés séparément.")
block(389,'2   /   Représentation vectorielle',"engine.py normalise les espaces et segmente sur la ponctuation. MiniLM-L6-v2 quantifié au format ONNX limite le coût CPU. Chaque phrase est tronquée à 256 jetons. La somme masquée des vecteurs de jetons est normalisée, puis la moyenne des phrases est renormalisée. FAISS IndexFlatIP compare exactement les vecteurs unitaires de dimension 384 par produit scalaire. Les vecteurs bruts occupent environ 154 Mo.")
block(551,'3   /   Reprise et cohérence',"SQLite conserve les métadonnées et le texte dans FTS5. Les transactions portent sur 4 096 lignes. Un cache associe le texte et la version du modèle à son vecteur. Une empreinte du CSV et de l'encodeur invalide les métadonnées obsolètes. La position FAISS correspond au numéro SQLite diminué de un. Le fichier temporaire remplace l'index après contrôle du nombre de vecteurs.")
block(707,'4   /   Service',"server.py expose les routes JSON. assistant.py sélectionne les sources et prépare la réponse. index.html rend les textes comme données et affiche les passages consultables.")
page('Décision et génération','La provenance et le niveau de similarité accompagnent la réponse.')
block(175,'Recherche multi-passage',"Le mode hybride cumule 1 / (60 + rang) sur deux listes de 250 candidats au maximum. BM25 privilégie les termes précis et MiniLM les formulations proches. La fusion par rang évite de comparer directement les échelles de BM25 et du cosinus. Le reclassement optionnel examine jusqu'à 30 textes distincts. Il combine 20 % de fusion multipliée par 30, 55 % de cosinus et 25 % de couverture lexicale.")
block(334,'Seuils et abstention',"Pour les avis, le système réencode les trois meilleurs textes entiers, retire les passages sous 0,25 et exige un maximum de 0,32. Pour les guides, le score combine cosinus (65 %) et couverture (35 %). Au plus deux fiches sont conservées, à 0,12 du meilleur score et au-dessus du seuil de 0,28. Ces seuils heuristiques ne mesurent pas la probabilité de vérité. Sans preuve, le chatbot suggère de contacter un humain.")
block(500,'Modèle local et citations',"Qwen2.5-0.5B-Instruct en GGUF Q4_K_M permet une exécution locale sur CPU. La génération facultative utilise 2 048 jetons de contexte, une température nulle et une limite de 110 jetons produits. Le modèle reçoit la question et les passages identifiés. En cas de sortie tronquée ou de référence absente ou inconnue, les extraits prennent le relais. Le contrôle des identifiants ne vérifie pas le sens de chaque affirmation.")
block(670,'Contexte et calculs',"Les relances introduites par Et ou And reprennent la question précédente. Les plaintes fréquentes sont agrégées par thème principal en SQL. Les résultats ne dépendent donc pas de la taille de la liste de passages.")
page('Évaluation de la recherche','12 questions de développement et 38 de test sur 12 thèmes.')
block(168,'Protocole',"evaluate.py vérifie si le thème attendu correspond à un des deux aspects du texte. P@5 mesure la fraction pertinente des cinq réponses. MRR@5 récompense le premier succès. nDCG@5 valorise les succès aux premiers rangs. Le rappel rapporte les succès à tous les textes distincts pertinents. Les moyennes ci-dessous portent sur les questions de test.")
for i,n in enumerate([1000,100000]):
    y=290+150*i
    p.insert_text((42,y),f'{n} avis',color=green,fontname='hebo',fontsize=14)
    metrics=json.loads(Path(f'metrics{n}.json').read_text())
    for j,row in enumerate([['Mode','P@5','MRR@5','nDCG@5','Rappel@5']]+[[m]+[f'{v[k]:.5f}' for k in ['P5','MRR5','nDCG5','R5']] for m,v in metrics.items()]):
        for x,t in zip([42,170,270,370,470],row):
            p.insert_text((x,y+23+j*20),t,color=navy,fontname='hebo' if not j else 'helv',fontsize=11)
block(604,'Interprétation',"Sur le corpus complet, la fusion retrouve 186 passages pertinents sur 190. Le reclassement gagne un passage sur « service attitude » et en perd quatre sur « convenient neighborhood ». Le mode hybride devient donc le choix par défaut. Le faible rappel provient en partie de la limite de cinq réponses parmi des milliers de textes pertinents. La réutilisation du test pour choisir le mode impose une nouvelle validation indépendante.")
page('Conversations et limites','15 scénarios de support enregistrés dans dialogues.json.')
d=json.loads(Path('dialogues.json').read_text())
assert len(d)==15 and all(r['ok'] for r in d)
block(175,'Résultats du routage',"Les dix questions documentaires retrouvent la fiche attendue en tête. Une question est traitée par SQL et quatre déclenchent une escalade, soit 26,7 % de cas incertains. Les 15 décisions correspondent aux attentes. Ce test évalue le routage sur des exemples construits à partir du guide. Deux scénarios activent Qwen.")
for y,i in [(310,2),(462,10),(572,14)]:
    block(y,d[i]['q'],d[i]['answer'].replace('•','-'))
block(688,'Améliorations prioritaires',"Ajouter des tickets anonymisés, annoter la fidélité des réponses à l'aveugle, tester un encodeur multilingue et calibrer les seuils sur des demandes difficiles. Le transfert à un opérateur reste simulé. ")

page('Lecture du tableau de bord',"Capture de l'onglet Indicateurs   /   De la question au calcul")
p.insert_image((42,150,553,523),filename='dashboard.png')
block(557,'Contrôler une tendance',"Pour identifier les plaintes fréquentes, poser la question « What are the most frequent complaints? ». Le serveur interroge les lignes par SQL. Comparer les thèmes obtenus aux indicateurs et examiner quelques avis avec le filtre de plainte activé. Cinq résultats de recherche ne suffisent pas à estimer une fréquence.")
block(690,'Limite des données',"Les 100 000 lignes portent le marqueur de simulation. Les résultats décrivent le jeu de données fourni. Ils ne mesurent pas la qualité réelle des hôtels.")
page('Du dépôt à la démonstration','Projet terminé   /   Réalisé par Ameni Khaldi et Khaled Abdelltif   /   M2DSSD')
block(172,'01   Préparer les fichiers',"Le dépôt privé contient les sources, les évaluations, le CSV simulé et l'état du classifieur. Les bases de travail, le journal des conversations, les modèles et les environnements Python sont exclus. Le projet Big Data reste dans son dépôt séparé.")
block(310,'02   Installer sur un autre poste',r'''Sous Windows x64, installer Python 3.11 puis suivre le README. Le script models.ps1 récupère MiniLM, son tokenizer et Qwen sur Hugging Face et contrôle leurs empreintes SHA-256. Aucun jeton n'est requis. Lancer python engine.py 100000 dans l'environnement activé pour construire les index avant de démarrer le serveur.''')
block(466,'03   Démarrer sur le poste de démonstration',r'''Dans PowerShell, exécuter cd D:\nlp puis .\start.ps1. Ouvrir http://127.0.0.1:8765 dans le navigateur. Essayer « CloudMind empty results », vérifier la fiche CM2 et tester une question sans contexte sur une annulation. Arrêter le serveur avec Ctrl+C.''')
block(606,'04   Vérifier les échanges HTTP',"Le premier essai avec Python seul échouait à importer FAISS. Le lanceur ajoute les dépendances locales au chemin Python. Avec cet environnement, python -m unittest test_http vérifie l'initialisation, la discussion, le vote, les statistiques et le rejet d'une requête invalide. Le test utilise un journal isolé.")
p.insert_text((42,764),'https://github.com/ameni-khaldi/CloudMind-NLP',color=green)
doc.set_metadata({'title':'CloudMind | Rapport technique NLP','author':'Ameni Khaldi et Khaled Abdelltif | M2DSSD'})
doc.save('Rapport_NLP.pdf',deflate=True)


