# Linux health snapshot

**Objective.** Demonstrate that Ansible collected the distribution, kernel and root filesystem from the intended VM. The controller and target can both run Ubuntu, so seeing “Ubuntu” alone is insufficient.

## Prepare

Follow the [KVM setup and SSH runbook](https://github.com/git-rupavlov/DevLab/blob/70c2cc2e084f1a1090c020854c05b7b6c6f32e12/docs/first-lab.md). On the controller, open the repository revision that contains the [health playbook](https://github.com/git-rupavlov/DevLab/blob/70c2cc2e084f1a1090c020854c05b7b6c6f32e12/playbooks/linux-health.yml). The commands assume the private inventory and SSH identity from that runbook.

## Exercise

Predict which host will answer. Inspect the selected hosts before opening an SSH connection.

```bash
ansible-playbook -i ~/.config/devlab/hosts.yml playbooks/linux-health.yml \
  --limit devlab-linux01 --list-hosts
```

Expect one alias, `devlab-linux01`. Then run the play.

```bash
ansible-playbook -i ~/.config/devlab/hosts.yml playbooks/linux-health.yml \
  --private-key ~/.ssh/devlab --limit devlab-linux01
```

In Cockpit, open the console for the VM named `devlab-linux01` if console login is configured. Otherwise use the operator's verified SSH session to that guest. Which values should agree? Which can change between observations?

??? success "Reveal the walkthrough and expected result"
    Run `hostname`, `uname -r` and `df -hP /` in the target session. Compare the hostname with the intended guest and the kernel release with the playbook report. Compare the root mount, device and size. Used space can change between readings.

    A passing run executes tasks on the selected alias and finishes with `failed=0`, `unreachable=0` and `changed=0`. These are acceptance criteria. Record the actual recap and inspected commit after the live run.

??? question "The play reports no matching hosts"
    Inspect the private inventory path, group and alias with `--list-hosts`. A skipped play provides no evidence of host health.

??? question "The host is unreachable"
    Check its current management lease and route from the controller. Try SSH with the same user and key. A timeout and a rejected public key point to different failure stages.
