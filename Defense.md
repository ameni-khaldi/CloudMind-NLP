# Soutenance • notes orales
1. Je présente un assistant de support du logiciel CloudMind. Il distingue les expériences simulées des informations vérifiées. بالتونسي، نفرّقو بين رأي الحريف والمعلومة الرسمية.
2. J’ai comparé les empreintes des deux fichiers. Les 100 000 avis incluent des répétitions. نفس النص ينجم يتعاود في برشة إقامات.
3. Je conserve les données sur disque et je reprends après une panne. كل دفعة تكمل تتسجّل.
4. Je combine mots exacts et sens, puis je limite le contexte aux meilleurs passages. نلوجو بالكلمات وبالمعنى ونبعثو كان المقاطع المناسبة.
5. Je montre une panne d’indexation, puis une question sur la propreté et enfin une annulation sans source. كان المعلومة ناقصة نوجهو المستخدم لإنسان.
6. Je réserve 38 questions à la mesure et je vérifie le thème de chaque résultat. نقيسو قداش من نتيجة في الخمسة تخصّ الموضوع.
7. La fusion obtient 186 succès sur 190 passages. Le reclassement perd trois succès. المرحلة الزايدة ما حسّنتش النتيجة.
8. Sur Hilton, le système revient au texte de la source. Il faut vérifier chaque affirmation. وجود مرجع وحدو ما يضمنش الصحّة.
9. Je recommande des tickets réels anonymisés et une double annotation indépendante. يلزم نجرّبو على أسئلة حقيقية بتقييم بشري.

## Questions du jury
1. Pourquoi le projet 3 ? Il permet le support logiciel et la réutilisation des avis.
2. Quel produit ? CloudMind et ses fonctions de recherche.
3. Les avis sont-ils authentiques ? Tous sont marqués synthétiques.
4. Pourquoi conserver les doublons ? Les identifiants correspondent à des lignes distinctes.
5. Quel risque de fuite ? Des formulations identiques peuvent traverser les partitions.
6. Pourquoi MiniLM ? Il traite l’anglais sur CPU avec des vecteurs compacts.
7. Pourquoi normaliser ? Le produit scalaire devient une similarité cosinus.
8. Pourquoi FAISS Flat ? La matrice tient en RAM et la recherche est exacte.
9. Pourquoi SQLite ? Il associe transactions locales et FTS5.
10. Pourquoi des phrases ? Leur répétition permet une mise en cache efficace.
11. Quelle perte ? La moyenne atténue parfois le thème minoritaire.
12. Pourquoi préserver les négations ? Elles changent le sentiment.
13. Comment réutiliser Spark ? Charger son état exporté pour prédire sans JVM.
14. BM25 reconnaît-il les synonymes ? Pas directement.
15. Pourquoi fusionner les rangs ? Les échelles des scores diffèrent.
16. Pourquoi 60 ? Constante de lissage fixe sans optimisation locale.
17. Quel reclassement ? Combinaison de cosinus, couverture et fusion.
18. Est-ce un cross-encoder ? Non, aucun réseau conjoint ne lit la paire.
19. Pourquoi le rappel est-il faible ? Cinq places pour des milliers de réponses pertinentes.
20. Que montre le MRR ? La position du premier résultat pertinent.
21. Pourquoi nDCG ? Les premiers rangs pèsent davantage.
22. Comment éviter les faux totaux ? Compter par SQL sur les lignes filtrées.
23. Une plainte est-elle un avis négatif ? Les indicateurs sont distincts.
24. Pourquoi Qwen ? Son format quantifié permet une génération locale.
25. Quelle taille de contexte ? 2048 tokens configurés et trois avis maximum.
26. Peut-on garantir la fidélité ? Non, les références peuvent accompagner une erreur.
27. Quel mécanisme de refus ? Règles de portée et seuils heuristiques.
28. Où vont les questions ? Dans le journal SQLite local.
29. Que signifie une proximité en ACP ? Une proximité projetée avec perte d’information.
30. Quelle prochaine expérience ? Comparer à l’aveugle les réponses avec et sans contexte.
