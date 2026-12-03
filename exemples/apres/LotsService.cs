using System.Net.Http;
using System.Text;
using System.Text.RegularExpressions;

public partial class LotsService
{
    private readonly AppDbContext _db;
    private readonly HttpClient _http;   // fourni par IHttpClientFactory

    [GeneratedRegex(@"\d+")]
    private static partial Regex Nombre();

    public async Task<string> ExporterCsvAsync(List<int> idsLots)
    {
        var lots = await _db.Lots.AsNoTracking()
            .Where(l => idsLots.Contains(l.Id))          // 1 requête IN au lieu de n
            .Select(l => new { l.Id, l.Surface })
            .ToDictionaryAsync(l => l.Id);
        var prix = await _http.GetFromJsonAsync<Dictionary<int, string>>(
            $"https://api.exemple.fr/prix?ids={string.Join(',', idsLots)}");   // 1 appel batch

        var sb = new StringBuilder(idsLots.Count * 24);
        foreach (var id in idsLots)
        {
            var lot = lots[id];
            sb.Append(lot.Id).Append(';').Append(lot.Surface).Append(';')
              .Append(Nombre().Match(prix![id]).Value).Append('\n');
        }
        return sb.ToString();
    }
}
