import unittest

from src.errors import (
    ConfigurationError,
    HarnessError,
    LifecycleError,
    ModelError,
    PolicyError,
    ToolError,
)


class ErrorHierarchyTests(unittest.TestCase):
    def test_domain_errors_directly_inherit_from_harness_error(self):
        for error_type in (
            ConfigurationError,
            ModelError,
            ToolError,
            PolicyError,
            LifecycleError,
        ):
            with self.subTest(error_type=error_type.__name__):
                self.assertEqual(error_type.__bases__, (HarnessError,))
