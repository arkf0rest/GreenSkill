<?php
class ProprietaireController
{
    public function index(array $idsVip)
    {
        // 3 requêtes au total (propriétaires filtrés, agences, comptage) au lieu de 1 + 2n,
        // et seulement les propriétaires VIP chargés au lieu de toute la table.
        $proprietaires = Proprietaire::query()
            ->whereIn('id', $idsVip)
            ->withCount('biens')
            ->with('agence:id,nom')
            ->get(['id', 'nom', 'agence_id']);

        $items = [];
        foreach ($proprietaires as $p) {
            $items[] = "<li>{$p->nom} ({$p->biens_count}) - {$p->agence->nom}</li>";
        }
        // Requête SELECT * ... LIKE '%@gmail.com' supprimée : $rows n'était jamais utilisé (à valider).
        return implode('', $items);
    }
}
