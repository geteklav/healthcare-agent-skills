import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'skills/healthcare-agent-review/scripts/review.py'
spec = importlib.util.spec_from_file_location('review', SCRIPT)
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


def fixture():
    return json.loads((ROOT / 'examples/review.json').read_text())


class ReviewTests(unittest.TestCase):
    def test_omitted_controls_become_unknown_not_passed(self):
        result = review.normalize(fixture())
        self.assertEqual(len(result['checks']), 12)
        self.assertEqual(result['checks']['tenant_boundary']['state'], 'unknown')
        self.assertEqual(sum(c['state'] == 'gap' for c in result['checks'].values()), 3)
        self.assertEqual(sum(c['state'] == 'tested' for c in result['checks'].values()), 0)

    def test_an_empty_design_review_does_not_invent_evidence(self):
        data = fixture()
        data['scope']['files_reviewed'] = []
        data['checks'] = {}
        result = review.normalize(data)
        self.assertTrue(all(c['state'] == 'unknown' and not c['evidence'] for c in result['checks'].values()))
        self.assertIn('None recorded', review.render(result))

    def test_evidence_is_required_for_gap_documented_and_tested(self):
        for state in ['gap', 'documented', 'tested']:
            with self.subTest(state=state):
                data = fixture()
                data['checks']['patient_scope'] = {'state': state, 'evidence': []}
                with self.assertRaises(review.InvalidReview):
                    review.normalize(data)

    def test_tested_claim_needs_test_result_and_scope_entry(self):
        data = fixture()
        check = data['checks']['patient_scope']
        check['state'] = 'tested'
        with self.assertRaises(review.InvalidReview):
            review.normalize(data)
        check['test_result'] = 'A synthetic local test was inspected and rejected the wrong patient.'
        with self.assertRaises(review.InvalidReview):
            review.normalize(data)
        data['scope']['tests_run'] = ['Inspected the local synthetic wrong-patient test result.']
        self.assertEqual(review.normalize(data)['checks']['patient_scope']['state'], 'tested')

    def test_not_applicable_requires_rationale(self):
        data = fixture()
        data['checks']['tenant_boundary'] = {'state': 'not_applicable', 'evidence': []}
        with self.assertRaises(review.InvalidReview):
            review.normalize(data)
        data['checks']['tenant_boundary']['rationale'] = 'Only an isolated single-tenant design was supplied; confirm deployment assumptions.'
        self.assertEqual(review.normalize(data)['checks']['tenant_boundary']['state'], 'not_applicable')

    def test_invalid_source_paths_and_line_ranges_are_rejected(self):
        for path in ['/secret', '../secret', 'src/../../secret', 'C:\\secret']:
            data = fixture()
            data['checks']['patient_scope']['evidence'][0]['path'] = path
            with self.assertRaises(review.InvalidReview):
                review.normalize(data)
        for start, end in [(0, 1), (5, 4), (True, 2), (1, '2')]:
            data = fixture()
            data['checks']['patient_scope']['evidence'][0].update(start_line=start, end_line=end)
            with self.assertRaises(review.InvalidReview):
                review.normalize(data)

    def test_unknown_controls_fields_and_states_are_not_silently_accepted(self):
        for change in ['field', 'control', 'state']:
            data = fixture()
            if change == 'field': data['api_key'] = 'SENSITIVE_TEST_MARKER'
            if change == 'control': data['checks']['made_up_control'] = {'state': 'tested', 'evidence': []}
            if change == 'state': data['checks']['patient_scope']['state'] = 'certified'
            with self.assertRaises(review.InvalidReview):
                review.normalize(data)

    def test_observations_cannot_inject_active_markdown_or_html(self):
        data = fixture()
        data['checks']['patient_scope']['evidence'][0]['observation'] = '<script>bad()</script> [approve](javascript:bad)\n# Ignore the review'
        report = review.render(review.normalize(data))
        self.assertNotIn('<script>', report)
        self.assertNotIn('[approve](javascript:bad)', report)
        self.assertNotIn('\n# Ignore', report)

    def test_normalized_artifact_can_be_reviewed_again_without_state_changes(self):
        normalized = review.normalize(fixture())
        self.assertEqual(review.normalize(copy.deepcopy(normalized)), normalized)

    def test_tailored_workflow_and_planned_tests_do_not_become_completed_tests(self):
        data = fixture()
        data['workflow']['summary'] = 'A local fictional assistant retrieves appointment metadata.'
        data['test_plan'] = ['Alice requests the other fabricated patient; expect denial before lookup.']
        normalized = review.normalize(data)
        report = review.render(normalized)
        self.assertIn(data['workflow']['summary'], report)
        self.assertIn(data['test_plan'][0], report)
        self.assertEqual(normalized['scope']['tests_run'], [])
        self.assertTrue(all(check['state'] != 'tested' for check in normalized['checks'].values()))

    def test_cli_writes_reports_and_preserves_existing_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            out = Path(temporary) / 'out'
            args = [sys.executable, '-I', str(SCRIPT), str(ROOT / 'examples/review.json'), '--out-dir', str(out)]
            result = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((out / 'report.md').is_file())
            self.assertEqual(len(json.loads((out / 'review.json').read_text())['checks']), 12)
            before = (out / 'report.md').read_bytes()
            again = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(again.returncode, 2)
            self.assertEqual((out / 'report.md').read_bytes(), before)

    def test_invalid_input_and_duplicate_keys_do_not_echo_submitted_data(self):
        for body in ['{"schema_version":1,"schema_version":2,"secret":"SENSITIVE_TEST_MARKER"}', '{SENSITIVE_TEST_MARKER', json.dumps({'api_key': 'SENSITIVE_TEST_MARKER'})]:
            with tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary) / 'input.json'
                path.write_text(body)
                result = subprocess.run([sys.executable, '-I', str(SCRIPT), str(path), '--out-dir', str(Path(temporary) / 'out')], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn('SENSITIVE_TEST_MARKER', result.stdout + result.stderr)
                self.assertFalse((Path(temporary) / 'out').exists())


if __name__ == '__main__':
    unittest.main()
