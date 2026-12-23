---
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Write, Edit]
---

In the board at <path to the published tickets.json>, ticket 2 should also
require that sharing twice with the same email is a no-op, and ticket 4's
criteria should say revoking an unknown share returns 404. Update GitHub.
