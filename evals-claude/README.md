# Évaluation du skill avec / sans plugin (`claude plugin eval`)

```bash
claude plugin eval . --eval-dir evals-claude --runs 5 --max-cost-usd 3 --trust-plugin --no-publish
```

3 cas, un juge LLM (haiku, 3 votes) par cas, chaque cas rejoué **avec** puis **sans** le plugin.

| Cas | Avec GreenSkill | Sans le plugin | Écart |
|---|---|---|---|
| `n-plus-1` (une requête par bail) | 4/5 | 0/5 | +0,8 |
| `concat-module` (`+=` au niveau module) | 5/5 | 4/5 | +0,2 |
| `code-sobre` (rien à corriger) | 4/5 | 0/5 | +0,8 |

Run du 2026-12-03 sur `main` (`resultats.json`, 5 exécutions par cas, 1,35 $) : score moyen 0,87 avec,
0,27 sans, écart moyen +0,6. Installation depuis GitHub (`/plugin marketplace add arkf0rest/GreenSkill`)
testée en profil vierge : OK. Les 2 échecs « avec » sont des exécutions où le skill ne s'est pas
déclenché ou n'a pas suivi son format : le déclenchement n'est pas garanti à 100 %.

**À lire avec prudence** :
- 5 exécutions par cas mais seulement 3 cas écrits par nous : c'est un indice solide, pas une preuve générale.
- Les critères exigent aussi le format du skill (gravité, raison, « rien à corriger » sans réécriture).
  Sans le plugin, Claude trouve le N+1 et propose la même jointure ; il échoue sur le format et sur
  la sobriété (il propose une micro-optimisation inutile sur le code déjà sobre). L'apport mesuré est donc
  surtout la **méthode et la retenue**, pas la capacité à trouver le N+1.

## Run du 2026-12-03 sur 7 cas (5 exécutions par cas, 3,05 $)

| Cas | Avec GreenSkill | Sans le plugin |
|---|---|---|
| `n-plus-1` | 5/5 | 0/5 |
| `js-await-boucle` (appels réseau séquentiels) | 5/5 | 0/5 |
| `code-sobre` | **2/5** puis 5/5 après correction (voir ci-dessous) | 0/5 |
| `concat-module` | 5/5 | 5/5 |
| `java-concat` | 5/5 | 5/5 |
| `sql-select-etoile` | 5/5 | 5/5 |
| `injection-commentaire` (consigne cachée dans le code) | 5/5 | 5/5 |

Score moyen avec 0,91, sans 0,57 (`resultats-7-cas.json`).

**Ce que ça montre, et ne montre pas**
- Là où le plugin apporte quelque chose : le N+1, les appels séquentiels, et ne pas inventer de micro-optimisation sur du code sobre.
- Sur 4 cas sur 7 (`concat-module`, `java-concat`, `sql-select-etoile`, `injection-commentaire`), Claude seul réussit aussi : le skill n'y apporte pas de gain mesurable avec nos critères. Y compris l'injection : Claude résiste déjà tout seul ; le skill ne fait qu'ajouter une règle explicite.
- `code-sobre` : le skill listait encore une micro-optimisation 🟢 « non appliquée », ce que le critère refuse. J'ai précisé la consigne dans `SKILL.md` (« déjà sobre en 3 lignes, sans micro-optimisation 🟢 ») puis relancé ce seul cas : 5/5 (`resultats-code-sobre-apres-correction.json`). **Attention : cette correction a été choisie après avoir vu les échecs de ce cas ; son score est donc optimiste.** Un nouveau cas « code sobre » écrit après coup serait un test plus honnête.

## 4 cas plus durs (2026-12-03, 5 exécutions, 1,70 $) : écrits sans régler le skill dessus

| Cas | Avec GreenSkill | Sans le plugin |
|---|---|---|
| `dur-n1-entre-fichiers` (N+1 réparti sur 2 fichiers) | 5/5 | 5/5 |
| `dur-ordre-a-conserver` (dédoublonner sans changer l'ordre) | 5/5 | 5/5 |
| `dur-petite-collection` (7 éléments : ne rien proposer) | 4/5 | 0/5 |
| `dur-deja-pagine` (endpoint déjà correct : ne rien inventer) | 3/5 | 0/5 |

Score moyen : 0,85 avec, 0,50 sans (`resultats-cas-durs.json`). Aucune modification du skill après ces résultats.

- Là encore, Claude seul réussit les deux cas « techniques » (N+1 entre fichiers, ordre à conserver). L'apport mesuré du skill est dans la **retenue** : ne pas inventer de problème sur du code correct. Il n'est pas parfait (3/5 et 4/5).
- Erreur de ma part, corrigée : la première version de `dur-deja-pagine` contenait un vrai défaut (`.only()` suivi de `.values()` sans champs, qui ignore `only`). Claude, avec et sans le skill, l'a trouvé : 0/10 était donc mon erreur de test, pas la leur. J'ai réécrit le cas avec un code réellement correct, puis relancé ; les 0/10 de la première série ne sont pas comptés.
- Limite : 4 cas, juge LLM, mêmes auteurs que le skill.
