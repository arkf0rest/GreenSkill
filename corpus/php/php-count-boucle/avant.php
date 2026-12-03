<?php
$t = range(1, 400000);
$somme = 0;
for ($i = 0; $i < count($t); $i++) { $somme += $t[$i] % 7; }
echo $somme, "\n";
