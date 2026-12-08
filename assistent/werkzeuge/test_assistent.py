"""Tests für das Datenwerkzeug. Start: python3 -m unittest discover -s assistent/werkzeuge"""

import os
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

import assistent as a


class Basis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.alt = a.DATEN
        a.DATEN = Path(self.tmp.name)
        os.environ["ASSISTENT_HEUTE"] = "2026-12-07"

    def tearDown(self):
        a.DATEN = self.alt
        os.environ.pop("ASSISTENT_HEUTE", None)
        self.tmp.cleanup()

    def run_cli(self, *args):
        return a.ausfuehren(list(args))


class Hilfen(Basis):
    def test_betrag_deutsch(self):
        self.assertEqual(a.betrag("12,50"), Decimal("12.50"))
        self.assertEqual(a.betrag("1.234,56 €"), Decimal("1234.56"))
        self.assertEqual(a.betrag("9.99"), Decimal("9.99"))
        with self.assertRaises(a.Fehler):
            a.betrag("abc")
        with self.assertRaises(a.Fehler):
            a.betrag("0")

    def test_datum(self):
        self.assertEqual(a.datum("morgen"), "2026-12-08")
        self.assertEqual(a.datum("24.12.2026"), "2026-12-24")
        self.assertEqual(a.datum("2026-12-24"), "2026-12-24")
        self.assertEqual(a.datum("3.1."), "2027-01-03")  # liegt in der Vergangenheit, also nächstes Jahr
        with self.assertRaises(a.Fehler):
            a.datum("irgendwann")

    def test_euro(self):
        self.assertEqual(a.euro(Decimal("1234.5")), "1.234,50 €")


class Aufgaben(Basis):
    def test_ablauf(self):
        self.assertIn("Aufgabe 1 angelegt", self.run_cli("aufgabe", "neu", "Lead-Magnet", "--faellig", "heute"))
        self.run_cli("aufgabe", "neu", "Gewerbe anmelden", "--faellig", "2026-12-01")
        self.run_cli("aufgabe", "neu", "Ohne Datum")
        liste = self.run_cli("aufgabe", "liste").splitlines()
        self.assertTrue(liste[0].startswith("[2] Gewerbe anmelden"))
        self.assertIn("überfällig", liste[0])
        self.assertTrue(liste[-1].startswith("[3]"))
        self.assertIn("Erledigt", self.run_cli("aufgabe", "erledigt", "2"))
        self.assertNotIn("Gewerbe", self.run_cli("aufgabe", "liste"))
        with self.assertRaises(a.Fehler):
            self.run_cli("aufgabe", "erledigt", "99")


class Ausgaben(Basis):
    def test_monat_budget_abos(self):
        self.run_cli("ausgabe", "budget", "100")
        self.run_cli("ausgabe", "neu", "12,99", "Canva", "--kategorie", "Werkzeuge", "--abo")
        self.run_cli("ausgabe", "neu", "30", "Buch", "--kategorie", "Lernen")
        self.run_cli("ausgabe", "neu", "5", "Alt", "--datum", "2026-11-03")
        bericht = self.run_cli("ausgabe", "monat")
        self.assertIn("42,99 €", bericht)
        self.assertIn("noch 57,01 € übrig", bericht)
        self.assertNotIn("Alt", bericht)
        self.assertIn("Canva", self.run_cli("ausgabe", "abos"))


class Leads(Basis):
    def test_trichter_und_nachfassen(self):
        self.run_cli("lead", "neu", "Anna", "--quelle", "Instagram", "--nachfassen", "heute")
        self.run_cli("lead", "neu", "Ben")  # Standard: in 2 Tagen
        self.assertIn("Anna", self.run_cli("lead", "faellig"))
        self.assertNotIn("Ben", self.run_cli("lead", "faellig"))
        self.run_cli("lead", "status", "1", "kontaktiert", "--notiz", "DM geschickt")
        self.assertIn("kein Nachfassen", self.run_cli("lead", "faellig"))
        self.run_cli("lead", "status", "2", "gewonnen")
        self.assertIn("gewonnen 1", self.run_cli("lead", "liste"))
        with self.assertRaises(a.Fehler):
            self.run_cli("lead", "status", "1", "vielleicht")


class Berichte(Basis):
    def test_briefing_und_woche(self):
        self.assertIn("keine Aufgabe fällig", self.run_cli("briefing"))
        self.run_cli("aufgabe", "neu", "Skript schreiben", "--faellig", "heute")
        self.run_cli("lead", "neu", "Anna", "--nachfassen", "heute")
        self.run_cli("idee", "neu", "3 Fehler beim ersten E-Book", "--kanal", "Instagram")
        self.run_cli("ausgabe", "neu", "10", "Test")
        b = self.run_cli("briefing")
        for teil in ("Skript schreiben", "Heute nachfassen", "3 Fehler", "10,00 €"):
            self.assertIn(teil, b)
        self.run_cli("aufgabe", "erledigt", "1")
        self.run_cli("idee", "status", "1", "veroeffentlicht")
        w = self.run_cli("woche")
        self.assertIn("Erledigte Aufgaben: 1", w)
        self.assertIn("Veröffentlichte Beiträge insgesamt: 1", w)

    def test_notizen(self):
        self.run_cli("notiz", "neu", "Kunde will Vorlage für Wochenplan", "--tags", "produktidee")
        self.assertIn("Wochenplan", self.run_cli("notiz", "suche", "produktidee"))
        self.assertIn("Keine Notiz", self.run_cli("notiz", "suche", "xyz"))


if __name__ == "__main__":
    unittest.main()
