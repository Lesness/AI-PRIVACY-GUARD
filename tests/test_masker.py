import unittest

from backend.ml_core.analyzer import PrivacyAnalyzer
from backend.ml_core.masker import PrivacyMasker


class TestPrivacyMasker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.analyzer = PrivacyAnalyzer()
        cls.masker = PrivacyMasker()

    def test_contextual_masking_and_declension_linking(self):
        text = (
            "Заказчик Иманалиев Касым Муратович (ИИН 950101350121) заключил договор. "
            "Оплата направляется Иманалиеву Касыму, представитель Иманалиев К.М."
        )
        entities = self.analyzer.analyze(text)
        masked, mapping = self.masker.mask_text_with_mapping(text, entities)

        self.assertNotIn("Иманалиев", masked)
        self.assertNotIn("950101350121", masked)
        self.assertEqual(masked.count("[Заказчик_1]"), 3)
        self.assertIn("[ИИН_1]", masked)
        self.assertEqual(mapping.get("[Заказчик_1]"), "Иманалиев Касым Муратович")

        # Проверяем обратное демаскирование
        restored = self.masker.unmask_text(
            "В соответствии с договором [Заказчик_1] (ИИН [ИИН_1]) исполнил обязательства.",
            mapping,
        )
        self.assertIn("Иманалиев Касым Муратович", restored)
        self.assertIn("950101350121", restored)

    def test_distinct_people_with_same_surname_not_merged(self):
        text = "Иванов А.А. и Иванов Б.Б. подписали акт."
        entities = self.analyzer.analyze(text)
        masked, mapping = self.masker.mask_text_with_mapping(text, entities)

        self.assertIn("[ФИО_1]", masked)
        self.assertIn("[ФИО_2]", masked)
        self.assertNotEqual(mapping["[ФИО_1]"], mapping["[ФИО_2]"])

    def test_location_russian_label_when_masked(self):
        text = "Город Алматы указан в шапке."
        entities = [
            {
                "value": "Алматы",
                "type": "LOCATION",
                "start": text.index("Алматы"),
                "end": text.index("Алматы") + len("Алматы"),
                "action": "mask",
            }
        ]
        masked, _ = self.masker.mask_text_with_mapping(text, entities)
        self.assertIn("[Локация_1]", masked)

    def test_unmask_handles_prefix_tags_safely(self):
        mapping = {f"[ФИО_{i}]": f"Персона_{i}" for i in range(1, 12)}
        res = self.masker.unmask_text("Стороны: [ФИО_1] и [ФИО_10] и [ФИО_11].", mapping)
        self.assertEqual(res, "Стороны: Персона_1 и Персона_10 и Персона_11.")

    def test_card_and_car_plate_russian_labels(self):
        text = "Карта 4400 4301 1234 5670, авто 777 KZ 02."
        entities = self.analyzer.analyze(text)
        masked, mapping = self.masker.mask_text_with_mapping(text, entities)
        self.assertIn("[Карта_1]", masked)
        self.assertIn("[Госномер_1]", masked)
        self.assertEqual(mapping["[Карта_1]"], "4400 4301 1234 5670")
        self.assertEqual(mapping["[Госномер_1]"], "777 KZ 02")


if __name__ == "__main__":
    unittest.main()
