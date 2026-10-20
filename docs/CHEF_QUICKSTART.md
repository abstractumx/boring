# PizzaForge Chef CLI

All commands run within the project's `.venv` environment. No external dependencies needed.

## Setup
```bash
cd /Users/ss777/Desktop/coding/boring
source .venv/bin/activate
```

## Run Commands
```bash
# View pizzas
./bin/chef status

# Run dashboard
./bin/chef dashboard

# Create new pizza
./bin/chef new my-feature --project my-project

# Bake a pizza
./bin/chef bake my-feature

# Watch daemon (auto-bake from decisions)
./bin/chef watch

# Check health
./bin/chef health

# Send decision
./bin/chef decide my-feature --scope "Implement feature" --cost 50000

# Get standup report
./bin/chef standup

# Send message to agent
./bin/chef msg cto "Status update"
```

## In shell (after sourcing ~/.zshrc):
```bash
chef status
chef dashboard
chef bake my-feature
```

All dependencies are in `.venv` — the project is fully self-contained.
