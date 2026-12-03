public class BiensController : ControllerBase
{
    private readonly AppDbContext _db;

    [HttpGet]
    public List<Bien> Tous() => _db.Biens.ToList();

    [HttpGet("page")]
    public List<BienDto> Page(int page) =>
        _db.Biens.AsNoTracking().OrderBy(b => b.Id).Skip(page * 50).Take(50)
           .Select(b => new BienDto(b.Id, b.Nom)).ToList();
}
