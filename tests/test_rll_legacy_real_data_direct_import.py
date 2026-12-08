"""Direct-script import regression for the legacy materialization route."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class LegacyRealDataDirectImportTests(unittest.TestCase):
    def test_legacy_fetcher_is_importable_in_isolated_script_context(self):
        """Regression for START_MANUAL_HERE.yml and direct pipeline callers."""
        script = ROOT / "validacao_real" / "fetch_real_data.py"
        code = (
            "import importlib.util, pathlib, sys; "
            "p = pathlib.Path(sys.argv[1]); "
            "s = importlib.util.spec_from_file_location('legacy_fetcher', p); "
            "m = importlib.util.module_from_spec(s); "
            "s.loader.exec_module(m); "
            "assert m.ROOT == p.resolve().parents[1]; "
            "assert 'does not validate RLL' in m.CLAIM_BOUNDARY"
        )
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        env["RLL_LEGACY_NETWORK_PROBE"] = "0"
        result = subprocess.run(
            [sys.executable, "-I", "-c", code, str(script)],
            cwd=ROOT / "validacao_real",
            env=env, capture_output=True, text=True,
            timeout=25, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


    def test_materializer_direct_isolated_dry_run(self):
        env = dict(os.environ)
        env.pop("PYTHONPATH", None)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            script = root / "scripts" / "materialize_real_data.py"
            shutil.copy2(ROOT / "scripts" / script.name, script)
            shutil.copytree(ROOT / "rx", root / "rx",
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            registry = root / "data" / "real_sources" / "real_data_registry.json"
            registry.parent.mkdir(parents=True)
            local = "data/real/fixture.txt"
            registry.write_text(json.dumps({"datasets": [{
                "id": "pantheon_plus_shoes",
                "candidate_remote_files": [{"local_path": local, "urls": [
                    "https://raw.githubusercontent.com/PantheonPlusSH0ES/DataRelease/fixture.txt"]}]
            }]}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-I", str(script), "--dataset",
                 "pantheon_plus_shoes", "--dry-run"],
                cwd=root / "scripts", env=env, capture_output=True, text=True,
                timeout=25, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertTrue(report["dry_run"])
            self.assertFalse(report["network_materialization_authorized"])
            self.assertFalse(report["claim_allowed"])
            self.assertEqual(len(report["results"]), 1)
            self.assertIsNone(report["results"][0]["ok"])
            self.assertFalse(report["results"][0]["materialized"])
            self.assertFalse((root / local).exists())
            self.assertEqual(json.loads((registry.parent / "real_data_manifest.json").read_text()), report)


if __name__ == "__main__":
    unittest.main()
