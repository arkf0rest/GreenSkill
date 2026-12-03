#!/bin/sh
# Variante sans l'outil pre-commit : copier dans .git/hooks/pre-commit puis chmod +x.
fichiers=$(git diff --cached --name-only --diff-filter=ACM)
[ -z "$fichiers" ] && exit 0
exec python3 .claude/skills/greenskill-analyser/scripts/greenscan.py --min-gravite forte --fail-on forte $fichiers
