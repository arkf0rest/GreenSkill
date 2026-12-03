public class Cas {
    public static void main(String[] a) {
        long t0 = System.nanoTime();
        StringBuilder sb = new StringBuilder(20000 * 12);
        for (int i = 0; i < 20000; i++) {
            sb.append("ligne ").append(i).append('\n');
        }
        System.out.println(sb.length());
        System.err.println("METRIQUE boucle_ms=" + (System.nanoTime() - t0) / 1_000_000);
    }
}
