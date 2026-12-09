import io
import unittest

import docx

from backend.ml_core.analyzer import PrivacyAnalyzer
from backend.ml_core.masker import PrivacyMasker
from backend.parsers.docx_parser import extract_text_from_docx, mask_docx_bytes


class TestDocxParser(unittest.TestCase):
    def _build_sample_docx(self) -> bytes:
        doc = docx.Document()
        doc.sections[0].header.paragraphs[0].text = "Конфиденциальный договор Иванова А.А."
        doc.add_paragraph("Заказчик: Иманалиев Касым Муратович.")

        table = doc.add_table(rows=2, cols=2)
        table.cell(0, 0).text = "Реквизиты"
        table.cell(0, 1).text = "Значение"
        table.cell(1, 0).text = "ИИН"
        table.cell(1, 1).text = "950101350121"

        buf = io.BytesIO()
        doc.save(buf)
        return buf.getvalue()

    def test_extract_paragraphs_tables_and_headers(self):
        raw = self._build_sample_docx()
        extracted = extract_text_from_docx(raw)

        self.assertIn("Иванова А.А.", extracted)
        self.assertIn("Иманалиев Касым Муратович", extracted)
        self.assertIn("950101350121", extracted)

    def test_mask_docx_preserves_tables_and_masks_values(self):
        raw = self._build_sample_docx()
        text = extract_text_from_docx(raw)
        analyzer = PrivacyAnalyzer()
        masker = PrivacyMasker()

        entities = analyzer.analyze(text)
        value_to_tag, _ = masker.compute_mappings(entities)
        masked_bytes = mask_docx_bytes(raw, entities, value_to_tag)

        re_extracted = extract_text_from_docx(masked_bytes)
        self.assertNotIn("950101350121", re_extracted)
        self.assertNotIn("Иманалиев Касым Муратович", re_extracted)
        self.assertIn("[ИИН_1]", re_extracted)


if __name__ == "__main__":
    unittest.main()
