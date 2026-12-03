public class Cas {
    public static void main(String[] a) {
        long t0 = System.nanoTime();
        int ok = 0;
        for (int i = 0; i < 200000; i++) {
            if (("Q-" + i).matches("Q-\\d+")) ok++;
        }
        System.out.println(ok);
        System.err.println("METRIQUE boucle_ms=" + (System.nanoTime() - t0) / 1_000_000);
    }
}
