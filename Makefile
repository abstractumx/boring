# BoringDAO × PizzaForge: local stack.
#
#   make up          start the API (:8765) and the Founder console (:5173); the key is read from .env
#   make up CAP=1    same, and refuse any model call that would take today's spend over 1 USD
#   make console     start both without reading .env: the console works, no key, nothing can be spent
#   make down        stop what `make up` or `make console` started
#   make status      what is running
#   make cycle       run one Orchestrator DAO cycle from the terminal (every message still waiting)
#   make test        Python tests, console type-check and build; never calls a model

.PHONY: up console down status cycle test

up:
	@CAP="$(CAP)" ./scripts/stack.sh up

console:
	@./scripts/stack.sh console

down:
	@./scripts/stack.sh down

status:
	@./scripts/stack.sh status

cycle:
	@CAP="$(CAP)" ./scripts/stack.sh cycle

test:
	.venv/bin/python -m pytest -q
	cd src/frontend && npx tsc --noEmit && npx vite build
