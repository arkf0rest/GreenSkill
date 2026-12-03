<?php
class ProprietaireController
{
    public function index(array $idsVip)
    {
        $html = '';
        foreach (Proprietaire::all() as $p) {
            $nbBiens = $p->biens->count();
            $agence = Agence::find($p->agence_id);
            if (in_array($p->id, $idsVip)) {
                $html .= "<li>{$p->nom} ({$nbBiens}) - {$agence->nom}</li>";
            }
        }
        $rows = DB::select("SELECT * FROM proprietaires WHERE LOWER(email) LIKE '%@gmail.com'");
        return $html;
    }
}
