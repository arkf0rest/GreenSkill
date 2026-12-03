import os, subprocess, sys, tempfile, unittest

BUDGET = os.path.join(os.path.dirname(__file__), "..", "ci", "budget_statique.py")


class TestBudget(unittest.TestCase):
    def lancer(self, d):
        return subprocess.run([sys.executable, BUDGET, d], capture_output=True, text=True)

    def test_petit_site_ok(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "index.html"), "w") as f:
                f.write('<img src="a.png"><script src="a.js"></script>')
            open(os.path.join(d, "a.png"), "wb").write(b"x" * 10_000)
            open(os.path.join(d, "a.js"), "w").write("console.log(1)")
            self.assertEqual(self.lancer(d).returncode, 0)

    def test_image_trop_lourde_echoue(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "gros.jpg"), "wb").write(b"x" * 400_000)
            r = self.lancer(d)
            self.assertEqual(r.returncode, 1)
            self.assertIn("image trop lourde", r.stdout)


if __name__ == "__main__":
    unittest.main()
