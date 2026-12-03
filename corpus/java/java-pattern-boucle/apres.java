import java.util.regex.Pattern;
public class Cas {
    private static final Pattern REF = Pattern.compile("Q-\\d+");
    public static void main(String[] a) {
        long t0 = System.nanoTime();
        int ok = 0;
        for (int i = 0; i < 200000; i++) {
            if (REF.matcher("Q-" + i).matches()) ok++;
        }
        System.out.println(ok);
        System.err.println("METRIQUE boucle_ms=" + (System.nanoTime() - t0) / 1_000_000);
    }
}
