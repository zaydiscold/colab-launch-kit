"""Offline tests: no Colab session is ever created, no compute units are spent."""
import importlib.machinery
import importlib.util
import io
import tempfile
from unittest.mock import patch
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
loader = importlib.machinery.SourceFileLoader("launcher", str(ROOT / "colab-lodge"))
spec = importlib.util.spec_from_loader("launcher", loader)
launcher = importlib.util.module_from_spec(spec)
sys.modules["launcher"] = launcher  # dataclasses look the module up while the file runs
loader.exec_module(launcher)


class Math(unittest.TestCase):
    def test_g4_hours_per_plan(self):
        self.assertAlmostEqual(launcher.hours(200, "G4"), 19.9, places=1)
        self.assertAlmostEqual(launcher.hours(1000, "G4"), 99.5, places=1)
        self.assertAlmostEqual(launcher.hours(2000, "G4"), 199.0, places=1)

    def test_session_cost(self):
        self.assertAlmostEqual(launcher.cost(60, "G4"), 10.05)
        self.assertAlmostEqual(launcher.cost(30, "G4"), 5.025)

    def test_g4_disk_estimates_include_required_deepseek_tables(self):
        rejected = {m.key for m in launcher.MODELS if m.gpu == "G4" and not launcher.fits_g4(m)[0]}
        self.assertEqual(rejected, {"deepseek-v41", "deepseek-v41-abliterated"})

    def test_gated_presets_require_a_token(self):
        gated = {m.key for m in launcher.MODELS if m.needs_hf_token}
        self.assertEqual(gated, {"deepseek-v41-abliterated", "qwen38-27b-uncensored"})

    def test_known_misfits_are_rejected(self):
        too_big = launcher.Model("x", "dealignai DeepSeek 2.9bpw", "748B", "frontier", "G4", 387, 387, True, "maya")
        self.assertFalse(launcher.fits_g4(too_big)[0])
        full_glm = launcher.Model("y", "Infatoshi GLM-5.3 3.0bpw", "744B", "frontier", "G4", 272.6, 272.6, True, "maya")
        self.assertFalse(launcher.fits_g4(full_glm)[0])

    def test_keys_unique(self):
        self.assertEqual(len(launcher.BY_KEY), len(launcher.MODELS))


class Scripts(unittest.TestCase):
    def test_every_vm_script_is_valid_bash(self):
        for m in launcher.MODELS:
            script = launcher.remote_script(m, 65536, None)
            r = subprocess.run(["bash", "-n"], input=script, text=True, capture_output=True)
            self.assertEqual(r.returncode, 0, f"{m.key}: {r.stderr}")

    def test_maya_script_downloads_without_asking(self):
        s = launcher.remote_script(launcher.BY_KEY["glm-flash-m"], None, None)
        for flag in ("--setup", "--model glm-maya-m", "--download-model", "--yes", "--port 8090"):
            self.assertIn(flag, s)

    def test_hf_token_only_when_given(self):
        m = launcher.BY_KEY["deepseek-v41-abliterated"]
        self.assertNotIn("HF_TOKEN", launcher.remote_script(m, None, None))
        self.assertIn("export HF_TOKEN=", launcher.remote_script(m, None, "hf_x"))


class Cli(unittest.TestCase):
    def run_cli(self, *argv):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = launcher.main(list(argv))
        return code, buf.getvalue()

    def test_models_and_hours_print(self):
        self.assertEqual(self.run_cli("models", "-v")[0], 0)
        code, out = self.run_cli("hours")
        self.assertEqual(code, 0)
        self.assertIn("20h", out)

    def test_dry_run_spends_nothing(self):
        with patch.object(launcher, "COLAB", "/nonexistent/colab"):
            code, out = self.run_cli("up", "glm-flash-m", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("0 units spent", out)


class Lifecycle(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        with launcher.socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            self.port = sock.getsockname()[1]
        self.state = self.root / "state"
        self.events = self.root / "events"
        self.inventory = self.root / "inventory"
        fake = self.root / "colab"
        fake.write_text("""#!/usr/bin/env python3
import os, sys
from pathlib import Path
args = sys.argv[1:]
root = Path(__file__).parent
inventory = root / "inventory"
with (root / "events").open("a") as f:
    print(*args, file=f)
if args[0] == "version":
    print("Version: " + ((root / "version").read_text() if (root / "version").exists() else "0.8.1"))
elif args[0] == "whoami":
    print("Email: " + ((root / "account").read_text() if (root / "account").exists() else "test@example.org"))
elif args[0] == "sessions":
    print(inventory.read_text() if inventory.exists() else "[colab] No active sessions found on server.")
elif args[0] == "new":
    hw = args[4] if len(args) > 4 else "CPU"
    if (root / f"noent-{hw}").exists():
        print(f"[colab] Backend rejected accelerator '{hw}'. You may not have quota or entitlement for this accelerator on your account.", file=sys.stderr)
        sys.exit(1)
    if (root / "busy").exists() or (root / f"busy-{hw}").exists():
        print("Service Unavailable", file=sys.stderr)
        sys.exit(1)
    inventory.write_text(f"[{args[2]}] unique-ep | Hardware: {hw} | Shape: STANDARD")
elif args[0] == "ssh":
    (root / "script").write_text(sys.stdin.read())
    sys.exit(int((root / "ssh-exit").read_text()) if (root / "ssh-exit").exists() else 0)
elif args[0] == "stop" and not (root / "stop-fails").exists():
    inventory.unlink(missing_ok=True)
""")
        fake.chmod(0o700)
        for name, value in [("STATE", self.state), ("COLAB", str(fake))]:
            self.enter_patch(patch.object(launcher, name, value))
        self.real_check = launcher.check_api
        for name in ("hf_preflight", "ensure_key", "start_timer", "open_tunnel", "check_api", "verify_tunnel_closed"):
            self.enter_patch(patch.object(launcher, name))
        self.enter_patch(patch("sys.stdout", new_callable=io.StringIO))

    def enter_patch(self, target):
        self.addCleanup(target.stop)
        return target.start()

    def start(self, *args):
        return launcher.main(["up", "glm-flash-uncensored", "--yes", "--port", str(self.port), *args])

    def test_update_notice_before_empty_or_active_inventory(self):
        banner = ("[colab] A new version of Colab CLI is available: 0.8.1 (current: 0.8.0)\n"
                  "[colab] Run 'colab update' to update.\n"
                  '[colab] To silence this check, set "enable_update_check": false in ~/.config/colab-cli/settings.json\n\n')
        for body, expected in (("[colab] No active sessions found on server.", {}),
                               ("[demo] e1 | Hardware: T4 | Shape: STANDARD | Variant: GPU", {"e1": ("demo", "T4")})):
            self.inventory.write_text(banner + body)
            self.assertEqual(launcher.assignments(), expected)
        self.inventory.write_text(banner + "[colab] No active sessions found on server.\ntruncated row")
        with self.assertRaises(RuntimeError):
            launcher.assignments()

    def test_launch_uses_named_gpu_and_pinned_payload_then_confirms_stop(self):
        self.assertEqual(self.start("--session", "test-run", "--context", "262144", "--port", str(self.port)), 0)
        lease = launcher.read_lease()
        self.assertEqual((lease["session"], lease["port"], lease["endpoint"]), ("test-run", self.port, "unique-ep"))
        payload = (self.root / "script").read_text()
        self.assertIn("262144 0.95 2.51", payload)
        self.assertIn("d6eb7f518c1a183f09bc677c1864b5a888625e27", payload)
        self.assertIn("--branch v1.1.74", payload)
        self.assertIn("--port 8090", payload)
        self.assertIn("new -s test-run --gpu G4", self.events.read_text())
        self.assertEqual(launcher.main(["down"]), 0)
        self.assertFalse(self.inventory.exists())
        self.assertIsNone(launcher.read_lease())

    def test_old_cli_stops_before_allocation(self):
        (self.root / "version").write_text("0.8.0")
        with self.assertRaisesRegex(RuntimeError, "0.8.1"):
            launcher.main(["smoke", "--port", str(self.port)])
        self.assertNotIn("new -s", self.events.read_text())
        self.assertIsNone(launcher.read_lease())

    def test_existing_listener_blocks_smoke_before_allocation(self):
        with launcher.socket.socket() as listener:
            listener.setsockopt(launcher.socket.SOL_SOCKET, launcher.socket.SO_REUSEADDR, 1)
            listener.bind(("127.0.0.1", self.port))
            listener.listen(1)
            with self.assertRaises(OSError):
                launcher.main(["smoke", "--port", str(self.port)])
        self.assertNotIn("new -s", self.events.read_text())

    def test_smoke_rejects_health_from_a_different_session(self):
        lease = {"model": launcher.SMOKE, "session": "expected", "port": 18100}
        response = io.BytesIO(b'{"session":"different"}')
        response.status = 200
        with patch.object(launcher.urllib.request, "urlopen", return_value=response):
            with self.assertRaisesRegex(RuntimeError, "Unexpected connection-test response"):
                self.real_check(lease)

    def test_smoke_starts_cpu_reconnects_and_stops(self):
        self.assertEqual(launcher.main(["smoke", "--port", str(self.port)]), 0)
        events = self.events.read_text()
        self.assertRegex(events, r"new -s smoke-[0-9a-f]+\n")
        self.assertIn("stop -s smoke-", events)
        self.assertEqual(launcher.open_tunnel.call_count, 2)
        self.assertEqual(launcher.check_api.call_count, 2)
        self.assertEqual(launcher.verify_tunnel_closed.call_count, 2)
        self.assertIsNone(launcher.read_lease())

    def test_smoke_reconnect_error_releases_assignment(self):
        launcher.check_api.side_effect = [None, RuntimeError("Unexpected connection-test response.")]
        with self.assertRaisesRegex(RuntimeError, "Unexpected connection-test"):
            launcher.main(["smoke", "--port", str(self.port)])
        self.assertFalse(self.inventory.exists())
        self.assertIsNone(launcher.read_lease())

    def test_failed_stop_keeps_timer_and_recovery_record(self):
        self.start()
        (self.root / "stop-fails").touch()
        with self.assertRaisesRegex(RuntimeError, "still lists"):
            launcher.main(["down"])
        self.assertTrue(launcher.read_lease()["deadline"])
        (self.root / "stop-fails").unlink()
        launcher.main(["down"])
        self.assertIsNone(launcher.read_lease())

    def test_failed_setup_releases_gpu(self):
        (self.root / "ssh-exit").write_text("42")
        with self.assertRaisesRegex(RuntimeError, "Server setup"):
            self.start()
        self.assertIn("stop -s glm53", self.events.read_text())
        self.assertFalse(self.inventory.exists())
        self.assertIsNone(launcher.read_lease())

    def test_different_existing_session_is_preserved(self):
        self.inventory.write_text("[glm53] other-ep | Hardware: L4 | Shape: STANDARD")
        with self.assertRaisesRegex(RuntimeError, "already exists"):
            self.start()
        self.assertNotIn("stop", self.events.read_text())
        self.assertNotIn("new", self.events.read_text())

    def test_busy_does_not_leave_an_allocator_or_timer_record(self):
        (self.root / "busy").touch()
        with self.assertRaisesRegex(RuntimeError, "allocation failed: Colab service temporarily unavailable"):
            self.start()
        self.assertEqual(self.events.read_text().count("new -s"), 1)
        self.assertNotIn("ssh", self.events.read_text())
        self.assertIsNone(launcher.read_lease())

    def test_fallback_takes_the_first_free_gpu_and_asks_a100_for_high_ram(self):
        (self.root / "busy-G4").touch()
        self.assertEqual(self.start("--fallback", "A100,H100"), 0)
        events = self.events.read_text()
        self.assertIn("new -s glm53 --gpu G4", events)
        self.assertIn("new -s glm53 --gpu A100 --high-mem", events)
        self.assertNotIn("--gpu H100", events)
        self.assertEqual(launcher.read_lease()["endpoint"], "unique-ep")
        self.assertEqual(launcher.main(["down"]), 0)

    def test_gpu_outside_the_plan_is_skipped_not_fatal(self):
        for hw in ("G4", "A100"):
            (self.root / f"busy-{hw}").touch()
        (self.root / "noent-H100").touch()
        with self.assertRaisesRegex(RuntimeError, "Capacity wait expired"):
            self.start("--fallback", "A100,H100")
        events = self.events.read_text()
        self.assertEqual(events.count("--gpu H100"), 1)
        self.assertNotIn("ssh", events)
        self.assertIsNone(launcher.read_lease())

    def test_only_gpu_outside_the_plan_is_a_clear_hard_stop(self):
        (self.root / "noent-G4").touch()
        with self.assertRaisesRegex(RuntimeError, "Backend rejected accelerator"):
            self.start()
        self.assertIsNone(launcher.read_lease())

    def test_unknown_fallback_gpu_is_rejected_before_any_request(self):
        with self.assertRaises(SystemExit):
            self.start("--fallback", "TPU9")
        self.assertFalse(self.events.exists())

    def test_old_timer_cannot_stop_new_run_and_deadline_stops_only_owned_vm(self):
        self.start()
        lease = launcher.read_lease()
        launcher.expire("previous-generation")
        self.assertTrue(self.inventory.exists())
        lease["deadline"] = 1
        launcher.save_lease(lease)
        launcher.expire(lease["generation"])
        self.assertFalse(self.inventory.exists())
        self.assertIsNone(launcher.read_lease())

    def test_expired_name_reused_by_someone_else_is_left_alone(self):
        self.start()
        self.inventory.write_text("[glm53] different-ep | Hardware: G4 | Shape: STANDARD")
        launcher.main(["down"])
        self.assertTrue(self.inventory.exists())
        self.assertNotIn("stop -s", self.events.read_text())

    def test_switching_accounts_cannot_report_a_successful_shutdown(self):
        self.start()
        (self.root / "account").write_text("second@example.org")
        with self.assertRaisesRegex(RuntimeError, "Switch back"):
            launcher.main(["down"])
        self.assertTrue(self.inventory.exists())
        self.assertIsNotNone(launcher.read_lease())

    def test_bad_readiness_releases_gpu(self):
        launcher.check_api.side_effect = RuntimeError("wrong endpoint")
        with self.assertRaisesRegex(RuntimeError, "wrong endpoint"):
            self.start()
        self.assertFalse(self.inventory.exists())

    def test_malformed_discovery_rolls_back_rental(self):
        launcher.check_api.side_effect = self.real_check
        with patch.object(launcher.urllib.request, "urlopen", return_value=io.BytesIO(b'{"data":[{}]}')):
            with self.assertRaisesRegex(RuntimeError, "Invalid model list"):
                self.start()
        self.assertFalse(self.inventory.exists())

    def test_down_retires_a_dead_legacy_timer(self):
        self.state.mkdir()
        (self.state / "autostop").write_text("999999 1650000000 old-session")
        launcher.main(["down"])
        self.assertFalse((self.state / "autostop").exists())
        self.assertEqual(self.start(), 0)

    def test_flash_dry_run_has_no_io_or_lease(self):
        self.assertEqual(self.start("--dry-run"), 0)
        self.assertFalse(self.events.exists())
        self.assertFalse(self.state.exists())

    def test_extend_updates_deadline_rotates_generation_and_can_disable(self):
        self.assertEqual(self.start("--minutes", "30"), 0)
        before = launcher.read_lease()
        self.assertEqual(launcher.main(["extend", "45"]), 0)
        after = launcher.read_lease()
        self.assertNotEqual(after["generation"], before["generation"])
        self.assertGreaterEqual(after["deadline"] - before["deadline"], 45 * 60 - 5)
        self.assertEqual(launcher.start_timer.call_count, 2)
        self.assertEqual(launcher.main(["extend", "0", "--set"]), 0)
        disabled = launcher.read_lease()
        self.assertEqual(disabled["deadline"], 0)
        self.assertEqual(launcher.start_timer.call_count, 2)
        self.assertEqual(launcher.main(["down"]), 0)
        with self.assertRaisesRegex(RuntimeError, "No active kit session"):
            launcher.main(["extend", "15"])

    def test_log_supports_lines_and_follow(self):
        self.assertEqual(self.start(), 0)
        seen = []
        original_run = launcher.run

        def spy_run(cmd, **kw):
            if "tail" in cmd:
                seen.append((cmd, kw))
                return launcher.subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")
            return original_run(cmd, **kw)

        with patch.object(launcher, "run", spy_run):
            self.assertEqual(launcher.main(["log", "-n", "100", "-f"]), 0)
            self.assertEqual(launcher.main(["log", "-n", "25"]), 0)
        self.assertEqual(seen[0][0][-5:], ["tail", "-n", "100", "-f", "/content/maya-server.log"])
        self.assertNotIn("timeout", seen[0][1])
        self.assertEqual(seen[1][0][-4:], ["tail", "-n", "25", "/content/maya-server.log"])
        self.assertEqual(seen[1][1].get("timeout"), 90)
        self.assertEqual(launcher.main(["down"]), 0)

    def test_chat_discovers_model_and_prints_reply_and_speed(self):
        self.assertEqual(self.start(), 0)
        models_resp = io.BytesIO(b'{"data":[{"id":"glm-5.3-flash-uncensored-2.51bpw"}]}')
        chat_resp = io.BytesIO(b'{"choices":[{"message":{"content":"56"}}],"usage":{"completion_tokens":12}}')
        err = io.StringIO()
        with patch.object(launcher.urllib.request, "urlopen", side_effect=[models_resp, chat_resp]), \
             patch("sys.stderr", err):
            self.assertEqual(launcher.main(["chat", "what", "is", "7*8?"]), 0)
        self.assertIn("56", launcher.sys.stdout.getvalue())
        self.assertIn("glm-5.3-flash-uncensored-2.51bpw", err.getvalue())
        self.assertIn("tok/s", err.getvalue())
        self.assertEqual(launcher.main(["down"]), 0)

    def test_status_reports_pending_queue_and_gpu_flag(self):
        with launcher.foreground_launch("queued-glm"):
            self.assertEqual(launcher.main(["status"]), 0)
        self.assertIn("Waiting for capacity: session queued-glm", launcher.sys.stdout.getvalue())
        self.assertEqual(self.start(), 0)
        self.assertEqual(launcher.main(["status", "--gpu"]), 0)
        self.assertIn("ssh -s glm53", self.events.read_text())
        self.assertEqual(launcher.main(["down"]), 0)

    def test_notify_and_keep_awake_hooks(self):
        with patch.object(launcher, "send_notification") as notify, \
             patch.object(launcher, "keep_awake", wraps=launcher.keep_awake) as awake:
            self.assertEqual(self.start("--notify", "--keep-awake"), 0)
        awake.assert_called_once_with(True)
        notify.assert_called_once()
        self.assertTrue(notify.call_args.args[2])
        self.assertEqual(launcher.main(["down"]), 0)


if __name__ == "__main__":
    unittest.main()
