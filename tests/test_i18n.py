import unittest

from backend.audit import build_audit_report
from backend.ml_core.legal_bases import LEGAL_BASES
from frontend.i18n import (
    LANGUAGES,
    LEGAL_BASES_I18N,
    RISK_LABELS,
    TRANSLATIONS,
    get_localized_legal,
    get_localized_risk,
    t,
)


class TestI18n(unittest.TestCase):
    def test_all_languages_have_identical_nonempty_keys(self):
        ru_keys = set(TRANSLATIONS["ru"].keys())
        for lang in LANGUAGES:
            self.assertEqual(set(TRANSLATIONS[lang].keys()), ru_keys)
            for key, val in TRANSLATIONS[lang].items():
                self.assertTrue(isinstance(val, str) and val.strip(), f"Empty key {key} in {lang}")

    def test_legal_bases_i18n_complete_and_uses_article_21(self):
        expected_types = set(LEGAL_BASES.keys())
        for lang in LANGUAGES:
            self.assertEqual(set(LEGAL_BASES_I18N[lang].keys()), expected_types)
            sidebar_md = TRANSLATIONS[lang]["sidebar_legal_md"]
            self.assertNotIn("ст. 18", sidebar_md)
            self.assertNotIn("18-баб", sidebar_md)
            self.assertNotIn("Art. 18", sidebar_md)
            self.assertIn("21", sidebar_md)

            for etype in expected_types:
                ground, rec = get_localized_legal(etype, lang)
                self.assertTrue(ground.strip())
                self.assertTrue(rec.strip())
                self.assertNotIn("ст. 18", ground)
                self.assertNotIn("18-баб", ground)
                self.assertNotIn("Art. 18", ground)

    def test_risk_labels_translated_across_all_languages(self):
        for lang in LANGUAGES:
            for risk_ru in RISK_LABELS["ru"]:
                translated = get_localized_risk(risk_ru, lang)
                self.assertTrue(translated.strip())
        self.assertEqual(get_localized_risk("Критичный", "kk"), "Сыни")
        self.assertEqual(get_localized_risk("Критичный", "en"), "Critical")

    def test_audit_report_localized(self):
        entities_ok = [{"value": "950101350121", "type": "IIN", "risk_level": "Критичный", "action": "mask"}]
        entities_bad = [{"value": "950101350121", "type": "IIN", "risk_level": "Критичный", "action": "keep"}]

        for lang in LANGUAGES:
            rep_ok = build_audit_report("doc.docx", entities_ok, operator_name="Tester", lang=lang)
            self.assertTrue(rep_ok["summary"]["compliant"])
            self.assertEqual(rep_ok["summary"]["lang"], lang)
            self.assertIn("Tester", rep_ok["markdown"])

            rep_bad = build_audit_report("doc.docx", entities_bad, operator_name="Tester", lang=lang)
            self.assertFalse(rep_bad["summary"]["compliant"])

        self.assertIn("НАЗАР АУДАРЫҢЫЗ", build_audit_report("d.txt", entities_bad, lang="kk")["markdown"])
        self.assertIn("WARNING!", build_audit_report("d.txt", entities_bad, lang="en")["markdown"])

    def test_helper_t_formatting(self):
        self.assertIn("5", t("kk", "upload_success", count=5))
        self.assertIn("5", t("en", "upload_success", count=5))


if __name__ == "__main__":
    unittest.main()
