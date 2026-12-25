from core import *
import unittest, hashlib


class Tests(unittest.TestCase):
    def test_catalogues(self):
        for name, digest in json.loads((ROOT / "sources.json").read_text()).items():
            self.assertEqual(
                hashlib.sha256((ROOT / "data" / name).read_bytes()).hexdigest(), digest
            )

    def test_mobile(self):
        self.assertEqual({a["op"] for a in search(QUESTIONS[0])["rows"][:3]}, set(OPS))

    def test_data(self):
        r = search(QUESTIONS[1])
        self.assertEqual({a["op"] for a in r["rows"]}, {"iam", "orange"})
        self.assertIn("grand public", r["message"])

    def test_internet(self):
        self.assertEqual(
            [a["price"] for a in search(QUESTIONS[2])["rows"][:2]], [400, 349]
        )

    def test_budget(self):
        self.assertEqual(
            [a["price"] for a in search("forfait 25 Go à 100 DH")["rows"]], [99, 99]
        )

    def test_null(self):
        self.assertFalse(search("VPN", 300)["rows"])

    def test_pro(self):
        self.assertFalse(search("inwi entreprise")["rows"])

    def test_speed(self):
        self.assertEqual(search("fibre 200 Mbps", 500)["rows"][0]["price"], 500)

    def test_other(self):
        self.assertFalse(search("Quel temps fait-il ?")["rows"])

    def test_sources(self):
        self.assertEqual(len(OFFERS), 31)
        for a in OFFERS:
            self.assertTrue(
                0 < a["page"] <= {"iam": 31, "inwi": 62, "orange": 4}[a["op"]]
            )

    def test_units(self):
        self.assertEqual(len(search("forfait 25Go à 100 DH")["rows"]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
