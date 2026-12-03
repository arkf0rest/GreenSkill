<?php
$db = new PDO("sqlite::memory:");
$db->exec("CREATE TABLE agence(id INTEGER PRIMARY KEY, nom TEXT); CREATE TABLE bien(id INTEGER PRIMARY KEY, agence_id INTEGER, loyer INTEGER)");
$db->beginTransaction();
for ($i = 0; $i < 100; $i++) $db->exec("INSERT INTO agence VALUES($i, 'agence$i')");
for ($i = 0; $i < 1500; $i++) $db->exec("INSERT INTO bien VALUES($i, " . ($i % 100) . ", " . (400 + $i % 900) . ")");
$db->commit();
$requetes = 0;
$lignes = $db->query("SELECT a.nom, b.loyer FROM bien b JOIN agence a ON a.id = b.agence_id ORDER BY b.id")->fetchAll(PDO::FETCH_NUM); $requetes++;
$out = array_map(fn($l) => $l[0] . ";" . $l[1], $lignes);
echo md5(implode("\n", $out)), "\n";
fwrite(STDERR, "METRIQUE requetes_sql=$requetes\n");
