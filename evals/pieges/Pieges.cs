public class Pieges
{
    private static readonly Regex Cp = new Regex(@"\d{5}", RegexOptions.Compiled);

    public int Somme(List<int> valeurs)
    {
        int total = 0;
        foreach (var v in valeurs)
        {
            total += v;                 // addition d'entiers, pas une concaténation
        }
        return total;
    }

    public List<Lot> Charger(AppDbContext db, List<int> ids) =>
        db.Lots.AsNoTracking().Where(l => ids.Contains(l.Id)).ToList();   // une seule requête IN
}
