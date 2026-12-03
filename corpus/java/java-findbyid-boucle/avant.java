import java.util.*;
public class Cas {
    static int requetes = 0;
    static Map<Long, String> table = new HashMap<>();
    static String findById(long id) { requetes++; return table.get(id); }
    public static void main(String[] a) {
        for (long i = 0; i < 3000; i++) table.put(i, "lot" + i);
        List<Long> ids = new ArrayList<>();
        for (long i = 0; i < 3000; i += 2) ids.add(i);
        StringBuilder sb = new StringBuilder();
        for (Long id : ids) sb.append(findById(id)).append(';');
        System.out.println(sb.length());
        System.err.println("METRIQUE requetes_sql=" + requetes);
    }
}
