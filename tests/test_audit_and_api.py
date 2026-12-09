import asyncio
import io
import os
import tempfile
import unittest

from starlette.datastructures import UploadFile

from backend.audit import append_audit_log, build_audit_report, get_recent_audit_logs
from backend.main import (
    MaskRequest,
    TextAnalyzeRequest,
    UnmaskRequest,
    analyze_raw_text,
    health_check,
    mask_document,
    unmask_document,
    upload_document,
)


class TestAuditAndAPI(unittest.TestCase):
    def test_audit_report_reflects_unmasked_critical(self):
        entities = [
            {"value": "950101350121", "type": "IIN", "risk_level": "Критичный", "action": "keep"},
            {"value": "Иванов А.А.", "type": "FIO", "risk_level": "Высокий", "action": "mask"},
        ]
        rep = build_audit_report("contract.docx", entities, operator_name="Бексұлтан")
        self.assertFalse(rep["summary"]["compliant"])
        self.assertIn("ВНИМАНИЕ!", rep["markdown"])
        self.assertEqual(rep["summary"]["operator"], "Бексұлтан")

    def test_audit_report_compliant_and_jsonl_log(self):
        entities = [
            {"value": "950101350121", "type": "IIN", "risk_level": "Критичный", "action": "mask"},
        ]
        rep = build_audit_report("safe.docx", entities)
        self.assertTrue(rep["summary"]["compliant"])

        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "audit.jsonl")
            append_audit_log(rep["summary"], log_path=log_file)
            logs = get_recent_audit_logs(limit=5, log_path=log_file)
            self.assertEqual(len(logs), 1)
            self.assertEqual(logs[0]["doc_name"], "safe.docx")
            # Убеждаемся, что исходное значение ПД не попало в журнал
            with open(log_file, "r", encoding="utf-8") as f:
                self.assertNotIn("950101350121", f.read())

    def test_api_endpoints_roundtrip(self):
        health = health_check()
        self.assertEqual(health["status"], "healthy")

        res_an = analyze_raw_text(
            TextAnalyzeRequest(text="Заказчик Иманалиев К.М., ИИН 950101350121.")
        )
        entities = res_an["entities"]
        self.assertGreaterEqual(len(entities), 2)

        res_mask = mask_document(
            MaskRequest(text="Заказчик Иманалиев К.М., ИИН 950101350121.", entities=entities)
        )
        self.assertIn("[Заказчик_1]", res_mask["masked_text"])
        self.assertIn("[ИИН_1]", res_mask["masked_text"])

        res_unmask = unmask_document(
            UnmaskRequest(text=res_mask["masked_text"], mapping=res_mask["mapping"])
        )
        self.assertIn("950101350121", res_unmask["unmasked_text"])
        self.assertIn("Иманалиев К.М.", res_unmask["unmasked_text"])

    def test_upload_endpoint_txt(self):
        raw = "Водитель Сыгаев А.А., телефон +7 777 123 45 67.".encode("utf-8")
        upload = UploadFile(filename="test.txt", file=io.BytesIO(raw))
        res = asyncio.run(upload_document(upload))
        self.assertEqual(res["filename"], "test.txt")
        self.assertTrue(any(e["type"] == "PHONE" for e in res["entities"]))


if __name__ == "__main__":
    unittest.main()
