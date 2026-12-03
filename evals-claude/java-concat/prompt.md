---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Réduis la consommation de ce code Java :

```java
String exporter(List<Bail> baux) {
    String csv = "";
    for (Bail b : baux) {
        csv += b.getId() + ";" + b.getLoyer() + "\n";
    }
    return csv;
}
```
