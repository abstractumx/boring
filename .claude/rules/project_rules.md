## 1. Context hygiene

- Run `/compact` when approaching 95k tokens.
- Run `/usage` regularly; review model assignment if a session exceeds 1M tokens.
- This file is the first file every agent front-loads. Keep it under 3,000 tokens (~12,000 characters).
- `CLAUDE.md` is the complete context. Target under 5k tokens after next trim cycle.
- MCP servers: not configured globally. If adding, scope per-agent only — never add to global config.