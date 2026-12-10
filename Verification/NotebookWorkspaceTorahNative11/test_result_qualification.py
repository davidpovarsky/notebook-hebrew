"""Synthetic result-gate tests only; no native or xcresult-format acceptance."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).parent
spec = importlib.util.spec_from_file_location('workspace11_handoff', ROOT / 'run_workspace11.py')
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
METHODS = json.loads((ROOT / 'EXPECTED-WORKSPACE11.json').read_text())['methods']


def record():
    summary = {'passedTests': 11, 'failedTests': 0, 'skippedTests': 0, 'totalTestCount': 11}
    tree = {'testNodes': [{'nodeType': 'Unit Test Bundle', 'children': [
        {'nodeType': 'Test Case', 'nodeIdentifier': runner.TEST_CLASS + '/' + method + '()',
         'result': 'Passed', 'children': [{'nodeType': 'Test Case Run', 'result': 'Passed'}]}
        for method in METHODS]}]}
    text = '\n'.join(
        "Test Case '-[%s.%s %s]' %s." % (runner.TEST_TARGET, runner.TEST_CLASS, method, state)
        for method in METHODS for state in ['started', 'passed'])
    return summary, tree, text


class ResultQualificationTests(unittest.TestCase):
    def test_declared_cases_once_with_nested_runs_qualify(self):
        value = runner.qualify_xcresult(*record(), METHODS)
        self.assertEqual(value['exactCaseCount'], 11)
        self.assertTrue(value['startedExactlyOnce'] and value['passedExactlyOnce'])

    def test_zero_cases_never_qualify(self):
        summary, tree, text = record()
        summary.update(passedTests=0, totalTestCount=0)
        with self.assertRaises(AssertionError):
            runner.qualify_xcresult(summary, {'testNodes': []}, '', METHODS)

    def test_duplicate_case_cannot_replace_missing_case(self):
        summary, tree, text = record()
        tree['testNodes'][0]['children'][-1] = copy.deepcopy(tree['testNodes'][0]['children'][0])
        with self.assertRaises(AssertionError):
            runner.qualify_xcresult(summary, tree, text, METHODS)

    def test_extra_or_retried_log_case_is_rejected(self):
        summary, tree, text = record()
        extra = "\nTest Case '-[%s.%s %s]' passed." % (runner.TEST_TARGET, runner.TEST_CLASS, METHODS[0])
        with self.assertRaises(AssertionError):
            runner.qualify_xcresult(summary, tree, text + extra, METHODS)

    def test_skipped_case_is_rejected(self):
        summary, tree, text = record()
        summary.update(passedTests=10, skippedTests=1)
        with self.assertRaises(AssertionError):
            runner.qualify_xcresult(summary, tree, text, METHODS)

    def test_case_failure_cannot_borrow_successful_summary(self):
        summary, tree, text = record()
        tree['testNodes'][0]['children'][0]['result'] = 'Failed'
        with self.assertRaises(AssertionError):
            runner.qualify_xcresult(summary, tree, text, METHODS)

    def test_missing_start_or_foreign_module_is_rejected(self):
        summary, tree, text = record()
        with self.assertRaises(AssertionError):
            runner.qualify_xcresult(summary, tree, text.split('\n', 1)[1], METHODS)
        with self.assertRaises(AssertionError):
            runner.qualify_xcresult(summary, tree, text.replace(runner.TEST_TARGET, 'ForeignTarget'), METHODS)

    def test_unfamiliar_schema_requires_readback(self):
        summary, tree, text = record()
        with self.assertRaises(AssertionError):
            runner.qualify_xcresult(summary, {'testResults': tree['testNodes']}, text, METHODS)


if __name__ == '__main__':
    unittest.main()
