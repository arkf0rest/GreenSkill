<?php
$a = range(0, 7999, 2);
$b = range(0, 7999, 3);
$n = 0; $somme = 0;
foreach ($a as $x) { if (in_array($x, $b)) { $n++; $somme += $x; } }
echo "$n $somme\n";
