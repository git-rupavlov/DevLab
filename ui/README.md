# DevLab UI v0.1
React + TypeScript + Vite + Apache ECharts + Lucide. Dark/light operational dashboard, device search, independent service registry, provisioning timeline, time-range and device filters, metric toggles, event annotations, zoom and CSV export. All records are deterministic fixtures. No live telemetry, authentication, API or device-control actions exist yet.

## Local development
Use Node 22, npm and Python 3. The predev/prebuild hooks generate the handbook. From this directory:
```bash
npm install
npm test
npm run build
npm run dev
```
Open http://127.0.0.1:5173. First validated installation should commit the generated package-lock.json and switch container builds to npm ci. Direct dependencies are pinned; transitive dependencies and base-image digests are not yet locked.

## Podman preview
On an explicitly assigned host, check existing names and port 8090 before proceeding. Bind to loopback by default; do not expose this unauthenticated preview externally.
```bash
cd .. # repository root, from ui/
sudo podman build -t localhost/devlab-ui:0.1 -f ui/Containerfile .
sudo podman pod create --name kvm-ui-pod -p 127.0.0.1:8090:80/tcp
sudo podman create --name kvm-ui-nginx --pod kvm-ui-pod localhost/devlab-ui:0.1
sudo podman pod start kvm-ui-pod
curl -f http://127.0.0.1:8090/
```
Access remotely through an authorized SSH local port forward. Stop the new pod to roll back. Never modify DHCP or ZTP pods for this preview.

## Next phase
FastAPI read-only data adapter, authenticated access, inventory and event persistence in PostgreSQL, VictoriaMetrics query API, telemetry collectors, then topology. Preserve fixture mode separately from live mode. Tailwind/shadcn, React Flow and dashboard editing are deferred; custom CSS is sufficient for the first shell. No claim of production readiness.

## Documentation
The Documentation tab embeds the generated local handbook. Edit handbook/*.md and run python3 tools/build_handbook.py from the root. The same output is published by the Pages workflow; no external iframe dependency. Build context is now the repository root.
