import csv
from pathlib import Path
import unittest

from cyberbala import analyze_message


class Examples(unittest.TestCase):
    def test_examples(self):
        with Path(__file__).with_name("test_messages.csv").open(encoding="utf-8") as file:
            for row in csv.DictReader(file):
                with self.subTest(case=row["id"]):
                    result = analyze_message(row["message"])
                    self.assertEqual(result.level, row["expected_level"])
                    self.assertTrue(result.advice)
                    self.assertEqual(bool(result.score), bool(result.reasons))

    def test_spacing(self):
        self.assertEqual(analyze_message(" \n\u200b ").level, "Мәтін енгізілмеді")
        self.assertEqual(analyze_message("SMS\tкодын\nжіберіңіз").score, 5)

    def test_once_per_rule(self):
        self.assertEqual(analyze_message("Кодты жібер! Кодты жібер!").score, 5)
