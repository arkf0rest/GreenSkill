"""La simulation d'énergie doit rester étiquetée « SIMULÉ » partout et ne jamais se présenter comme une mesure."""
import json, os, re, subprocess, sys, unittest

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SIM = os.path.join(RACINE, "simulation")


class TestSimulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, os.path.join(SIM, "simuler_energie.py")], check=True, capture_output=True)
        cls.md = open(os.path.join(SIM, "ENERGIE_SIMULEE.md"), encoding="utf-8").read()
        cls.js = json.load(open(os.path.join(SIM, "ENERGIE_SIMULEE.json"), encoding="utf-8"))

    def test_etiquette_partout(self):
        self.assertIn("pas une mesure RAPL", self.md.splitlines()[2])
        self.assertTrue(self.md.rstrip().endswith("pas une mesure RAPL._"))
        self.assertIn("SIMULÉ", self.js["etiquette"])
        for r in self.js["resultats"]:
            self.assertIn("SIMULÉ", r["etiquette"])
        for ligne in self.md.splitlines():
            if ligne.startswith("| Scénario") or ligne.startswith("| Poste"):
                self.assertIn("SIMULÉ", ligne)

    def test_formule_et_hypotheses_visibles(self):
        self.assertIn("E_total   = E_cpu + E_ram + E_distant", self.md)
        for cle in ("puissance_cpu_w", "cout_requete_sql_j", "cout_appel_api_j"):
            self.assertIn(f"`{cle}`", self.md)

    def test_jamais_presente_comme_mesure(self):
        textes = [self.md] + [open(os.path.join(RACINE, f), encoding="utf-8").read()
                              for f in ("README.md", "docs/RAPPORT_AVANT_APRES.md")]
        for t in textes:
            for ligne in t.splitlines():
                if "ENERGIE_SIMULEE" in ligne or "simul" in ligne.lower() and re.search(r"\bJ\b|joule", ligne):
                    self.assertRegex(ligne, r"SIMUL|simulation", ligne)
                    self.assertNotRegex(ligne.lower(), r"énergie mesurée|mesure rapl réelle :", ligne)

    def test_gain_demo(self):
        demo = self.js["resultats"][0]
        self.assertEqual(demo["id"], "demo-gestion-locative")
        self.assertLess(demo["variation"], -0.9)


if __name__ == "__main__":
    unittest.main()
