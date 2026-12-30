"""Disallow green builds with no exercised Django tests."""
from django.test.runner import DiscoverRunner


class RequiredRunner(DiscoverRunner):
    def run_suite(self, suite, **kwargs):
        if suite.countTestCases() == 0:
            raise RuntimeError("No tests discovered")
        result = super().run_suite(suite, **kwargs)
        if result.testsRun == len(result.skipped):
            raise RuntimeError("No tests executed")
        return result
