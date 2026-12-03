public class QuittanceService {
    private static final Pattern REF_QUITTANCE = Pattern.compile("Q-\\d+");  // compilé une fois

    public String resume(List<Long> ids) {
        // 1 requête (IN) au lieu d'une par id
        Map<Long, Quittance> parId = repo.findAllById(ids).stream()
                .collect(Collectors.toMap(Quittance::getId, q -> q));
        StringBuilder out = new StringBuilder(ids.size() * 32);
        for (Long id : ids) {                       // même ordre que la liste d'entrée
            Quittance q = parId.get(id);
            if (q == null) throw new NoSuchElementException("No value present");  // comme orElseThrow()
            if (REF_QUITTANCE.matcher(q.getRef()).matches()) {
                out.append(q.getRef()).append(';').append(q.getMontant()).append('\n');
            }
        }
        return out.toString();
    }
}
