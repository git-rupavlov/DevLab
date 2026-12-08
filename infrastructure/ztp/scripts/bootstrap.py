#!/usr/bin/env python
from cli import cli

print("=== KVM ZTP STARTED ===")
for command in ("show version", "show inventory", "show ip interface brief"):
    print(cli(command))
print("=== KVM ZTP COMPLETED ===")
