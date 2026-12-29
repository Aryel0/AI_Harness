import unittest

from src.core.lifecycle import Lifecycle, LifecycleState
from src.errors import LifecycleError


class LifecycleTests(unittest.TestCase):
    def test_valid_transition_updates_state(self):
        lifecycle = Lifecycle()

        lifecycle.transition(LifecycleState.RUNNING)

        self.assertEqual(lifecycle.state, LifecycleState.RUNNING)

    def test_invalid_transition_preserves_state(self):
        lifecycle = Lifecycle()

        with self.assertRaises(LifecycleError):
            lifecycle.transition(LifecycleState.STOPPED)

        self.assertEqual(lifecycle.state, LifecycleState.INIT)

    def test_non_enum_transition_is_rejected(self):
        lifecycle = Lifecycle()

        with self.assertRaises(LifecycleError):
            lifecycle.transition("RUNNING")

        self.assertEqual(lifecycle.state, LifecycleState.INIT)
