"""Exercise the foreground capacity queue using an isolated fake Colab account."""
import subprocess
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import test_launcher


class CapacityQueue(unittest.TestCase):
    setUp = test_launcher.Lifecycle.setUp
    enter_patch = test_launcher.Lifecycle.enter_patch
    launcher = test_launcher.launcher

    def launch(self, wait=3):
        return self.launcher.main(["up", "glm-flash-uncensored", "--yes", "--wait-minutes", str(wait),
                             "--port", str(self.port)])

    def simulate(self, replies, after_sleep=None, jitter=1.0):
        original = self.launcher.run
        self.elapsed = 0
        self.attempts = []

        def run(command, **kwargs):
            if command[1] == "new":
                self.attempts.append((self.elapsed, command[-1]))
                outcome = next(replies)
                if callable(outcome):
                    outcome = outcome()
                if isinstance(outcome, BaseException):
                    raise outcome
                if outcome:
                    return subprocess.CompletedProcess(command, 1, stdout="", stderr=outcome)
            return original(command, **kwargs)

        def sleep(seconds):
            self.elapsed += seconds
            if after_sleep:
                after_sleep()

        self.enter_patch(patch.object(self.launcher, "run", run))
        # Fixed jitter factor keeps the recorded retry times exact.
        self.enter_patch(patch.object(self.launcher.random, "uniform", lambda low, high: jitter))
        clock = SimpleNamespace(monotonic=lambda: self.elapsed, sleep=sleep, time=self.launcher.time.time)
        self.enter_patch(patch.object(self.launcher, "time", clock))

    refusal = "Insufficient GPU capacity"

    def test_retries_requested_gpu_after_confirmed_cleanup(self):
        self.simulate(iter([self.refusal, "The selected GPU type is not available.", None]),
                      lambda: self.assertIsNone(self.launcher.read_lease()))
        self.assertEqual(self.launch(), 0)
        self.assertEqual(self.attempts, [(0, "G4"), (30, "G4"), (90, "G4")])
        self.assertEqual(self.launcher.read_lease()["endpoint"], "unique-ep")
        self.launcher.main(["down"])

    def test_one_minute_expires_without_extra_attempt(self):
        self.simulate(iter([self.refusal, self.refusal]))
        with self.assertRaisesRegex(RuntimeError, "expired"):
            self.launch(1)
        self.assertEqual(self.elapsed, 60)
        self.assertEqual(len(self.attempts), 2)
        self.assertIsNone(self.launcher.read_lease())

    def test_service_unavailable_then_mixed_refusal_can_recover(self):
        self.simulate(iter(["503 Service Unavailable", "[colab] Allocation refused (precondition failed).", None]))
        self.assertEqual(self.launch(), 0)
        self.assertEqual(len(self.attempts), 3)
        self.launcher.main(["down"])

    def test_hard_quota_is_terminal_even_if_capacity_is_mentioned(self):
        self.simulate(iter(["403 backend rejected accelerator"]))
        with self.assertRaisesRegex(RuntimeError, "allocation failed"):
            self.launch()
        self.assertEqual(len(self.attempts), 1)

    def test_rate_limit_waits_longer_before_knocking_again(self):
        self.simulate(iter(["429 Too Many Requests", None]))
        self.assertEqual(self.launch(5), 0)
        # A rate limit must burn at least the dedicated backoff instead of the 30s default.
        self.assertGreaterEqual(self.attempts[1][0], 180)
        self.launcher.main(["down"])

    def test_rate_limit_is_terminal_without_a_wait_window(self):
        self.simulate(iter(["429 Too Many Requests"]))
        with self.assertRaisesRegex(RuntimeError, "rate limit"):
            self.launch(wait=0)
        self.assertEqual(len(self.attempts), 1)

    def test_backoff_carries_jitter(self):
        self.simulate(iter([self.refusal, None]), jitter=1.2)
        self.assertEqual(self.launch(), 0)
        self.assertEqual(self.attempts[1][0], 36)
        self.launcher.main(["down"])

    def test_change_in_inventory_while_waiting_stops_queue(self):
        self.simulate(iter(["503 Service Unavailable"]),
                      lambda: self.inventory.write_text("[different] other-ep | Hardware: L4 | Shape: STANDARD"))
        with self.assertRaisesRegex(RuntimeError, "inventory changed"):
            self.launch()
        self.assertEqual(len(self.attempts), 1)
        self.assertTrue(self.inventory.exists())

    def test_hidden_assignment_in_malformed_listing_preserves_recovery_record(self):
        def refuse():
            self.inventory.write_text("[other] old | Hardware: L4 | Shape: STANDARD\nnew endpoint with unknown format")
            return "503 Service Unavailable"
        self.simulate(iter([refuse]))
        with self.assertRaisesRegex(RuntimeError, "shutdown unconfirmed"):
            self.launch()
        self.assertEqual(len(self.attempts), 1)
        self.assertIsNotNone(self.launcher.read_lease())
        self.assertNotIn("stop -s", self.events.read_text())

    def test_new_assignment_during_refusal_is_preserved_and_ends_queue(self):
        def refuse():
            self.inventory.write_text("[unrelated] other | Hardware: L4 | Shape: STANDARD")
            return "503 Service Unavailable"
        self.simulate(iter([refuse]))
        with self.assertRaisesRegex(RuntimeError, "inventory is unclear"):
            self.launch()
        self.assertEqual(len(self.attempts), 1)
        self.assertTrue(self.inventory.exists())
        self.assertNotIn("stop -s", self.events.read_text())

    def test_unnamed_assignment_blocks_retry(self):
        self.inventory.write_text("[?] other-ep | Hardware: G4 | Shape: STANDARD")
        self.simulate(iter(["503 Service Unavailable"]))
        with self.assertRaisesRegex(RuntimeError, "unclear"):
            self.launch()
        self.assertEqual(len(self.attempts), 1)
        self.assertTrue(self.inventory.exists())

    def test_timeout_is_terminal(self):
        self.simulate(iter([subprocess.TimeoutExpired("new", 90)]))
        with self.assertRaises(subprocess.TimeoutExpired):
            self.launch()
        self.assertEqual(len(self.attempts), 1)

    def test_overlapping_launcher_is_rejected_and_down_cancels_wait(self):
        def cancel():
            with self.assertRaisesRegex(RuntimeError, "Another launch"):
                self.launch(0)
            with self.assertRaisesRegex(RuntimeError, "differs"):
                self.launcher.main(["down", "--session", "another"])
            self.launcher.main(["down", "--session", "glm53"])

        self.simulate(iter([self.refusal]), cancel)
        with self.assertRaisesRegex(RuntimeError, "cancelled"):
            self.launch()
        self.assertEqual(len(self.attempts), 1)
        self.assertIsNone(self.launcher.read_lease())
        with self.launcher.foreground_launch("new"):
            pass

    def test_interrupt_releases_foreground_lock(self):
        def interrupt():
            raise KeyboardInterrupt

        self.simulate(iter([self.refusal]), interrupt)
        with self.assertRaises(KeyboardInterrupt):
            self.launch()
        self.assertIsNone(self.launcher.read_lease())
        with self.launcher.foreground_launch("new"):
            pass
