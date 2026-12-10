"""Local verification manifests may not become green by losing evidence."""
import unittest

from app.verification.evidence import (
    CheckCategory,
    VerificationEvidence,
    VerificationReport,
    build_verification_manifest,
)


def evidence(name, passed):
    return VerificationEvidence(
        check_name=name, category=CheckCategory.TEST,
        passed=passed, exit_code=0 if passed else 1,
    )


def report(rows, verdict=None):
    passed = sum(r.passed for r in rows)
    return VerificationReport(
        task_id="fixture", all_passed=passed == len(rows) if verdict is None else verdict,
        total_checks=len(rows), passed_checks=passed, failed_checks=len(rows) - passed,
        evidence=rows,
    )


class ManifestEvidenceCoverageTests(unittest.TestCase):
    def test_duplicate_labels_preserve_failed_and_passing_checks(self):
        rows = [evidence("unit", False), evidence("unit", True)]
        manifest = build_verification_manifest("fixture", report(rows))
        self.assertFalse(manifest.all_passed)
        self.assertEqual(manifest.overall_status, "PARTIAL_FAILURE")
        self.assertEqual(manifest.total_stages, 2)
        self.assertEqual(manifest.failed_stages, 1)
        self.assertFalse(manifest.stages["unit"].passed)
        self.assertTrue(manifest.stages["unit #2"].passed)

    def test_empty_report_can_never_issue_a_pass(self):
        manifest = build_verification_manifest("fixture", report([]))
        self.assertFalse(manifest.all_passed)
        self.assertEqual(manifest.overall_status, "FAILED")
        self.assertIn("No verification check evidence", manifest.failure_summary)

    def test_report_level_failure_cannot_be_overruled_by_green_stages(self):
        manifest = build_verification_manifest("fixture", report([evidence("unit", True)], False))
        self.assertFalse(manifest.all_passed)
        self.assertEqual(manifest.overall_status, "FAILED")
        self.assertIn("did not certify", manifest.failure_summary)

    def test_measured_unique_green_stages_still_pass(self):
        manifest = build_verification_manifest("fixture", report([evidence("unit", True)]))
        self.assertTrue(manifest.all_passed)
        self.assertEqual(manifest.overall_status, "PASSED")
        self.assertEqual(list(manifest.stages), ["unit"])
