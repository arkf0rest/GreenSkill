import json, os, subprocess, sys, tempfile, unittest

SCAN = os.path.join(os.path.dirname(__file__), "..", "skills", "greenskill-analyser", "scripts", "greenscan.py")
CODE = 'def f(db, ids):\n    for i in ids:\n        db.execute("SELECT * FROM t WHERE id=%s" % i)\n'


def sh(*a, cwd):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)


class TestSortie(unittest.TestCase):
    def test_sarif_valide(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, "a.py"), "w").write(CODE)
            sh(sys.executable, SCAN, "a.py", "--sarif", "r.sarif", cwd=d)
            s = json.load(open(os.path.join(d, "r.sarif")))
            self.assertEqual(s["version"], "2.1.0")
            r = s["runs"][0]["results"][0]
            self.assertEqual(r["ruleId"], "DB-LOOP")
            self.assertEqual(r["level"], "error")
            self.assertEqual(r["locations"][0]["physicalLocation"]["region"]["startLine"], 3)

    def test_lignes_modifiees_seulement(self):
        with tempfile.TemporaryDirectory() as d:
            for c in (["git", "init", "-q"], ["git", "config", "user.email", "a@b"], ["git", "config", "user.name", "t"]):
                sh(*c, cwd=d)
            open(os.path.join(d, "a.py"), "w").write(CODE)
            sh("git", "add", ".", cwd=d); sh("git", "commit", "-qm", "x", cwd=d)
            sortie = sh(sys.executable, SCAN, ".", "--changed-only", "--json", cwd=d).stdout
            self.assertEqual(json.loads(sortie)["constats"], [])  # le vieux problème n'est pas signalé
            open(os.path.join(d, "a.py"), "a").write(CODE.replace("def f", "def g"))
            sortie = json.loads(sh(sys.executable, SCAN, ".", "--changed-only", "--json", cwd=d).stdout)
            self.assertEqual({c["ligne"] for c in sortie["constats"]}, {6})


if __name__ == "__main__":
    unittest.main()
