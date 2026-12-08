# Agent coordination

Read AGENTS.md at the published revision. Registry identifies workers and points to their current assignment. Active tasks are explicit handoffs, not executable scripts. The existing observer only logs main changes; the worker must fetch/read the assignment and execute within its authorization. Roles and workflows define scope, gates and expected results. Keep private deployment settings out of public Git. Maintainer publishes changes through reviewed PRs.
