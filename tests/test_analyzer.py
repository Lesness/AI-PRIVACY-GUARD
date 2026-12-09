import unittest

from backend.ml_core.analyzer import PrivacyAnalyzer


class TestPrivacyAnalyzer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = PrivacyAnalyzer()

    def test_valid_iin_and_bin_classification(self):
        # 950101350121 — валидный контрольный разряд ИИН; 050140000011 — валидный БИН; 123456789012 — случайное число
        text = "Гражданин 950101350121 заключил договор с ТОО «Ромашка» 050140000011, накладная 123456789012."
        entities = self.analyzer.analyze(text)
        by_val = {e["value"]: e for e in entities}

        self.assertIn("950101350121", by_val)
        self.assertEqual(by_val["950101350121"]["type"], "IIN")
        self.assertEqual(by_val["950101350121"]["action"], "mask")

        self.assertIn("050140000011", by_val)
        self.assertEqual(by_val["050140000011"]["type"], "BIN")
        self.assertEqual(by_val["050140000011"]["action"], "keep")

        self.assertNotIn("123456789012", by_val)

    def test_demo_iin_with_marker_accepted(self):
        text = "ИИН 950101350123 указан в анкете."
        entities = self.analyzer.analyze(text)
        iins = [e for e in entities if e["type"] == "IIN"]
        self.assertEqual(len(iins), 1)
        self.assertEqual(iins[0]["value"], "950101350123")

    def test_doc_requires_document_context(self):
        text = "Договор № 1234567 от 01.02.2026. Удостоверение личности № 045678912."
        entities = self.analyzer.analyze(text)
        docs = [e["value"] for e in entities if e["type"] == "DOC"]
        self.assertEqual(docs, ["045678912"])

    def test_iban_with_spaces(self):
        text = "Расчетный счет: KZ86 125K ZT50 0410 0100 в банке."
        entities = self.analyzer.analyze(text)
        ibans = [e["value"] for e in entities if e["type"] == "IBAN"]
        self.assertEqual(ibans, ["KZ86 125K ZT50 0410 0100"])

    def test_fio_both_initial_orders(self):
        text = "Подписанты: Сыгаев А.А. и К.М. Иманалиев."
        entities = self.analyzer.analyze(text)
        fios = [e["value"] for e in entities if e["type"] == "FIO"]
        self.assertIn("Сыгаев А.А.", fios)
        self.assertIn("К.М. Иманалиев", fios)

    def test_kazakh_roles_iin_names_and_addresses(self):
        text = (
            "Тапсырыс беруші Еркин Бексұлтан Нурланұлы, ЖСН 950101350121, "
            "мекенжайы: Абай даңғылы, 10 үй, 5 пәтер."
        )
        entities = self.analyzer.analyze(text)
        fios = [e for e in entities if e["type"] == "FIO"]
        iins = [e for e in entities if e["type"] == "IIN"]
        addrs = [e for e in entities if e["type"] == "ADDRESS"]

        self.assertTrue(any("Еркин Бексұлтан Нурланұлы" in f["value"] for f in fios))
        self.assertEqual(fios[0]["context_role"], "Заказчик")
        self.assertEqual(len(iins), 1)
        self.assertTrue(any("Абай даңғылы" in a["value"] for a in addrs))

    def test_morphvocab_surname_lemmatization_and_initials(self):
        text = "Заказчик Иманалиев Касым Муратович передал акт Иманалиеву Касыму, подпись Иманалиев К.М."
        entities = self.analyzer.analyze(text)
        fios = [e for e in entities if e["type"] == "FIO"]
        self.assertGreaterEqual(len(fios), 3)
        surnames = {e.get("lemma_surname") for e in fios}
        self.assertEqual(surnames, {"иманалиев"})

    def test_bank_card_luhn_and_kz_car_plate(self):
        text = (
            "Оплата картой 4400 4301 1234 5670, неверный номер 4400 4301 1234 5679. "
            "Автомобиль 777 KZ 02 и 123 ABC 01, счет IBAN KZ86 125K ZT50 0410 0100."
        )
        entities = self.analyzer.analyze(text)
        cards = [e["value"] for e in entities if e["type"] == "CARD"]
        plates = [e["value"] for e in entities if e["type"] == "CAR_PLATE"]
        ibans = [e["value"] for e in entities if e["type"] == "IBAN"]

        self.assertEqual(cards, ["4400 4301 1234 5670"])
        self.assertEqual(plates, ["777 KZ 02", "123 ABC 01"])
        self.assertEqual(ibans, ["KZ86 125K ZT50 0410 0100"])

    def test_english_aifc_contract_detection(self):
        text = "Agreement between Client John Smith (Passport No. N9876543) and Contractor: Mr. Alexey Petrov."
        entities = self.analyzer.analyze(text)
        fios = [e for e in entities if e["type"] == "FIO"]
        docs = [e["value"] for e in entities if e["type"] == "DOC"]

        self.assertIn("N9876543", docs)
        fio_by_val = {e["value"]: e for e in fios}
        self.assertIn("John Smith", fio_by_val)
        self.assertEqual(fio_by_val["John Smith"]["context_role"], "Заказчик")
        self.assertIn("Alexey Petrov", fio_by_val)
        self.assertEqual(fio_by_val["Alexey Petrov"]["context_role"], "Исполнитель")

    def test_role_prefixed_org_misclassification_recovered_as_fio(self):
        text = "Оплата производится Заказчиком Иманалиеву Касыму по реквизитам."
        entities = self.analyzer.analyze(text)
        orgs = [e for e in entities if e["type"] == "ORGANIZATION"]
        fios = [e for e in entities if e["type"] == "FIO"]
        self.assertEqual(orgs, [])
        self.assertTrue(any("Иманалиеву Касыму" in e["value"] for e in fios))


if __name__ == "__main__":
    unittest.main()
