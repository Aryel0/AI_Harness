import unittest

from src.logging.logger import log


class LoggerTests(unittest.TestCase):
    def test_log_entry_contains_execution_context(self):
        with self.assertLogs(level="INFO") as captured:
            entry = log(
                "INFO",
                "session-1",
                "task-1",
                "run-1",
                "Started",
            )

        self.assertEqual(entry.session_id, "session-1")
        self.assertEqual(entry.task_id, "task-1")
        self.assertEqual(entry.run_id, "run-1")
        self.assertIn("Session: session-1", captured.output[0])
