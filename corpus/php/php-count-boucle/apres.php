<?php
$t = range(1, 400000);
$somme = 0;
foreach ($t as $v) { $somme += $v % 7; }
echo $somme, "\n";
