"""Acceptance checks for the illustrative shop's RULE-002."""
import unittest

from pickup import can_cancel


class PickupTests(unittest.TestCase):
    def test_before_packing(self):
        self.assertTrue(can_cancel("placed"))

    def test_packing_is_the_cutoff(self):
        self.assertFalse(can_cancel("packing"))

    def test_later_states(self):
        for state in ("ready", "collected", "cancelled"):
            with self.subTest(state=state):
                self.assertFalse(can_cancel(state))
