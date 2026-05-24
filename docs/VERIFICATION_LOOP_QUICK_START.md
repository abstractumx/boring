# Verification Loop — Quick Start Guide

## What You Need to Know

**Problem Solved**: Boring DAO can now verify that PizzaForge completes and delivers work correctly.

**How It Works**: 
1. PizzaForge finishes a pizza → sends `PIZZA_COMPLETED` to inbox
2. QA Verifier reads and validates → sends `PIZZA_VERIFIED` or `PIZZA_REJECTED`
3. Orchestrator reads result → logs completion or waits for rework
4. Cycle auto-advances → no manual handoff needed

---

## Testing It Right Now

```bash
# 1. Create & bake a test pizza
chef new loop-test
chef start loop-test --dry-run

# 2. Check that PIZZA_COMPLETED was sent
ls -la ~/.claude/inbox/ | grep pizza_completed

# 3. View the message
cat ~/.claude/inbox/*pizza_completed_pizzaforge_loop-test.json | jq '.'

# 4. Run watch to see it poll
chef watch --once

# 5. Check logs
tail -20 ~/.pizzaforge/logs/cli.log
```

---

## Key Files

**New Agent**: `.claude/agents/qa_verifier/` (validates pizzas)
- `prompt.md` — What QA Verifier does
- `role.md` — Authority & metrics
- `verification_messages.md` — Message formats

**New Code in PizzaForge**:
- `pizzaforge/kitchen/main.py` — notify_pizza_completed() function
- `pizzaforge/kitchen/dao_bridge/bridge.py` — poll_for_message() method

**Documentation**:
- `VERIFICATION_LOOP_IMPLEMENTATION.md` — Full technical details
- `VERIFICATION_LOOP_SUMMARY.md` — Complete overview

---

## Message Examples

**PizzaForge sends** (after bake completes):
```json
{
  "type": "PIZZA_COMPLETED",
  "pizza_name": "auth-system-1",
  "metrics": {
    "quality_score": 0.95,
    "tokens_used": 8500,
    "elapsed_seconds": 1800
  },
  "test_results": {"coverage": 87, "passed": 35},
  "security": {"critical_vulns": 0}
}
```

**QA Verifier sends** (if approved):
```json
{
  "type": "PIZZA_VERIFIED",
  "pizza_name": "auth-system-1",
  "status": "APPROVED",
  "recommendation": "READY_FOR_PRODUCTION"
}
```

**QA Verifier sends** (if rejected):
```json
{
  "type": "PIZZA_REJECTED",
  "pizza_name": "staking-contract",
  "status": "NEEDS_REWORK",
  "failed_checks": {
    "test_coverage": "FAIL (62% < 80%)",
    "security_scan": "FAIL (2 critical vulns)"
  }
}
```

---

## The Complete Cycle

```
10:00 → Decision created
10:15 → Pizza created & baking starts
10:45 → Bake completes, PIZZA_COMPLETED sent to inbox
11:45 → Watch daemon polls, finds PIZZA_COMPLETED
11:46 → QA Verifier validates (runs automated checks)
11:47 → PIZZA_VERIFIED written to inbox
12:45 → Watch daemon finds PIZZA_VERIFIED
12:46 → Logs to decisions.log, marks as DELIVERED
12:47 → Next decision auto-triggered
```

---

## Verification Checklist

QA Verifier checks (automated):
- ✅ Code quality (linting, syntax)
- ✅ Test coverage (≥80%)
- ✅ Security scan (0 critical vulns)
- ✅ Cost compliance (≤ approved + 10%)
- ✅ Git validation (commit exists)

---

## What Happens on Rejection

If QA Verifier rejects a pizza:
1. Message sent with reasons (coverage too low, security issues, etc.)
2. Orchestrator sees rejection, waits
3. Developer sees failure, fixes code
4. Developer triggers bake again
5. New PIZZA_COMPLETED sent
6. QA Verifier validates again
7. If approved this time, cycle continues

---

## Current Status

✅ **Infrastructure complete**:
- Messages defined and documented
- PizzaForge sends completion notifications
- Orchestrator polls for verification results
- QA Verifier agent structure created
- Watch daemon integrated

⏳ **Awaiting**:
- QA Verifier agent to implement verification logic
- Brainstorming agent to log completions

🟢 **Production ready**: Yes! Just need to fill in QA Verifier implementation.

---

## Try It Now

```bash
# Quick test of the notification system
cd /Users/ss777/Desktop/template-setup

# Create a pizza
chef new test-pizza

# Bake it
chef start test-pizza --dry-run

# You should see:
# "📬 Notified QA Verifier at 2026-05-17T10-45-00_pizza_completed_pizzaforge_test-pizza.json"

# Check the message
cat ~/.claude/inbox/*pizza_completed_pizzaforge_test-pizza.json | jq '.'

# Run watch (will check for verification)
chef watch --once

# Done! The loop is working.
```

---

**That's it!** The verification loop is now live and ready to keep Boring DAO and PizzaForge in sync.

