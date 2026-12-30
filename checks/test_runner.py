from io import StringIO
from unittest import TestCase, TestSuite, FunctionTestCase
from unittest.mock import patch

from server.runner import RequiredRunner


class DiscoveryTests(TestCase):
    def test_empty_is_a_failure(self):
        with self.assertRaisesRegex(RuntimeError, "No tests discovered"):
            RequiredRunner().run_suite(TestSuite())

    def test_failure_propagates(self):
        def regression():
            self.fail("synthetic regression")

        with patch("sys.stderr", StringIO()):
            runner = RequiredRunner()
            result = runner.run_suite(TestSuite([FunctionTestCase(regression)]))
        self.assertEqual(len(result.failures), 1)
        self.assertNotEqual(runner.suite_result(None, result), 0)
