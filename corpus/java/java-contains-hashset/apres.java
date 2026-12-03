import java.util.*;
public class Cas {
    public static void main(String[] a) {
        long t0 = System.nanoTime();
        List<Integer> x = new ArrayList<>(), y = new ArrayList<>();
        for (int i = 0; i < 20000; i++) { x.add(i * 2); y.add(i * 3); }
        Set<Integer> ys = new HashSet<>(y);
        long somme = 0; int n = 0;
        for (int v : x) if (ys.contains(v)) { n++; somme += v; }
        System.out.println(n + " " + somme);
        System.err.println("METRIQUE boucle_ms=" + (System.nanoTime() - t0) / 1_000_000);
    }
}
