from kitchen.agents.maestro import _maestro_decompose
from kitchen.settings import per_bake_token_cap
from kitchen.state import create_initial_kitchen_state


def _state(task_scope="Add a /health endpoint"):
    return create_initial_kitchen_state(
        pizza_id="Pizza+test", project_name="t", pizza_dir="/tmp/none",
        recipe={"ingredient_budget": per_bake_token_cap(), "max_bake_time": 600,
                "quality_target": 0.9, "task_scope": task_scope},
    )


def test_per_bake_cap_is_120k():
    assert per_bake_token_cap() == 120_000  # D-018


async def test_decompose_uses_llm_plan(fake_router):
    router = fake_router({"maestro": {"subtasks": [
        {"id": "slice-1", "description": "route", "file_scope": ["src/api/"], "priority": 1},
        {"id": "slice-2", "description": "tests", "file_scope": ["tests/"], "priority": 2},
    ], "estimated_cost": 20000}})
    state = _state()
    result = await _maestro_decompose(state, router)
    assert result["subtasks_created"] == 2
    assert [st["id"] for st in state["current_subtasks"]] == ["slice-1", "slice-2"]
    assert router.calls[0][0] == "maestro"


async def test_decompose_falls_back_on_bad_json(fake_router):
    state = _state()
    result = await _maestro_decompose(state, fake_router({"maestro": "not json"}))
    assert result["subtasks_created"] == 1
    assert state["current_subtasks"][0]["description"] == "Add a /health endpoint"
