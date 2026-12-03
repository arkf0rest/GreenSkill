<?php
$a = range(0, 7999, 2);
$b = array_flip(range(0, 7999, 3));
$n = 0; $somme = 0;
foreach ($a as $x) { if (isset($b[$x])) { $n++; $somme += $x; } }
echo "$n $somme\n";
