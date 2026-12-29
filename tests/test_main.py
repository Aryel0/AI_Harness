import unittest
import os
import re
import subprocess
import sys
from pathlib import Path
from uuid import UUID


class MainTests(unittest.TestCase):
    def test_application_starts_with_config_and_run_id(self):
        environment = os.environ.copy()
        environment["APP_NAME"] = "Test Harness"
        environment["OPENAI_API_KEY"] = "test-key"
        project_root = Path(__file__).resolve().parents[1]

        result = subprocess.run(
            [sys.executable, "-m", "src.main"],
            cwd=project_root,
            env=environment,
            capture_output=True,
            text=True,
            timeout=15,
        )
        output = result.stdout + result.stderr

        self.assertEqual(result.returncode, 0, output)
        self.assertIn("Agent Harness initialized", output)
        self.assertIn("'app_name': 'Test Harness'", output)

        run_id = re.search(r"\[Run: ([0-9a-f-]{36})\]", output)
        self.assertIsNotNone(run_id, output)
        UUID(run_id.group(1))
