# UI lifecycle operations

`ops/deploy/labctl.py` is the guarded lifecycle entry point for the UI preview. It manages only the `ui` service from `manifests/services.json`; it does not dispatch arbitrary shell commands or manage DHCP/ZTP resources.

## Read-only checks

```bash
python3 ops/deploy/labctl.py doctor
python3 ops/deploy/labctl.py status
python3 ops/deploy/labctl.py plan
python3 ops/deploy/labctl.py docs-build
python3 ops/deploy/labctl.py test
```

`plan` reports a collision instead of adopting an existing pod or container. `test` runs the offline Python tests. UI tests and builds run in the Node 22 CI/container environment.

## Build and verification

```bash
python3 ops/deploy/labctl.py build
python3 ops/deploy/labctl.py verify-ui
python3 ops/deploy/labctl.py logs-ui
```

Build tags use the full current Git SHA. Verification requires HTTP 200 from the manifest health path and every required asset.

## Deployment gate

Deployment is restricted to the explicitly assigned AlmaLinux infrastructure guest and requires a human-approved revision plus `--confirm`:

```bash
python3 ops/deploy/labctl.py deploy-ui --confirm --image localhost/devlab-ui:<full-sha>
```

The command refuses non-loopback binding, resource collisions, and missing images. It creates only `kvm-ui-pod` and `kvm-ui-nginx`, bound to `127.0.0.1:8090`; it never starts or modifies DHCP/ZTP services.

## Rollback

Rollback selection is explicit and refuses to guess when no previous image is recorded:

```bash
python3 ops/deploy/labctl.py rollback-ui --image localhost/devlab-ui:<previous-sha>
```

The current implementation selects and validates the rollback image but does not replace a running workload automatically. Replacement requires a reviewed upgrade path and an approved deployment window.
