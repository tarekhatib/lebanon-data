import math
import unittest

import lebanon_data

from lebanon_data import (
    districts, districts_of, format_lbp, get_district, get_governorate, governorates,
    is_valid_phone, normalize, parse_lbp, parse_phone, search,
)


class Structure(unittest.TestCase):
    def test_counts_and_lookup(self):
        self.assertEqual(len(governorates), 8)
        self.assertEqual(len(districts), 26)
        self.assertEqual(get_governorate("LB-BI")["name_en"], "Beqaa")
        self.assertEqual(get_governorate("beqaa")["iso"], "LB-BI")
        self.assertEqual(get_district("sidon")["governorate"], "south-lebanon")
        self.assertIsNone(get_district("nope"))
        self.assertEqual(sorted(d["id"] for d in districts_of("LB-NA")), ["bint-jbeil", "hasbaya", "marjayoun", "nabatieh"])
        self.assertEqual(len(districts_of("beirut")), 1)

    def test_every_district_has_governorate(self):
        for d in districts:
            self.assertIsNotNone(get_governorate(d["governorate"]), d["id"])


class Search(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize("Zahlé"), "zahle")
        self.assertEqual(normalize("زحلة"), normalize("زحله"))
        self.assertEqual(normalize("أعالي"), normalize("اعالي"))
        self.assertEqual(normalize("  Bint-Jbeil  "), "bint jbeil")

    def test_search(self):
        self.assertEqual(search("Sidon")[0]["item"]["id"], "sidon")
        self.assertEqual(search("Saida")[0]["item"]["id"], "sidon")
        self.assertEqual(search("صيدا")[0]["item"]["id"], "sidon")
        self.assertEqual(search("زحله")[0]["item"]["id"], "zahle")
        self.assertEqual(search("byblos", types=["district"])[0]["item"]["id"], "jbeil")
        self.assertEqual(search("  "), [])
        self.assertEqual(len(search("Beirut", types=["governorate"])), 1)
        self.assertLessEqual(len(search("a", limit=3)), 3)


class Phone(unittest.TestCase):
    def test_mobile_7(self):
        self.assertEqual(
            parse_phone("03 123 456"),
            {"valid": True, "type": "mobile", "e164": "+9613123456", "international": "+961 3 123 456", "national": "03 123 456"},
        )

    def test_mobile_8(self):
        for p in ["70", "71", "76", "78", "79", "81"]:
            r = parse_phone(f"+961 {p} 123 456")
            self.assertTrue(r["valid"], p)
            self.assertEqual(r["type"], "mobile")
            self.assertEqual(r["e164"], f"+961{p}123456")
            self.assertEqual(r["international"], f"+961 {p} 123 456")

    def test_landlines(self):
        r = parse_phone("01 234 567")
        self.assertEqual((r["valid"], r["type"], r["e164"]), (True, "landline", "+9611234567"))
        for n in ["04 123 456", "05 123 456", "06 123 456", "07 123 456", "08 123 456", "09 123 456"]:
            self.assertEqual(parse_phone(n)["type"], "landline", n)

    def test_input_styles(self):
        for s in ["+961 70 123 456", "00961 70 123 456", "961-70-123-456", "070 123 456", "70123456", "(70) 123-456", 70123456]:
            self.assertEqual(parse_phone(s)["e164"], "+96170123456", str(s))

    def test_arabic_digits(self):
        self.assertEqual(parse_phone("٠٣ ١٢٣ ٤٥٦")["e164"], "+9613123456")

    def test_rejects(self):
        self.assertEqual(parse_phone(""), {"valid": False, "reason": "empty"})
        self.assertEqual(parse_phone("abc")["reason"], "invalid-characters")
        self.assertFalse(parse_phone("+33 1 23 45 67 89")["valid"])
        self.assertEqual(parse_phone("+962 7 9012 3456")["reason"], "wrong-country-code")
        self.assertEqual(parse_phone("3 12")["reason"], "wrong-length")
        self.assertEqual(parse_phone("72 123 456")["reason"], "unknown-prefix")
        self.assertEqual(parse_phone(None)["reason"], "not-a-string")
        self.assertTrue(is_valid_phone("03 123 456"))
        self.assertFalse(is_valid_phone("12345"))


class Lbp(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_lbp(1500000), "1,500,000 LBP")
        self.assertEqual(format_lbp(0), "0 LBP")
        self.assertEqual(format_lbp(999), "999 LBP")
        self.assertEqual(format_lbp(1000), "1,000 LBP")
        self.assertEqual(format_lbp(1234.6), "1,235 LBP")
        self.assertEqual(format_lbp(-89500), "-89,500 LBP")
        self.assertEqual(format_lbp(-0.2), "0 LBP")
        self.assertEqual(format_lbp(89500, symbol="LL", position="before"), "LL 89,500")
        self.assertEqual(format_lbp(89500, symbol="none"), "89,500")
        self.assertEqual(format_lbp(1500000, symbol="ل.ل.", digits="arab"), "١٬٥٠٠٬٠٠٠ ل.ل.")

    def test_errors(self):
        with self.assertRaises(TypeError):
            format_lbp(float("nan"))
        with self.assertRaises(TypeError):
            format_lbp("5")
        with self.assertRaises(ValueError):
            format_lbp(1, symbol="USD")

    def test_parse(self):
        self.assertEqual(parse_lbp("1,500,000 LBP"), 1500000)
        self.assertEqual(parse_lbp("LL 89,500"), 89500)
        self.assertEqual(parse_lbp("١٬٥٠٠٬٠٠٠ ل.ل."), 1500000)
        self.assertEqual(parse_lbp("-89,500 LBP"), -89500)
        self.assertTrue(math.isnan(parse_lbp("abc")))
        self.assertTrue(math.isnan(parse_lbp("")))





class LocalityTests(unittest.TestCase):
    def test_localities_link_to_known_places(self):
        from lebanon_data import get_district, get_governorate, localities, localities_of
        self.assertGreater(len(localities), 1000)
        for loc in localities:
            if loc["governorate"] is not None:
                self.assertIsNotNone(get_governorate(loc["governorate"]), loc["id"])
            if loc["district"] is not None:
                self.assertEqual(get_district(loc["district"])["governorate"], loc["governorate"], loc["id"])
        self.assertTrue(any(l.get("wikidata") == "Q3820" for l in localities_of("beirut")))
        self.assertEqual(search("Jounieh", types=["locality"])[0]["item"]["wikidata"], "Q26155")
        self.assertEqual(search("Beyrouth", types=["locality"])[0]["item"]["wikidata"], "Q3820")


class LocalityLookup(unittest.TestCase):
    def test_get_locality_by_id(self):
        self.assertEqual(lebanon_data.get_locality("q3820")["name_en"], "Beirut")
        self.assertEqual(lebanon_data.get_locality("aley-aley")["id"], "aley-aley")
        self.assertIsNone(lebanon_data.get_locality("Q3820"))
        self.assertIsNone(lebanon_data.get_locality("nope"))
        self.assertIsNone(lebanon_data.get_locality(""))
        self.assertIsNone(lebanon_data.get_locality(None))
        self.assertIsNone(lebanon_data.get_locality(3820))
        self.assertIsNone(lebanon_data.get_locality([]))

    def test_locality_by_wikidata(self):
        self.assertIs(lebanon_data.locality_by_wikidata("Q3820"), lebanon_data.get_locality("q3820"))
        self.assertIs(lebanon_data.locality_by_wikidata("q3820"), lebanon_data.get_locality("q3820"))
        self.assertIs(lebanon_data.locality_by_wikidata(" Q3820 \r\n"), lebanon_data.get_locality("q3820"))
        self.assertIs(lebanon_data.locality_by_wikidata("\tQ26338\n"), lebanon_data.get_locality("aley-aley"))

        self.assertEqual(lebanon_data.locality_by_wikidata("Q26338")["id"], "aley-aley")
        self.assertIsNone(lebanon_data.get_locality("q26338"))
        self.assertIs(lebanon_data.get_locality("aley-aley"), lebanon_data.locality_by_wikidata("Q26338"))

        self.assertIsNone(lebanon_data.locality_by_wikidata("\u00a0Q3820"))
        self.assertIsNone(lebanon_data.locality_by_wikidata("\ufeffQ3820"))

        self.assertIsNone(lebanon_data.locality_by_wikidata(""))
        self.assertIsNone(lebanon_data.locality_by_wikidata("   "))
        self.assertIsNone(lebanon_data.locality_by_wikidata("Q0"))
        self.assertIsNone(lebanon_data.locality_by_wikidata("Q99999999999"))
        self.assertIsNone(lebanon_data.locality_by_wikidata(None))
        self.assertIsNone(lebanon_data.locality_by_wikidata(3820))
        self.assertIsNone(lebanon_data.locality_by_wikidata([]))

    def test_round_trips_all_localities_and_exports(self):
        self.assertIn("get_locality", lebanon_data.__all__)
        self.assertIn("locality_by_wikidata", lebanon_data.__all__)
        for loc in lebanon_data.localities:
            self.assertIs(lebanon_data.get_locality(loc["id"]), loc)
            self.assertIs(lebanon_data.locality_by_wikidata(loc.get("wikidata")), loc)


if __name__ == "__main__":
    unittest.main()
