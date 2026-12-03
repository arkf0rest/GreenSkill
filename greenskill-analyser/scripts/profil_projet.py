#!/usr/bin/env python3
"""GreenSkill - génère le profil d'éco-conception d'un projet (references/projet.md).

    python3 profil_projet.py <racine_du_projet> [--ecrire chemin/projet.md]

Détecte langages, frameworks et ORM à partir des manifestes (package.json, requirements.txt,
pyproject.toml, composer.json, *.csproj, pom.xml, build.gradle) et produit une fiche qui dit
à Claude quelles fiches charger, quels idiomes utiliser et comment compter les requêtes.
"""
import argparse
import glob
import json
import os
import re
import sys

# marqueur trouvé dans un manifeste -> (nom, fiche, idiomes de correction, comptage des requêtes)
CATALOGUE = [
    ("django", "Django", "python.md", "select_related / prefetch_related, annotate(Count), bulk_create, .iterator(), .only()",
     "assertNumQueries dans les tests, django-debug-toolbar"),
    ("flask", "Flask", "python.md", "voir l'ORM utilisé ; cache de configuration au démarrage", ""),
    ("fastapi", "FastAPI", "python.md", "async de bout en bout, httpx.AsyncClient partagé, pas d'I/O bloquante dans les routes", ""),
    ("sqlalchemy", "SQLAlchemy", "sql-orm.md", "selectinload / joinedload, session.execute(insert(...), [...]) en lot",
     "événement before_cursor_execute"),
    ("pandas", "pandas", "python.md", "opérations vectorisées, read_csv(usecols, dtype, chunksize), merge au lieu de boucles", ""),
    ("react", "React", "javascript-typescript.md", "useMemo/useCallback ciblés, nettoyage des useEffect, virtualisation, lazy()", ""),
    ("next", "Next.js", "front-web.md", "next/image, rendu serveur/statique, import() dynamique", ""),
    ("vue", "Vue", "javascript-typescript.md", "computed plutôt que méthodes, v-memo, onUnmounted, defineAsyncComponent", ""),
    ("@angular/core", "Angular", "javascript-typescript.md", "OnPush, async pipe, takeUntilDestroyed, trackBy", ""),
    ("express", "Express", "javascript-typescript.md", "compression(), cache HTTP, pas de fs.*Sync dans les handlers", ""),
    ("@nestjs/core", "NestJS", "javascript-typescript.md", "CacheModule, intercepteurs de compression, requêtes groupées", ""),
    ("prisma", "Prisma", "sql-orm.md", "findMany({ where: { id: { in } } }), include/select, createMany", "$on('query') / log: ['query']"),
    ("typeorm", "TypeORM", "sql-orm.md", "relations / leftJoinAndSelect, In(ids), save([...]) en lot", "logging: ['query']"),
    ("sequelize", "Sequelize", "sql-orm.md", "include, Op.in, bulkCreate, attributes: [...]", "logging: console.log"),
    ("mongoose", "Mongoose", "sql-orm.md", "populate, $in, lean(), projection, insertMany", "mongoose.set('debug', true)"),
    ("laravel/framework", "Laravel", "php.md", "with() / withCount(), whereIn, chunk()/lazy(), insert en lot, Cache::remember",
     "DB::enableQueryLog(), Debugbar, Model::preventLazyLoading()"),
    ("symfony/framework-bundle", "Symfony", "php.md", "cache applicatif, HttpClient partagé", "Profiler Symfony"),
    ("doctrine/orm", "Doctrine", "sql-orm.md", "JOIN FETCH, toIterable(), flush() par lots + clear()", "Profiler / DebugStack"),
    ("Microsoft.EntityFrameworkCore", "EF Core", "csharp.md", "Include / projection Select, AsNoTracking, Where(ids.Contains), ExecuteUpdate",
     "LogTo / DbCommandInterceptor"),
    ("Microsoft.AspNetCore", "ASP.NET Core", "csharp.md", "IHttpClientFactory, ResponseCompression, OutputCache, async/await", ""),
    ("Microsoft.NET.Sdk.Web", "ASP.NET Core", "csharp.md", "IHttpClientFactory, ResponseCompression, OutputCache, async/await", ""),
    ("spring-boot", "Spring Boot", "java.md", "@EntityGraph / join fetch, findAllById, saveAll + batch_size, Pageable",
     "hibernate.generate_statistics=true"),
    ("hibernate", "Hibernate", "sql-orm.md", "FetchType.LAZY, join fetch, batch_size", "hibernate.generate_statistics=true"),
]
EXT_LANG = {".py": "Python", ".js": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".jsx": "JavaScript",
            ".vue": "Vue", ".php": "PHP", ".cs": "C#", ".java": "Java", ".kt": "Kotlin", ".sql": "SQL"}
IGNORES = {"node_modules", ".git", "vendor", "dist", "build", "bin", "obj", "target", "__pycache__", ".venv", "venv"}


def lire(chemin):
    try:
        with open(chemin, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def manifestes(racine):
    motifs = ["package.json", "requirements*.txt", "pyproject.toml", "Pipfile", "composer.json",
              "*.csproj", "pom.xml", "build.gradle", "build.gradle.kts"]
    trouves = []
    for dossier, sous, fichiers in os.walk(racine):
        sous[:] = [d for d in sous if d not in IGNORES and not d.startswith(".")]
        if dossier.count(os.sep) - racine.count(os.sep) > 3:
            sous[:] = []
        for m in motifs:
            trouves += glob.glob(os.path.join(dossier, m))
    return trouves


def langages(racine):
    compte = {}
    for dossier, sous, fichiers in os.walk(racine):
        sous[:] = [d for d in sous if d not in IGNORES and not d.startswith(".")]
        for f in fichiers:
            lang = EXT_LANG.get(os.path.splitext(f)[1].lower())
            if lang:
                compte[lang] = compte.get(lang, 0) + 1
    return sorted(compte.items(), key=lambda kv: -kv[1])


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="GreenSkill : profil d'éco-conception du projet")
    p.add_argument("racine", nargs="?", default=".")
    p.add_argument("--ecrire", help="chemin du fichier à écrire (ex. .claude/skills/greenskill-analyser/references/projet.md)")
    a = p.parse_args()
    racine = os.path.abspath(a.racine)

    mans = manifestes(racine)
    contenu = "\n".join(lire(m) for m in mans)
    detectes = []
    for marqueur, nom, fiche, idiomes, comptage in CATALOGUE:
        if re.search(r'(^|["\'/=\s<>])' + re.escape(marqueur) + r'(["\'/\s:=<>@\[]|$)', contenu, re.I | re.M):
            if nom not in [d[0] for d in detectes]:
                detectes.append((nom, fiche, idiomes, comptage))
    langs = langages(racine)
    fiches = sorted({d[1] for d in detectes} | {"sql-orm.md"} |
                    ({"front-web.md"} if any(l in ("JavaScript", "TypeScript", "Vue") for l, _ in langs) else set()))

    l = ["# Profil GreenSkill du projet", "",
         "Fiche générée par `profil_projet.py`, à compléter par l'équipe. Claude la lit en premier.", "",
         "## Stack détectée", ""]
    l += [f"- Langages (nb de fichiers) : " + (", ".join(f"{n} ({c})" for n, c in langs[:6]) or "aucun")]
    l += [f"- Manifestes : " + (", ".join(os.path.relpath(m, racine) for m in mans) or "aucun")]
    l += ["", "| Framework / ORM | Idiomes de correction à privilégier | Compter les requêtes |", "|---|---|---|"]
    l += [f"| {n} | {i} | {c or '—'} |" for n, _, i, c in detectes] or ["| (rien détecté) | | |"]
    l += ["", "## Fiches à charger", ""] + [f"- `references/{f}`" for f in fiches]
    l += ["", "## À compléter par l'équipe", "",
          "- **Écrans / endpoints critiques** (les plus appelés, ceux qui listent des données) : …",
          "- **Volumes réalistes** (nb de lignes des tables principales, utilisateurs simultanés) : …",
          "- **Conventions** (style, couche d'accès aux données, gestion du cache) : …",
          "- **Faux positifs connus** du scanner (marqués `greenskill: ignore` dans le code) : …",
          "- **Hors périmètre** (code généré, migrations, tests) : …"]
    texte = "\n".join(l) + "\n"
    if a.ecrire:
        os.makedirs(os.path.dirname(os.path.abspath(a.ecrire)), exist_ok=True)
        with open(a.ecrire, "w", encoding="utf-8") as f:
            f.write(texte)
        print(f"Profil écrit dans {a.ecrire}")
    else:
        print(texte)


if __name__ == "__main__":
    main()
