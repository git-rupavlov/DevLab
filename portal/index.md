# Infrastructure automation lab

Use DevLab to trace a management request from an operator workstation to a Linux or Cisco target. Start with the [Linux health snapshot](linux.md). It covers target selection, SSH access and independent verification.

## First lab topology

```mermaid
flowchart TD
    W["Operator workstation"]
    subgraph K["Ubuntu KVM host"]
        C["devlab-control · Ansible"]
        L["devlab-linux01 · Ubuntu"]
    end
    W -->|Remote SSH| C
    C -->|SSH over management network| L
    W -.->|Cockpit VM console| L
```

The controller and target are separate guests on the same management network. The console gives the operator a second way to inspect the target if SSH fails. The diagram describes the intended setup. Live execution evidence is pending.

## Interview walkthrough

1. Open the [exercise](linux.md) and identify the machine that should report its kernel.
2. Run the health play from the controller. Explain how the inventory alias selects the target.
3. Switch to the target console, compare the kernel and filesystem, then explain what a successful recap establishes.

The [operator workspace](operator.md) describes the private interfaces. The [KVM baseline PR](https://github.com/git-rupavlov/DevLab/pull/1) tracks implementation and validation.
