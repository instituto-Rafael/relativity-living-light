import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.validate_rll_credential_authority import (
    CLIMATE_SECRET,
    DEFAULT_POLICY,
    GITHUB_ASSURANCE_WORKFLOW,
    GITHUB_SECRET,
    audit,
    main,
    _payload,
)


ROOT = Path(__file__).resolve().parents[1]


class CredentialAuthorityTests(unittest.TestCase):
    def test_current_repository_contract_is_static_pass(self):
        findings, payload = audit(ROOT, DEFAULT_POLICY)
        errors = [item for item in findings if item.severity == "ERROR"]
        self.assertEqual([], errors)
        self.assertEqual("PASS", payload["decision"])
        self.assertEqual([GITHUB_SECRET, CLIMATE_SECRET], payload["canonical_repository_secrets"])
        self.assertFalse(payload["claim_allowed"])
        self.assertEqual(
            ["provenance", "context", "evidence", "contradiction", "uncertainty", "reproduction", "rollback"],
            payload["guards"],
        )
        self.assertEqual(["GIT"], payload["agent_secret_surface"]["repository"])
        self.assertEqual(["CLIMATE", "PATGITHUB"], payload["agent_secret_surface"]["organization"])
        self.assertFalse(payload["secret_value_observed"])

    def _repo(self, workflow: str, path: str = ".github/workflows/test.yml") -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / ".github/workflows").mkdir(parents=True)
        (root / "data/governance").mkdir(parents=True)
        policy = json.loads((ROOT / DEFAULT_POLICY).read_text(encoding="utf-8"))
        (root / DEFAULT_POLICY).write_text(
            json.dumps(policy, indent=2) + "\n", encoding="utf-8"
        )
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(workflow, encoding="utf-8")
        return root

    def test_legacy_github_pat_name_is_forbidden_in_actions(self):
        root = self._repo("""name: x
'on':
  workflow_dispatch:
permissions:
  contents: read
jobs:
  x:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    steps:
      - run: echo ok
        env:
          TOKEN: ${{ secrets.RLL_GITHUB_PAT }}
""")
        findings, _ = audit(root)
        self.assertIn("GITHUB_PAT_IN_ACTIONS_FORBIDDEN", {item.code for item in findings})

    def test_gitpat_is_forbidden_outside_reviewed_assurance_workflow(self):
        root = self._repo("""name: x
'on':
  workflow_dispatch:
permissions:
  contents: read
jobs:
  x:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    env:
      GITPAT: ${{ secrets.GITPAT }}
    steps:
      - run: echo safe
""")
        findings, _ = audit(root)
        self.assertIn("GITPAT_OUTSIDE_ASSURANCE_WORKFLOW", {item.code for item in findings})

    def test_reviewed_gitpat_assurance_shape_is_allowed(self):
        root = self._repo("""name: x
'on':
  workflow_dispatch:
permissions:
  contents: read
jobs:
  x:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    env:
      GITPAT: ${{ secrets.GITPAT }}
    steps:
      - run: python tools/read_only_probe.py
""", GITHUB_ASSURANCE_WORKFLOW)
        findings, _ = audit(root)
        codes = {item.code for item in findings}
        self.assertNotIn("GITPAT_OUTSIDE_ASSURANCE_WORKFLOW", codes)
        self.assertNotIn("GITPAT_NON_MANUAL", codes)

    def test_climate_trial_requires_manual_job_guard(self):
        root = self._repo("""name: x
'on':
  push:
permissions:
  contents: read
jobs:
  x:
    runs-on: ubuntu-latest
    env:
      CLIMA: ${{ secrets.CLIMA }}
    steps:
      - run: echo safe
""")
        findings, _ = audit(root)
        self.assertIn("CLIMATE_TRIAL_NON_MANUAL", {item.code for item in findings})

    def test_destructive_operation_is_rejected_with_trial_secret(self):
        root = self._repo("""name: x
'on':
  workflow_dispatch:
permissions:
  contents: read
jobs:
  x:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    env:
      CLIMA: ${{ secrets.CLIMA }}
    steps:
      - run: curl -X DELETE https://example.invalid/resource
""")
        findings, _ = audit(root)
        self.assertIn("DESTRUCTIVE_OPERATION_WITH_SECRET", {item.code for item in findings})

    def test_cross_credential_same_workflow_is_rejected(self):
        root = self._repo("""name: x
'on':
  workflow_dispatch:
permissions:
  contents: read
jobs:
  x:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    env:
      GITPAT: ${{ secrets.GITPAT }}
      CLIMATE: ${{ secrets.CLIMA }}
    steps:
      - run: echo safe
""", GITHUB_ASSURANCE_WORKFLOW)
        findings, _ = audit(root)
        self.assertIn("CROSS_CREDENTIAL_SAME_WORKFLOW", {item.code for item in findings})

    def _bracket_credential_workflow(self, ref: str) -> str:
        """Construct an Actions credential expression without using a real value."""
        return """name: x
'on': [push, workflow_dispatch]
jobs:
  x:
    if: true
    runs-on: ubuntu-latest
    env:
      TOKEN: SECRET_REF
    steps:
      - run: echo safe
""".replace("SECRET_REF", "$" + "{{ " + ref + " }}")

    def test_bracketed_gitpat_cannot_bypass_allowed_workflow(self):
        for ref in ("secrets['GITPAT']", 'secrets["GITPAT"]', "secrets [ 'GITPAT' ]"):
            with self.subTest(ref=ref):
                root = self._repo(self._bracket_credential_workflow(ref))
                findings, _ = audit(root)
                self.assertIn("GITPAT_OUTSIDE_ASSURANCE_WORKFLOW", {item.code for item in findings})

    def test_bracketed_gitpat_in_assurance_requires_manual_guard(self):
        for ref in ("secrets['GITPAT']", 'secrets["GITPAT"]'):
            with self.subTest(ref=ref):
                root = self._repo(
                    self._bracket_credential_workflow(ref), GITHUB_ASSURANCE_WORKFLOW
                )
                findings, _ = audit(root)
                self.assertIn("GITPAT_NON_MANUAL", {item.code for item in findings})

    def test_bracketed_clima_detects_destructive_job(self):
        workflow = self._bracket_credential_workflow('secrets["CLIMA"]')
        workflow = workflow.replace(
            "- run: echo safe", "- run: curl -X DELETE https://example.invalid/resource"
        )
        findings, _ = audit(self._repo(workflow))
        self.assertIn("DESTRUCTIVE_OPERATION_WITH_SECRET", {item.code for item in findings})

    def test_bracketed_clima_still_requires_manual_guard(self):
        for ref in ("secrets['CLIMA']", 'secrets["CLIMA"]', "secrets [ 'CLIMA' ]"):
            with self.subTest(ref=ref):
                root = self._repo(self._bracket_credential_workflow(ref))
                findings, _ = audit(root)
                self.assertIn("CLIMATE_TRIAL_NON_MANUAL", {item.code for item in findings})

    def test_bracketed_legacy_credentials_are_rejected(self):
        for name, code in (
            ("RLL_GITHUB_PAT", "GITHUB_PAT_IN_ACTIONS_FORBIDDEN"),
            ("CLIMATE", "CLIMATE_SECRET_IN_ACTIONS_FORBIDDEN"),
        ):
            with self.subTest(name=name):
                root = self._repo(self._bracket_credential_workflow("secrets['" + name + "']"))
                findings, _ = audit(root)
                self.assertIn(code, {item.code for item in findings})

    def test_inline_comment_cannot_fake_manual_guard(self):
        root = self._repo("""name: x
'on': [push, workflow_dispatch]
jobs:
  x:
    if: true # github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    env:
      CLIMA: ${{ secrets.CLIMA }}
    steps:
      - run: echo safe
""")
        findings, _ = audit(root)
        self.assertIn("CLIMATE_TRIAL_NON_MANUAL", {item.code for item in findings})

    def test_quoted_four_space_pull_request_target_is_rejected(self):
        root = self._repo("""name: x
'on':
    'pull_request_target':
    workflow_dispatch:
jobs:
  x:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    env:
      CLIMA: ${{ secrets.CLIMA }}
    steps:
      - run: echo safe
""")
        findings, _ = audit(root)
        self.assertIn("PULL_REQUEST_TARGET_SECRET", {item.code for item in findings})

    def test_nested_trigger_configuration_remains_supported(self):
        root = self._repo("""name: x
'on':
    workflow_dispatch:
        inputs:
          reason:
            required: false
jobs:
  x:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    env:
      CLIMA: ${{ secrets.CLIMA }}
    steps:
      - run: echo safe
""")
        findings, _ = audit(root)
        codes = {item.code for item in findings}
        self.assertNotIn("WORKFLOW_PARSE", codes)
        self.assertNotIn("CLIMATE_TRIAL_NON_MANUAL", codes)

    def test_boolean_or_cannot_bypass_manual_only_credential_gate(self):
        workflow = """name: x
'on': [push, workflow_dispatch]
jobs:
  x:
    if: GUARD_PLACEHOLDER
    runs-on: ubuntu-latest
    env:
      CLIMA: ${{ secrets.CLIMA }}
    steps:
      - run: echo safe
"""
        unsafe_guards = (
            "github.event_name == 'workflow_dispatch' || true",
            "true || github.event_name == 'workflow_dispatch'",
            "github.event_name == 'workflow_dispatch' || github.ref == 'refs/heads/main'",
            "${{ github.event_name == 'workflow_dispatch' || true }}",
        )
        for guard in unsafe_guards:
            with self.subTest(guard=guard):
                root = self._repo(workflow.replace("GUARD_PLACEHOLDER", guard))
                findings, _ = audit(root)
                self.assertIn("CLIMATE_TRIAL_NON_MANUAL", {item.code for item in findings})

    def test_complete_manual_guard_remains_accepted(self):
        from tools.validate_rll_credential_authority import _contains_manual_guard
        self.assertTrue(_contains_manual_guard(
            {"if": "github.event_name == 'workflow_dispatch'"}
        ))
        self.assertTrue(_contains_manual_guard(
            {"if": "${{ github.event_name == 'workflow_dispatch' }}"}
        ))
        self.assertFalse(_contains_manual_guard(
            {"if": "github.event_name == 'workflow_dispatch' or true"}
        ))

    def test_stdout_redacts_credential_binding_presence(self):
        secret = "stdout-redaction-fixture-secret"
        output = io.StringIO()
        with patch.dict(os.environ, {CLIMATE_SECRET: secret}, clear=False):
            with patch("sys.argv", ["validate_rll_credential_authority.py", "--runtime-binding-check"]):
                with redirect_stdout(output):
                    self.assertEqual(0, main())
        encoded = output.getvalue()
        self.assertNotIn("climate_actions_secret_present", encoded)
        self.assertNotIn("actions_climate_binding_present_boolean", encoded)
        self.assertNotIn(secret, encoded)
        self.assertIn('"runtime_binding_checked": true', encoded)
        self.assertIn('"secret_value_observed": false', encoded)

    def test_runtime_receipt_never_contains_secret_material(self):
        secret = "opaque-test-secret-never-persist"
        with patch.dict(os.environ, {CLIMATE_SECRET: secret}, clear=False):
            present = bool(os.environ.get(CLIMATE_SECRET))
            payload = _payload([], True, present, [])
        encoded = json.dumps(payload)
        self.assertTrue(payload["climate_actions_secret_present"])
        self.assertNotIn(secret, encoded)
        self.assertFalse(payload["secret_value_observed"])
        self.assertFalse(payload["secret_value_hashed"])

    def test_agent_and_historical_climate_names_are_rejected_in_actions(self):
        for name in ("CLIMATE", "RLL_CLIMATE_ENGINE_TRIAL_TOKEN"):
            with self.subTest(name=name):
                workflow = """name: x
'on':
  workflow_dispatch:
jobs:
  x:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    env:
      KEY: ${{ secrets.NAME }}
    steps:
      - run: echo safe
""".replace("secrets.NAME", "secrets." + name)
                findings, _ = audit(self._repo(workflow))
                self.assertIn("CLIMATE_SECRET_SURFACE_OR_NAME", {item.code for item in findings})


    def test_workflow_level_credential_outside_job_fails_closed(self):
        root = self._repo("""name: x
'on':
  workflow_dispatch:
env:
  PAT: ${{ secrets.GITPAT }}
jobs:
  seemingly-safe:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    steps:
      - run: echo safe
""", GITHUB_ASSURANCE_WORKFLOW)
        findings, _ = audit(root)
        self.assertIn("WORKFLOW_PARSE", {item.code for item in findings})

    def test_quoted_on_guard_still_works_without_pyyaml(self):
        import ast
        source = (ROOT / "tools" / "validate_rll_credential_authority.py").read_text(encoding="utf-8")
        parsed = ast.parse(source)
        imports = {
            alias.name.split(".")[0]
            for node in ast.walk(parsed) if isinstance(node, ast.Import)
            for alias in node.names
        }
        self.assertNotIn("yaml", imports)
        root = self._repo("""name: x
'on': [workflow_dispatch]
jobs:
  manual:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    env:
      GITPAT: ${{ secrets.GITPAT }}
    steps:
      - run: echo safe
""", GITHUB_ASSURANCE_WORKFLOW)
        findings, _ = audit(root)
        self.assertNotIn("GITPAT_NON_MANUAL", {item.code for item in findings})
        self.assertNotIn("WORKFLOW_PARSE", {item.code for item in findings})


if __name__ == "__main__":
    unittest.main()
