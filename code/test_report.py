"""Regression tests for evidence gates in the final report."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

import report


class ReportEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "reports").mkdir()
        (self.root / "cvat_export").mkdir()
        self.source = self.root / "cvat_export" / "teamA_c07_prelabel.xml"
        self.fixed = self.root / "cvat_export" / "teamA_c07_prelabel_fixed.xml"
        self.source.write_text(self._xml("source"), encoding="utf-8")
        self.fixed.write_text(self._xml("fixed"), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def _xml(track_id):
        return (
            '<?xml version="1.0"?><annotations><version>1.1</version><meta><task>'
            '<size>1</size><original_size><width>1280</width><height>720</height></original_size>'
            '</task></meta><track id="1" label="lane"><polyline frame="0" points="1,1;2,2" '
            'outside="0" occluded="0" /></track></annotations>'
        ).replace('id="1"', f'id="{track_id}"')

    def _write_acceptance_report(self, status="PROVISIONAL", with_human=False):
        source_hash = hashlib.sha256(self.source.read_bytes()).hexdigest()
        fixed_hash = hashlib.sha256(self.fixed.read_bytes()).hexdigest()
        text = (
            f"Acceptance status: {status}\n"
            "- Model: YOLO11s + YOLOv8s-OIV7 + YOLOP\n"
            "- File pre-label: `teamA_c07_prelabel.xml` · file đã sửa: `teamA_c07_prelabel_fixed.xml`\n"
            f"- SHA-256 pre-label: `{source_hash}`\n- SHA-256 fixed: `{fixed_hash}`\n"
            "- Số track pre-label xét: 1\n"
            "| Giữ (accept) | 1 | 100% |\n| Sửa (edit) | 0 | 0% |\n"
            "| Xoá (delete) | 0 | 0% |\n| Bỏ sót (missed, người vẽ thêm) | 0 | - |\n"
            "| ID switch trước khi sửa | 0 | - |\n"
        )
        if with_human:
            text += "Human review: COMPLETE\nReviewed by: Reviewer A\nReview date: 2026-12-04\n"
        (self.root / "reports" / "prelabel_c07.md").write_text(text, encoding="utf-8")

    def test_status_report_alone_is_not_acceptance(self):
        (self.root / "reports" / "prelabel_c07.md").write_text(
            "Status: candidate improved, pending human review", encoding="utf-8"
        )
        status, _ = report.prelabel_acceptance_evidence(self.root)
        self.assertEqual(status, "none")

    def test_missing_fixed_xml_is_not_acceptance(self):
        self.fixed.unlink()
        (self.root / "reports" / "prelabel_c07.md").write_text(
            "Acceptance status: PROVISIONAL", encoding="utf-8"
        )
        status, _ = report.prelabel_acceptance_evidence(self.root)
        self.assertEqual(status, "none")

    def test_automated_comparison_is_provisional(self):
        self._write_acceptance_report()
        status, _ = report.prelabel_acceptance_evidence(self.root)
        self.assertEqual(status, "provisional")

    def test_official_acceptance_requires_human_attestation(self):
        self._write_acceptance_report(status="OFFICIAL", with_human=True)
        status, _ = report.prelabel_acceptance_evidence(self.root)
        self.assertEqual(status, "official")

    def test_stale_hash_cannot_support_acceptance(self):
        self.fixed.write_text(self._xml("changed"), encoding="utf-8")
        self._write_acceptance_report()
        self.fixed.write_text(self._xml("newer"), encoding="utf-8")
        status, _ = report.prelabel_acceptance_evidence(self.root)
        self.assertEqual(status, "none")

    def test_inconsistent_acceptance_counts_cannot_support_acceptance(self):
        self._write_acceptance_report()
        path = self.root / "reports" / "prelabel_c07.md"
        text = path.read_text(encoding="utf-8").replace("| Sửa (edit) | 0 |", "| Sửa (edit) | 1 |")
        path.write_text(text, encoding="utf-8")
        status, _ = report.prelabel_acceptance_evidence(self.root)
        self.assertEqual(status, "none")

    def test_qc_rows_need_human_provenance_and_complete_fields(self):
        incomplete = [{"sample_id": "QC-001", "clip": "c02", "frame": "1", "track_id": "1",
                       "label": "lane", "error_code": "", "severity": "ok", "note": "", "checked_by": ""}]
        valid, reason = report.qc_rows_complete(incomplete)
        self.assertFalse(valid)
        self.assertIn("note", reason)
        complete = dict(incomplete[0], error_code="OK", note="Reviewed against original frame", checked_by="Reviewer A")
        self.assertTrue(report.qc_rows_complete([complete])[0])

    def test_placeholder_gold_and_memo_are_not_complete(self):
        (self.root / "reports" / "gold_compare.md").write_text("F1 trung bình so với team-gold: <điền tay>", encoding="utf-8")
        self.assertIsNone(report._gold_evidence(self.root, "teamA"))
        self.assertFalse(report._complete_memo("Nhóm: …\nMẫu kiểm: …\nĐồng thuận …\nQuyết định: …\nRủi ro còn lại: …"))

    def test_header_only_iaa_csv_is_not_a_metric_result(self):
        (self.root / "reports").mkdir(exist_ok=True)
        (self.root / "reports" / "iaa_v0.csv").write_text(
            "tag,clip,metric,key,value\n", encoding="utf-8"
        )
        from unittest.mock import patch
        with patch.object(report, "ROOT", self.root):
            self.assertIsNone(report.iaa("v0"))

    def test_edge_case_and_change_request_counts_require_evidence(self):
        edge = {"case_id": "B-T1", "clip": "c02", "frame": "11",
                "description": "Crosswalk partly occluded", "resolution": "Coach review pending"}
        self.assertEqual(report.reviewed_edge_cases([edge, {"case_id": "placeholder"}]), [edge])
        request = {"cr_id": "CR-01", "team": "teamA", "proposer": "Reviewer A",
                   "evidence": "c02 frame 11", "current_rule": "", "problem": "", 
                   "proposed_rule": "", "impact": "", "status": "draft"}
        self.assertEqual(report.submitted_change_requests([request]), [])
        complete = dict(request, current_rule="rule v0", problem="ambiguous occlusion",
                        proposed_rule="defer occluded extent", impact="consistent review")
        self.assertEqual(report.submitted_change_requests([complete]), [complete])


if __name__ == "__main__":
    unittest.main()
