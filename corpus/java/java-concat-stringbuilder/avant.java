public class Cas {
    public static void main(String[] a) {
        long t0 = System.nanoTime();
        String s = "";
        for (int i = 0; i < 20000; i++) {
            s += "ligne " + i + "\n";
        }
        System.out.println(s.length());
        System.err.println("METRIQUE boucle_ms=" + (System.nanoTime() - t0) / 1_000_000);
    }
}
