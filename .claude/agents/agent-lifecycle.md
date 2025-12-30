# .claude/commands/agent-lifecycle.md
---
name: agent-lifecycle
description: Manage agent spawning and termination
---
Agent lifecycle rules:
SPAWN conditions:
- Task complexity exceeds single-agent threshold (>5 files)
- Parallel work possible (independent modules)
- Specialization needed (specific expertise required)
CONTINUE conditions:
- Agent maintaining <70% context usage
- Making consistent progress (no loops detected)
- No architectural drift from specifications
TERMINATE conditions:
- Three consecutive incorrect suggestions
- Context usage >85% with degrading quality
- Circular modifications detected (A→B→A pattern)
- Task complete or blocked
Termination protocol:
1. Save agent state to context hub
2. Extract completed work artifacts
3. Log termination reason
4. Reassign incomplete tasks if needed