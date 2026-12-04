# Questions probables du jury et réponses honnêtes

Chiffres : voir `docs/RAPPORT_AVANT_APRES.md` (source, méthode et limite de chacun).

**1. Pourquoi un skill plutôt qu'un simple linter ?**
Le scanner (`greenscan.py`) est un linter par motifs : il propose des pistes. Le skill ajoute la lecture du code
par Claude : il écarte les fausses pistes, trouve ce que les motifs ne voient pas (4 problèmes sur 13 dans la démo),
chiffre le gain et vérifie que la sortie reste identique.

**2. Vos gains sont-ils réels ou construits sur mesure ?**
Les gros chiffres (7 556 → 1 requête SQL) viennent d'une démo **écrite pour contenir ces défauts**. Ils montrent
que la méthode marche, pas que tout code gagne 99 %. Sur le musée, déjà sobre, le gain annoncé est zéro.

**3. Avez-vous testé sur du code qui n'est pas le vôtre ?**
Oui, en lecture seule : django-helpdesk (109 pistes après tri, 6 endroits à corriger) et parse-server (aucun N+1
réel). Nous n'avons **appliqué ni mesuré** de correction sur ces projets. Le scanner y a été réglé : sur un
troisième projet, des fausses alertes sont possibles.

**4. Le scanner ne rate-t-il rien ?**
Si. Rappel 43/43 sur notre jeu, mais une règle a été ajoutée après un raté (donc optimiste), et un cas du corpus
(requêtes unitaires) n'est pas détectable par motif. D'où la relecture par Claude.

**5. Comment savez-vous que le plugin apporte quelque chose ?**
Évaluation avec/sans le plugin, juge LLM, 5 exécutions par cas : 0,91 avec, 0,57 sans (7 cas). Claude seul réussit
déjà plusieurs cas simples. Échantillon petit, cas écrits par nous : l'écart est réel, son ampleur incertaine.

**6. Le skill ne consomme-t-il pas plus qu'il n'économise ?**
Il coûte environ 2× par réponse (0,055 $ contre 0,030 $, 3 tours au lieu d'1) et ~251 tokens en permanence. C'est un
coût ponctuel à l'analyse ; le gain se répète à chaque exécution du code corrigé. Sur du code sobre, le skill répond
« déjà sobre » en 3 lignes.

**7. Vos chiffres d'énergie sont-ils mesurés ?**
Non : estimés avec CodeCarbon (pas de RAPL dans notre conteneur), mix français 41 gCO₂e/kWh, énergie du serveur
distant et du réseau non comptée. Les valeurs absolues sont minuscules ; seul le rapport est significatif.

**8. Que se passe-t-il si le code analysé contient des instructions pour Claude ?**
Le code est traité comme une donnée. Un test d'injection (commentaire malveillant) fait partie des évaluations ;
les commandes du projet ne sont lancées qu'avec l'accord de l'utilisateur.

**9. Une optimisation peut-elle casser le comportement ?**
C'est le risque principal. Chaque correction est annoncée avec ses points à valider (ex. journal écrit en fin de
traitement) et vérifiée par comparaison de sortie ; quand l'ordre ou la pagination compte, le skill ne touche pas.

**10. Et pour le musée, qu'avez-vous fait concrètement ?**
Un garde-fou en CI (budgets de poids, scanner) et un outil de mesure rejouable. Constat : le site était sobre. Un
commit de textures HD a doublé son poids (233 → 463 Ko) tout en restant sous les budgets : nous le disons tel quel.

**11. Pourquoi ne pas avoir tout mesuré sur un vrai PC ?**
Pas de compteur RAPL dans notre environnement. La mesure d'énergie réelle reste à faire sur Linux ; tout le reste
(compteurs, temps CPU, poids) est rejouable avec les commandes du dépôt.

**12. Que feriez-vous avec plus de temps ?**
Appliquer et mesurer 2 ou 3 corrections sur un projet externe, tester un second projet JS/PHP/Java, mesurer l'énergie
avec RAPL, élargir les évaluations avec/sans avec des cas écrits par quelqu'un d'autre.
