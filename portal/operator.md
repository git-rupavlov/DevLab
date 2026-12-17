# Operator workspace

| Interface | Location | Role |
| --- | --- | --- |
| MkDocs | Public portfolio or local preview | Scenario, topology, acceptance criteria |
| VS Code Remote SSH | Workstation connected to devlab-control | Private inventory, terminal, playbook runs |
| Cockpit Machines | Ubuntu KVM host | Guest identity, power state, NICs and console |
| MCP | Planned on the controller | Invoke the same named health checks from the operator workspace |

## Private access

From the workstation, use your existing SSH route to the controller. If the guest is reachable only from the hypervisor, use an SSH jump host. VS Code Remote SSH can use the same local SSH configuration.

Use the KVM host's existing private Cockpit endpoint if installed. Select **Virtual machines → devlab-linux01 → Console**. The baseline uses SSH keys and disables password-based SSH access. A usable interactive guest console requires an available console login. Use the documented operator SSH session when one has not been configured.

## Cisco extension

The [IOS XE snapshot](https://github.com/git-rupavlov/DevLab/blob/70c2cc2e084f1a1090c020854c05b7b6c6f32e12/playbooks/iosxe-health.yml) reads interface state from one designated lab router. A Cisco target and a live result are pending.
