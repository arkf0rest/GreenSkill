<?php
$db = new PDO("sqlite::memory:");
$db->exec("CREATE TABLE agence(id INTEGER PRIMARY KEY, nom TEXT); CREATE TABLE bien(id INTEGER PRIMARY KEY, agence_id INTEGER, loyer INTEGER)");
$db->beginTransaction();
for ($i = 0; $i < 100; $i++) $db->exec("INSERT INTO agence VALUES($i, 'agence$i')");
for ($i = 0; $i < 1500; $i++) $db->exec("INSERT INTO bien VALUES($i, " . ($i % 100) . ", " . (400 + $i % 900) . ")");
$db->commit();
$requetes = 0;
$biens = $db->query("SELECT id, agence_id, loyer FROM bien ORDER BY id")->fetchAll(PDO::FETCH_ASSOC); $requetes++;
$out = [];
foreach ($biens as $b) {
    $st = $db->prepare("SELECT nom FROM agence WHERE id = ?"); $st->execute([$b['agence_id']]); $requetes++;
    $out[] = $st->fetchColumn() . ";" . $b['loyer'];
}
echo md5(implode("\n", $out)), "\n";
fwrite(STDERR, "METRIQUE requetes_sql=$requetes\n");
