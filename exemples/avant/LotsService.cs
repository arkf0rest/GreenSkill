using System.Net.Http;
using System.Text.RegularExpressions;

public class LotsService
{
    private readonly AppDbContext _db;

    public string ExporterCsv(List<int> idsLots)
    {
        string csv = "";
        foreach (var id in idsLots)
        {
            var lot = _db.Lots.FirstOrDefault(l => l.Id == id);
            var client = new HttpClient();
            var prix = client.GetStringAsync($"https://api.exemple.fr/prix/{id}").Result;
            var re = new Regex(@"\d+");
            csv += $"{lot.Id};{lot.Surface};{re.Match(prix).Value}\n";
            _db.SaveChanges();
        }
        return csv;
    }
}
