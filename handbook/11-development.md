# Development and testing

Use a task branch from the current published baseline, record dependency versions, and submit reviewed changes through a pull request. Update documentation with every change that affects behavior, dependencies, configuration or operator commands.

## Acceptance matrix

| Area | Required verification |
|---|---|
| DHCP | Config validation, authorized scope, DORA, leases, restart persistence |
| ZTP | Remote HTTP status/body, script markers, platform version |
| UI | npm test, TypeScript/build, browser navigation, time filters, CSV, theme |
| Docs | Generate site, check internal links, search, responsive layout, embedded view |
| API (future) | Contract tests, authentication, bounds, stale data and authorization |
| Operations | Backup/restore, rollback, scoped firewall and persistence |

## Documentation authoring

Edit Markdown files in handbook/; filenames establish navigation order. Generate with the repository script and inspect output. Do not edit generated HTML or maintain a second copy for the UI.

```bash
python3 tools/build_handbook.py
python3 -m unittest discover -s tools -p 'test_*.py'
python3 -m http.server 8000 --directory ui/public/handbook --bind 127.0.0.1
```

The generator supports the handbook's Markdown subset: headings, paragraphs, bullet and numbered lists, tables, links, inline code and fenced code. Raw HTML is escaped. Search indexes headings and article text locally. No remote scripts or analytics.

GitHub Pages is built by Actions from main. Set Settings → Pages → Source to GitHub Actions if not already configured. Verify the deployment workflow and public URL after publication. The local UI build runs the same generator from the repository root.

## Lifecycle checks

```bash
python3 ops/deploy/labctl.py doctor
python3 ops/deploy/labctl.py status
python3 ops/deploy/labctl.py plan
python3 ops/deploy/labctl.py test
```

These commands are read-only by default. UI deployment is a separate approved operation; the lifecycle tool manages only the named UI pod and container from `manifests/services.json`.

[Repository](https://github.com/git-rupavlov/DevLab).
