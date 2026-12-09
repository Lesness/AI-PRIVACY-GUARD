import os
import unittest

from PIL import Image

from backend.audit import build_audit_report
from backend.ml_core.analyzer import PrivacyAnalyzer
from backend.ml_core.legal_bases import LEGAL_BASES
from frontend.app import render_highlighted_html
from frontend.i18n import (
    DEMO_CONTRACTS,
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
            self.assertNotIn("114", sidebar_md)
            self.assertIn("144", sidebar_md)

            for etype in expected_types:
                ground, rec = get_localized_legal(etype, lang)
                self.assertTrue(ground.strip())
                self.assertTrue(rec.strip())
                self.assertNotIn("ст. 18", ground)
                self.assertNotIn("18-баб", ground)
                self.assertNotIn("Art. 18", ground)
                self.assertNotIn("114", ground)

            fio_ground, _ = get_localized_legal("FIO", lang)
            self.assertIn("144", fio_ground)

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

    def test_demo_contracts_detect_expected_entities(self):
        analyzer = PrivacyAnalyzer()
        for lang in LANGUAGES:
            self.assertIn(lang, DEMO_CONTRACTS)
            entities = analyzer.analyze(DEMO_CONTRACTS[lang])
            types = {e["type"] for e in entities}
            self.assertTrue({"IIN", "BIN", "FIO", "CARD", "CAR_PLATE", "IBAN"}.issubset(types), f"Missing types in {lang}: {types}")

    def test_render_highlighted_html_escapes_xss_and_marks_entities(self):
        raw = "<script>alert(1)</script> ИИН 950101350121"
        entities = [
            {
                "value": "950101350121",
                "type": "IIN",
                "start": raw.index("950101350121"),
                "end": len(raw),
                "risk_level": "Критичный",
                "action": "mask",
            }
        ]
        rendered = render_highlighted_html(raw, entities, "ru")
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertIn("<mark ", rendered)
        self.assertIn("950101350121", rendered)

    def test_tutorial_screenshots_exist_and_valid(self):
        assets_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "frontend", "assets", "tutorial")
        )
        for name in ("step1_upload.png", "step2_pdl.png", "step3_masked.png", "step4_unmask.png"):
            path = os.path.join(assets_dir, name)
            self.assertTrue(os.path.isfile(path), f"Missing tutorial screenshot: {path}")
            with Image.open(path) as img:
                self.assertGreater(img.width, 800)
                self.assertGreater(img.height, 400)


if __name__ == "__main__":
    unittest.main()
