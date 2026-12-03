# Guide pas à pas : les 3 choses qui demandent un PC avec connexion

Chacune prend 5 à 15 minutes. Dans l'ordre de rentabilité pour la note.

## 1. Appliquer le skill au dépôt du sujet (le plus important)
Dès que le dépôt du sujet existe (voir aussi `docs/JOUR_J.md`) :
1. Cloner le dépôt de l'équipe et ouvrir Claude Code dedans.
2. Installer le plugin : `/plugin marketplace add arkf0rest/GreenSkill` puis `/plugin install greenskill@greenskill`.
3. Lancer : `/greenskill:greenskill-analyser . --rapport` (écrit `GREENSKILL_RAPPORT.md`).
4. Pour chiffrer une correction : `/greenskill:greenskill-mesurer` avec la commande « avant » et la commande « après ».
5. Me renvoyer le rapport (ou le dépôt) : je trie les pistes et prépare les chiffres du jury.

## 2. Mesure d'énergie réelle (RAPL) sur Linux
Notre conteneur n'a pas de compteur d'énergie : les chiffres de `demo/RESULTATS_ENERGIE.md` sont des estimations.
Sur un PC **Linux sur matériel réel** (pas une machine virtuelle) :
```bash
git clone https://github.com/arkf0rest/GreenSkill && cd GreenSkill
pip install codecarbon
ls /sys/class/powercap/        # doit lister intel-rapl:0 ; sinon voir l'étape suivante
sudo chmod -R a+r /sys/class/powercap/intel-rapl*   # RAPL est lisible seulement par root par défaut
python3 demo/mesure_carbone.py -n 5 --markdown demo/RESULTATS_ENERGIE_RAPL.md
```
Si `powercap` n'existe pas (AMD récent, VM, Mac, Windows), la mesure restera une estimation : le dire tel quel.
Renvoyer le fichier `RESULTATS_ENERGIE_RAPL.md` : je l'intègre au README avec la mention « mesuré ».

## 3. Installation depuis claude.ai (non testée par nous)
1. Sur le dépôt `arkf0rest/GreenSkill`, télécharger le code (Code > Download ZIP) et dézipper.
2. Zipper séparément `skills/greenskill-analyser` et `skills/greenskill-mesurer` (chaque ZIP doit contenir le dossier du skill avec `SKILL.md` à l'intérieur).
3. Sur claude.ai : Paramètres > Capacités > Skills > Importer, un ZIP à la fois.
4. Tester avec : « Réduis la consommation de ce code : » suivi d'un petit extrait (par exemple une boucle avec une requête SQL).
5. Noter ce qui se passe (le skill se déclenche-t-il ? le rapport a-t-il le bon format ?) et me l'envoyer : je corrige et j'ajoute le résultat au README.
Sans accès aux scripts (pas d'exécution de Python sur claude.ai), le skill fonctionne par lecture seule : c'est normal.
