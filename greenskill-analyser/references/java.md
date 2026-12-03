# Java / Kotlin : motifs énergivores

## JV1 🟠 Concaténation de String en boucle
`s += ...` dans une boucle → `StringBuilder` (ou `String.join`, `Collectors.joining`).
Hors boucle, `a + b + c` est déjà optimisé par le compilateur : ne pas signaler.

## JV2 🔴 N+1 JPA / Hibernate
Associations `@OneToMany`/`@ManyToOne` parcourues dans une boucle.
```java
// Avant
for (Immeuble i : immeubleRepo.findAll()) {
    i.getLots().size();          // 1 requête par immeuble
}
// Après
@Query("select distinct i from Immeuble i left join fetch i.lots")
List<Immeuble> findAllWithLots();
// ou @EntityGraph(attributePaths = "lots")
```
- `@ManyToOne` est EAGER par défaut : passer en `fetch = FetchType.LAZY` et charger explicitement.
- Projections DTO / interfaces pour ne lire que les colonnes utiles.
- `findById` dans une boucle → `findAllById(ids)`.
- `save()` dans une boucle → `saveAll()` + `hibernate.jdbc.batch_size`.
- Grosses lectures → pagination (`Pageable`) ou `Stream<T>` avec `@QueryHints` de fetch size.

## JV3 🔴 Appels HTTP en boucle
Nouveau `HttpClient`/`RestTemplate` par appel → instance partagée (pool de connexions).
Appels par élément → endpoint batch ; sinon `CompletableFuture` borné par un executor dimensionné.

## JV4 🟠 Recherche linéaire en boucle
`list.contains()` / `stream().filter(...).findFirst()` dans une boucle → `HashSet` / `HashMap`
(`Collectors.toMap`, `groupingBy`) construit une fois.

## JV5 🟠 Streams mal utilisés
- `stream().count() > 0` → `anyMatch`. `collect(toList()).size()` → `count()`.
- `parallelStream()` sur petites collections ou avec I/O bloquantes : surcoût → stream séquentiel.
- Boxing `Stream<Integer>` sur calcul numérique → `IntStream`/`mapToInt`.

## JV6 🟠 Allocations et recompilation
`Pattern.compile` / `String.matches` / `String.split(regex)` dans une boucle → `static final Pattern`.
`new SimpleDateFormat` à chaque appel → `DateTimeFormatter` statique (thread-safe).
`ArrayList`/`HashMap` sans capacité quand la taille est connue.

## JV7 🟠 I/O
`Files.readAllLines` sur gros fichier → `Files.lines` (dans un try-with-resources) / `BufferedReader`.
Flux non bufferisés (`FileInputStream` lu octet par octet) → `BufferedInputStream`.
Ressources sans try-with-resources → les fermer.

## JV8 🟠 Attente active
`while (!ready) Thread.sleep(…)` → `CountDownLatch`, `CompletableFuture`, `BlockingQueue`.
Tâches planifiées trop fréquentes (`@Scheduled(fixedRate = 1000)`) → fréquence adaptée au besoin.

## JV9 🟢 Divers
- Logs : `log.debug("x=" + obj)` construit la chaîne même désactivé → `log.debug("x={}", obj)`.
- Exceptions pour le contrôle de flux.
- Kotlin : `list.filter{}.map{}.first()` sur grosses listes → `asSequence()`.
