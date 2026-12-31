"""Disallow green builds with no exercised Django tests."""
from django.test.runner import DiscoverRunner


class RequiredRunner(DiscoverRunner):
    def load_tests_for_label(self, label, discover_kwargs):
        cases = super().load_tests_for_label(label, discover_kwargs)
        if not cases:
            raise RuntimeError("Empty required test label: " + label)
        return cases

    def run_suite(self, suite, **kwargs):
        if suite.countTestCases() == 0:
            raise RuntimeError("No tests discovered")
        result = super().run_suite(suite, **kwargs)
        if result.testsRun == len(result.skipped):
            raise RuntimeError("No tests executed")
        return result
