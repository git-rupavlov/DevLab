import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from labctl import LabctlError, load_ui_service, main


class Result:
    def __init__(self, returncode, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


class FakeRunner:
    def __init__(self, existing=(), failures=()):
        self.existing = set(existing)
        self.failures = set(failures)
        self.calls = []

    def run(self, args, check=True):
        args = list(args)
        self.calls.append(args)
        if tuple(args) in self.failures and check:
            raise LabctlError("simulated failure")
        if args[:3] in (["podman", "pod", "exists"], ["podman", "container", "exists"]):
            return Result(0 if args[3] in self.existing else 1)
        if args[:3] == ["podman", "image", "exists"]:
            return Result(0)
        if args[:3] == ["git", "rev-parse", "HEAD"]:
            return Result(0, stdout="a" * 40 + "\n")
        return Result(0)

    def exists(self, args):
        return self.run(args, check=False).returncode == 0


class LabctlTest(unittest.TestCase):
    def test_manifest_is_loopback_and_named(self):
        service = load_ui_service()
        self.assertEqual(service.bind, "127.0.0.1")
        self.assertEqual(service.pod, "kvm-ui-pod")

    def test_plan_refuses_resource_collision(self):
        self.assertEqual(main(["plan"], runner=FakeRunner(existing=("kvm-ui-pod",))), 2)

    def test_deploy_requires_confirmation(self):
        runner = FakeRunner()
        self.assertEqual(main(["deploy-ui"], runner=runner), 2)
        self.assertFalse(any(call[:3] == ["podman", "pod", "create"] for call in runner.calls))

    def test_failed_deploy_cleans_owned_resources(self):
        runner = FakeRunner(failures={("podman", "pod", "start", "kvm-ui-pod")})
        with patch("labctl.state_path") as state_path:
            with tempfile.TemporaryDirectory() as directory:
                state_path.return_value = Path(directory) / "state.json"
                self.assertEqual(main(["deploy-ui", "--confirm"], runner=runner), 2)
        self.assertIn(["podman", "rm", "-f", "kvm-ui-nginx"], runner.calls)
        self.assertIn(["podman", "pod", "rm", "-f", "kvm-ui-pod"], runner.calls)

    def test_rollback_requires_previous_image(self):
        with patch("labctl.state_path") as state_path:
            with tempfile.TemporaryDirectory() as directory:
                state_path.return_value = Path(directory) / "state.json"
                self.assertEqual(main(["rollback-ui"], runner=FakeRunner()), 2)


if __name__ == "__main__":
    unittest.main()
