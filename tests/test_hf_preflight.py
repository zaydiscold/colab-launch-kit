import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from test_launcher import ROOT, launcher


class HuggingFacePreflight(unittest.TestCase):
    def setUp(self):
        self.model = launcher.BY_KEY["qwen38-27b"]
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(launcher, "STATE", Path(directory) / "state"))
        self.open = self.enterContext(patch("urllib.request.build_opener")).return_value.open

    def metadata(self, **updates):
        record = {"id": self.model.hf_repo, "sha": self.model.extra.get("revision"), "siblings": [{"rfilename": self.model.extra.get("file", "")}]}
        return io.BytesIO(json.dumps({**record, **updates}).encode())

    def test_checks_selected_gguf_with_head(self):
        self.open.side_effect = [self.metadata(), io.BytesIO()]
        launcher.hf_preflight(self.model, None)
        requests = [call.args[0] for call in self.open.call_args_list]
        self.assertEqual([r.get_method() for r in requests], ["GET", "HEAD"])
        self.assertTrue(requests[1].full_url.endswith("/" + self.model.extra["revision"] + "/" + self.model.extra["file"]))

    def test_moved_repository_and_missing_file(self):
        for record, message in [(self.metadata(id="new/owner"), "new/owner"),
                                (self.metadata(siblings=[]), self.model.extra["file"])]:
            with self.subTest(message=message), self.assertRaisesRegex(RuntimeError, message):
                self.open.return_value = record
                launcher.hf_preflight(self.model, None)

    def test_http_and_connection_errors(self):
        for status in (401, 403, 404, 429, 503):
            with self.subTest(status=status), self.assertRaisesRegex(RuntimeError, str(status)):
                body = io.BytesIO()
                self.open.side_effect = urllib.error.HTTPError("url", status, "", {}, body)
                launcher.hf_preflight(self.model, None)
            self.assertTrue(body.closed)
        self.open.side_effect = TimeoutError()
        with self.assertRaisesRegex(RuntimeError, "connectivity"):
            launcher.hf_preflight(self.model, None)

    def test_flagship_checks_pins_shards_and_drafter_before_allocation(self):
        self.model = launcher.BY_KEY["glm-flash-uncensored"]
        script = (ROOT / "scripts/provision-glm.sh").read_text()
        for pin in (launcher.GLM_BASE_REV, launcher.GLM_DRAFT_REV, launcher.GLM_DRAFT_FILE, launcher.GLM_DRAFT_REPO):
            self.assertIn(pin, script)
        files = launcher.weight_targets(self.model)[0][2]
        self.assertIn("model-00013-of-00013.safetensors", files)
        self.assertIn("quantization_config.json", files)
        base = self.metadata(sha=launcher.GLM_BASE_REV, siblings=[{"rfilename": f} for f in files])
        draft = self.metadata(id=launcher.GLM_DRAFT_REPO, sha=launcher.GLM_DRAFT_REV, siblings=[])
        self.open.side_effect = [base, io.BytesIO(), draft]
        with patch.object(launcher, "run") as run, self.assertRaisesRegex(RuntimeError, launcher.GLM_DRAFT_FILE):
            launcher.main(["up", self.model.key, "--yes"])
        run.assert_not_called()
        self.open.side_effect = [self.metadata(sha="a" * 40)]
        with self.assertRaisesRegex(RuntimeError, "revision mismatch"):
            launcher.hf_preflight(self.model, None)
        self.open.side_effect = [self.metadata(sha=launcher.GLM_BASE_REV, siblings=[])]
        with self.assertRaisesRegex(RuntimeError, "00013-of-00013"):
            launcher.hf_preflight(self.model, None)

    def test_maya_manifest_covers_catalog_and_groups_by_revision(self):
        for model in launcher.MODELS:
            if model.runner not in ("maya", "maya-dir"):
                continue
            targets = launcher.weight_targets(model)
            self.assertEqual(len(targets), len({(r, rev) for r, rev, _ in targets}))
            self.assertEqual(model.hf_repo, targets[0][0])
            self.assertIn(launcher.MAYA_CATALOG_REV, launcher.remote_script(model, None, None))

    def test_inkling_reads_three_revisions_but_probes_access_once(self):
        model = launcher.BY_KEY["inkling2-mini"]
        responses = []
        for index, (repo, revision, files) in enumerate(launcher.weight_targets(model)):
            responses.append(self.metadata(id=repo, sha=revision, siblings=[{"rfilename": f} for f in files]))
            if index == 0:
                responses.append(io.BytesIO())
        self.open.side_effect = responses
        launcher.hf_preflight(model, None)
        self.assertEqual([call.args[0].get_method() for call in self.open.call_args_list], ["GET", "HEAD", "GET", "GET"])

    def test_derisked_requires_vision_from_second_repository(self):
        model = launcher.BY_KEY["glm-flash-derisked"]
        base, vision = launcher.weight_targets(model)
        self.open.side_effect = [self.metadata(id=base[0], siblings=[{"rfilename": f} for f in base[2]]),
                                 io.BytesIO(), self.metadata(id=vision[0], siblings=[])]
        with self.assertRaisesRegex(RuntimeError, "vision/mmproj"):
            launcher.hf_preflight(model, None)
        self.assertTrue(all("Maya-L/" not in call.args[0].full_url for call in self.open.call_args_list))

    def test_redirect_preserves_head_and_keeps_bearer_at_origin(self):
        request = launcher.urllib.request.Request("https://huggingface.co/example", method="HEAD")
        request.add_unredirected_header("Authorization", "Bearer fixture")
        redirect = launcher.HFRedirect().redirect_request(request, None, 302, "", {}, "https://cdn.example/file")
        self.assertEqual(redirect.get_method(), "HEAD")
        self.assertFalse(redirect.has_header("Authorization"))


class ProvisioningIdentity(unittest.TestCase):
    def test_spark_download_matches_all_preflight_files_at_the_same_revision(self):
        model = launcher.BY_KEY["glm-flash-spark"]
        (repo, revision, filenames), = launcher.weight_targets(model)
        self.assertRegex(revision, r"^[a-f0-9]{40}$")
        script = launcher.remote_script(model, None, None)
        self.assertIn(f"d({repo!r}, revision={revision!r}, allow_patterns={filenames!r}", script)
        self.assertIn(f"--model-dir /content/models/{model.key}-{revision}", script)

    def test_expected_api_identity_for_every_weight_preset(self):
        for model in launcher.MODELS:
            if model.runner == "comfy":
                continue
            if model.runner in ("maya", "maya-dir"):
                expected = launcher.MAYA_API_IDS[model.key]
            elif model.runner == "sero-exl3":
                expected = "qwen4-35b-a3b"
            elif model.runner == "superalesha":
                expected = "glm-5.3-flash-uncensored-2.51bpw"
            else:
                expected = model.key
            with self.subTest(model=model.key):
                for entry, failure in [({"id": "unrelated"}, "Expected model"),
                                       ({"id": expected, "status": {"value": "unloaded"}}, "unloaded"),
                                       ({"id": expected}, None)]:
                    listing = io.BytesIO(json.dumps({"data": [entry]}).encode())
                    with patch("urllib.request.urlopen", return_value=listing):
                        lease = {"model": model.key, "port": 18000}
                        if failure:
                            with self.assertRaisesRegex(RuntimeError, failure):
                                launcher.check_api(lease)
                        else:
                            launcher.check_api(lease)

    def test_comfy_rejects_unrelated_service(self):
        for body, valid in [(b'{"status":"ok"}', False), (b'{"system":{"comfyui_version":"1.0"}}', True)]:
            with patch("urllib.request.urlopen", return_value=io.BytesIO(body)) as mock:
                if valid:
                    launcher.check_api({"model": "comfy", "port": 18000})
                else:
                    with self.assertRaisesRegex(RuntimeError, "ComfyUI"):
                        launcher.check_api({"model": "comfy", "port": 18000})
                self.assertTrue(mock.call_args.args[0].endswith("/system_stats"))
