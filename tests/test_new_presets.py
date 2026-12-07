import subprocess
import unittest

from test_launcher import launcher


class QwenPresets(unittest.TestCase):
    def test_single_file_preflight_matches_provisioning(self):
        for key, gpu in (("qwen4-35b", "G4"), ("qwen4-35b-abliterated", "G4"), ("qwen38-27b-hauhaucs", "L4")):
            with self.subTest(key=key):
                model = launcher.BY_KEY[key]
                self.assertEqual(model.gpu, gpu)
                self.assertFalse(model.needs_hf_token)
                (repo, revision, (filename,)), = launcher.weight_targets(model)
                self.assertRegex(revision, r"^[a-f0-9]{40}$")
                script = launcher.remote_script(model, None, None)
                self.assertIn(f"{repo} {revision} {filename}", script)
                self.assertIn(launcher.LLAMA_REV, script)
                self.assertIn('--model "$model_path"', script)
                self.assertIn("-c 8192 ", script)
                self.assertIn("-c 4096 ", launcher.remote_script(model, 4096, None))
                subprocess.run(["bash", "-n"], input=script, text=True, check=True)
