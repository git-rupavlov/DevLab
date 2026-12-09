#!/usr/bin/env python3
"""Guarded lifecycle commands for the DevLab UI preview."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Sequence

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = ROOT / "manifests" / "services.json"
DEFAULT_STATE = ROOT / ".devlab" / "state.json"


class LabctlError(RuntimeError):
    pass


@dataclass(frozen=True)
class UiService:
    pod: str
    container: str
    image: str
    host_port: int
    container_port: int
    bind: str
    health_path: str
    expected_status: int
    required_assets: tuple[str, ...]


def load_ui_service(path: Path = DEFAULT_MANIFEST) -> UiService:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
        entries = {item["id"]: item for item in document["services"]}
        item = entries["ui"]
        network = item["network"]
        health = item["health"]
        service = UiService(
            pod=item["pod"],
            container=item["container"],
            image=item["image"],
            host_port=int(network["hostPort"]),
            container_port=int(network["containerPort"]),
            bind=network["bind"],
            health_path=health["path"],
            expected_status=int(health["expectedStatus"]),
            required_assets=tuple(health["requiredAssets"]),
        )
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        raise LabctlError(f"invalid UI service manifest: {path}") from exc
    if service.bind != "127.0.0.1":
        raise LabctlError("UI service must bind to loopback 127.0.0.1")
    if not service.pod.startswith("kvm-ui-") or not service.container.startswith("kvm-ui-"):
        raise LabctlError("UI resource names are outside the managed namespace")
    return service


class CommandRunner:
    def __init__(self, run: Callable[..., subprocess.CompletedProcess[str]] | None = None):
        self._run_impl = run or subprocess.run

    def run(self, args: Sequence[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
        result = self._run_impl(list(args), cwd=ROOT, text=True, capture_output=True, check=False)
        if check and result.returncode:
            detail = (result.stderr or result.stdout or "command failed").strip()
            raise LabctlError(f"{args[0]} failed: {detail}")
        return result

    def exists(self, args: Sequence[str]) -> bool:
        return self.run(args, check=False).returncode == 0


def git_sha(runner: CommandRunner) -> str:
    value = runner.run(["git", "rev-parse", "HEAD"]).stdout.strip()
    if len(value) != 40 or any(char not in "0123456789abcdef" for char in value):
        raise LabctlError("could not determine a full Git SHA")
    return value


def image_tag(service: UiService, sha: str) -> str:
    return f"{service.image}:{sha}"


def state_path() -> Path:
    return Path(os.environ.get("DEVLAB_STATE_FILE", DEFAULT_STATE))


def read_state() -> dict:
    path = state_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise LabctlError(f"invalid state file: {path}") from exc


def write_state(value: dict) -> None:
    path = state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def command_status(service: UiService, runner: CommandRunner) -> int:
    payload = {
        "service": "ui",
        "pod": service.pod,
        "container": service.container,
        "pod_exists": runner.exists(["podman", "pod", "exists", service.pod]),
        "container_exists": runner.exists(["podman", "container", "exists", service.container]),
        **{key: read_state().get(key) for key in ("deployed_sha", "image", "observed_at")},
    }
    print(json.dumps(payload, sort_keys=True))
    return 0


def command_plan(service: UiService, runner: CommandRunner) -> int:
    pod_exists = runner.exists(["podman", "pod", "exists", service.pod])
    container_exists = runner.exists(["podman", "container", "exists", service.container])
    if pod_exists or container_exists:
        print(f"collision: {service.pod if pod_exists else service.container}")
        return 2
    print(f"create pod {service.pod} on {service.bind}:{service.host_port}")
    print(f"create container {service.container} from the managed UI image")
    print("start only the managed UI pod")
    return 0


def command_build(service: UiService, runner: CommandRunner) -> int:
    sha = git_sha(runner)
    tag = image_tag(service, sha)
    print(f"build image {tag}")
    runner.run(["podman", "build", "--tag", tag, "--file", "ui/Containerfile", "."])
    write_state({**read_state(), "built_sha": sha, "image": tag})
    return 0


def command_docs(runner: CommandRunner) -> int:
    runner.run(["python3", "tools/build_handbook.py"])
    return 0


def command_test(runner: CommandRunner) -> int:
    runner.run(["python3", "-m", "unittest", "discover", "-s", "tools", "-p", "test_*.py"])
    runner.run(["python3", "-m", "unittest", "discover", "-s", "ops/deploy", "-p", "test_*.py"])
    print("offline tests passed")
    return 0


def command_deploy(service: UiService, runner: CommandRunner, args: argparse.Namespace) -> int:
    if not args.confirm:
        raise LabctlError("deployment requires --confirm; no resources were changed")
    sha = git_sha(runner)
    tag = args.image or image_tag(service, sha)
    if runner.exists(["podman", "pod", "exists", service.pod]):
        raise LabctlError(f"owned pod already exists: {service.pod}; inspect before upgrade")
    if runner.exists(["podman", "container", "exists", service.container]):
        raise LabctlError(f"owned container already exists: {service.container}; inspect before upgrade")
    if not runner.exists(["podman", "image", "exists", tag]):
        raise LabctlError(f"image is unavailable: {tag}")
    created_pod = created_container = False
    try:
        runner.run(["podman", "pod", "create", "--name", service.pod, "-p", f"{service.bind}:{service.host_port}:{service.container_port}/tcp"])
        created_pod = True
        runner.run(["podman", "create", "--name", service.container, "--pod", service.pod, tag])
        created_container = True
        runner.run(["podman", "pod", "start", service.pod])
    except LabctlError:
        if created_container:
            runner.run(["podman", "rm", "-f", service.container], check=False)
        if created_pod:
            runner.run(["podman", "pod", "rm", "-f", service.pod], check=False)
        raise
    write_state({**read_state(), "deployed_sha": sha, "image": tag, "pod": service.pod, "container": service.container})
    print(f"deployed {service.pod} using {tag}")
    return 0


def fetch_status(url: str) -> tuple[int, str]:
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.status, response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", errors="replace")


def command_verify(service: UiService, runner: CommandRunner) -> int:
    if not runner.exists(["podman", "pod", "exists", service.pod]):
        raise LabctlError(f"managed pod is absent: {service.pod}")
    base = f"http://{service.bind}:{service.host_port}"
    status, _ = fetch_status(base + service.health_path)
    if status != service.expected_status:
        raise LabctlError(f"health status {status}, expected {service.expected_status}")
    for asset in service.required_assets:
        asset_status, _ = fetch_status(base + asset)
        if asset_status != service.expected_status:
            raise LabctlError(f"required asset failed: {asset} ({asset_status})")
    print(f"verified {base}: HTTP {service.expected_status}")
    return 0


def command_logs(service: UiService, runner: CommandRunner) -> int:
    result = runner.run(["podman", "logs", service.container], check=False)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    return result.returncode


def command_rollback(service: UiService, runner: CommandRunner, args: argparse.Namespace) -> int:
    previous = args.image or read_state().get("previous_image")
    if not previous:
        raise LabctlError("no previous image is recorded; rollback selection is unavailable")
    if not runner.exists(["podman", "image", "exists", previous]):
        raise LabctlError(f"rollback image is unavailable: {previous}")
    print(f"rollback target selected: {previous}")
    print("rollback application is gated; no replacement was performed")
    return 0


def parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="labctl")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("doctor", "status", "plan", "build", "test", "verify-ui", "logs-ui", "docs-build"):
        sub.add_parser(name)
    deploy = sub.add_parser("deploy-ui")
    deploy.add_argument("--confirm", action="store_true")
    deploy.add_argument("--image")
    rollback = sub.add_parser("rollback-ui")
    rollback.add_argument("--image")
    return parser


def main(argv: Sequence[str] | None = None, runner: CommandRunner | None = None) -> int:
    args = parser().parse_args(argv)
    command_runner = runner or CommandRunner()
    try:
        service = load_ui_service(args.manifest)
        if args.command == "doctor":
            missing = [tool for tool in ("git", "podman", "python3") if shutil.which(tool) is None]
            if missing:
                raise LabctlError("missing required tools: " + ", ".join(missing))
            print(f"manifest valid; required tools present; revision {git_sha(command_runner)}")
            return 0
        if args.command == "status":
            return command_status(service, command_runner)
        if args.command == "plan":
            return command_plan(service, command_runner)
        if args.command == "build":
            return command_build(service, command_runner)
        if args.command == "test":
            return command_test(command_runner)
        if args.command == "docs-build":
            return command_docs(command_runner)
        if args.command == "deploy-ui":
            return command_deploy(service, command_runner, args)
        if args.command == "verify-ui":
            return command_verify(service, command_runner)
        if args.command == "logs-ui":
            return command_logs(service, command_runner)
        if args.command == "rollback-ui":
            return command_rollback(service, command_runner, args)
    except LabctlError as exc:
        print(f"labctl: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
