import unittest

from cyberbala import analyze_message


class CyberbalaTests(unittest.TestCase):
    def test_expected_levels(self):
        cases = [
            ("Құттықтаймыз! Сіз сыйлық ұтып алдыңыз. Қазір сілтемеге өтіңіз: https://bad.example", "Қауіпті"),
            ("Аккаунтыңыз жабылады! SMS-кодты дереу жіберіңіз.", "Қауіпті"),
            ("Маған шұғыл ақша аудар.", "Қауіпті"),
            ("Карта нөмірі мен CVV кодын жіберіңіз.", "Қауіпті"),
            ("Мына сілтемені тексеріңіз: https://example.com", "Күмәнді"),
            ("Сіз жеңімпаз атандыңыз", "Күмәнді"),
            ("Ертең сабақ сағат 9:00-де басталады.", "Қауіпсіз болуы мүмкін"),
            ("Үй тапсырмасы: 25-беттегі 3-жаттығу.", "Қауіпсіз болуы мүмкін"),
            ("Кітапхана бүгін сағат 18:00-ге дейін ашық.", "Қауіпсіз болуы мүмкін"),
            ("", "Мәтін енгізілмеді"),
        ]
        for message, expected in cases:
            with self.subTest(message=message):
                self.assertEqual(analyze_message(message).level, expected)

    def test_result_explains_decision(self):
        result = analyze_message("Құпиясөзді қазір жіберіңіз")
        self.assertGreaterEqual(result.score, 5)
        self.assertTrue(result.reasons)
        self.assertTrue(result.advice)


if __name__ == "__main__":
    unittest.main()
