public class QuittanceService {
    public String resume(List<Long> ids) {
        String out = "";
        for (Long id : ids) {
            Quittance q = repo.findById(id).orElseThrow();
            if (q.getRef().matches("Q-\\d+")) {
                out += q.getRef() + ";" + q.getMontant() + "\n";
            }
        }
        return out;
    }
}
