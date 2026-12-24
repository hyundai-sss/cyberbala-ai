from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest


class Interface(unittest.TestCase):
    def test_examples_and_edits(self):
        app = AppTest.from_file(str(Path(__file__).with_name("app.py"))).run()
        self.assertFalse(app.exception)
        app.button[0].click().run()
        self.assertTrue(app.warning)
        for choice, expected in [
            ("Сыйлық туралы хабарлама", "Қауіпті"),
            ("Аккаунтты бұғаттау", "Қауіпті"),
            ("Қалыпты хабарлама", "Қауіпсіз болуы мүмкін"),
            ("Орысша хабарлама", "Қауіпті"),
            ("Қауіпсіздік ескертуі", "Қауіпсіз болуы мүмкін"),
        ]:
            app.selectbox[0].select(choice).run()
            self.assertFalse(any("Нәтиже:" in item.value for item in app.markdown))
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertTrue(any("Нәтиже: " + expected in item.value for item in app.markdown), choice)
        app.text_area[0].set_value("Маған кодты жібер").run()
        app.button[0].click().run()
        self.assertTrue(any("Нәтиже: Қауіпті" in item.value for item in app.markdown))
