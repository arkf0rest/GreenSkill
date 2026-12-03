import java.util.*;
public class Cas {
    static int requetes = 0;
    static Map<Long, String> table = new HashMap<>();
    static Map<Long, String> findAllById(List<Long> ids) {
        requetes++;
        Map<Long, String> r = new HashMap<>();
        for (Long id : ids) r.put(id, table.get(id));
        return r;
    }
    public static void main(String[] a) {
        for (long i = 0; i < 3000; i++) table.put(i, "lot" + i);
        List<Long> ids = new ArrayList<>();
        for (long i = 0; i < 3000; i += 2) ids.add(i);
        Map<Long, String> lots = findAllById(ids);
        StringBuilder sb = new StringBuilder();
        for (Long id : ids) sb.append(lots.get(id)).append(';');
        System.out.println(sb.length());
        System.err.println("METRIQUE requetes_sql=" + requetes);
    }
}
