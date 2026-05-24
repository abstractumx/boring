"""
Ninja Turtles — Autonomous developer agents (Leonardo, Donatello, Raphael, Michelangelo).

Implements full agentic loop: read → plan → apply → test → commit.
Runs up to 5 iterations per subtask until quality_target is met or max iterations reached.
"""

import json
import asyncio
from typing import Optional
from src.backend.pizzaforge.kitchen.state import KitchenState, SliceResult
from src.backend.pizzaforge.kitchen.models import ModelRouter
from src.backend.pizzaforge.kitchen.tools import read_files, apply_file_changes, git_commit, run_tests


DEV_SYSTEM_PROMPT = """You are a Dev agent in PizzaForge, an autonomous coding system.

Your task is to complete a single development slice (subtask) with high quality.

You MUST:
1. Understand the code context and existing architecture.
2. Implement the required feature/fix with clean, idiomatic code.
3. Write or update tests to ensure quality >= 0.90.
4. Follow existing code patterns and naming conventions.

Output format (JSON):
{
  "summary": "Brief description of changes",
  "changes": {
    "path/to/file.py": "full file content",
    "path/to/test.py": "full test file content"
  },
  "quality_score": 0.92,
  "test_plan": "Unit tests for X, integration test for Y",
  "reasoning": "Why this approach?"
}
"""


async def spawn_devs_node(state: KitchenState, router: ModelRouter) -> dict:
    """
    Spawn Ninja Turtles (Leonardo, Donatello, Raphael, Michelangelo) for subtasks.

    Distributes subtasks to turtles in round-robin fashion.
    Runs up to 4 agents in parallel. If >4 subtasks, remaining queue after completion.

    Returns:
        Updated state with active_dev_count and dev_assignments for bake_graph.
    """
    subtasks = state.get("current_subtasks", [])
    ninja_turtles = ["leonardo", "donatello", "raphael", "michelangelo"]

    # Assign subtasks to turtles in round-robin (max 4 parallel)
    dev_assignments = {}
    for idx, subtask in enumerate(subtasks[:4]):  # First 4 subtasks get parallel turtles
        turtle_name = ninja_turtles[idx % 4]
        dev_assignments[subtask["id"]] = turtle_name

    active_count = min(len(subtasks), 4)
    state["active_dev_count"] = active_count
    state["status"] = "baking"
    state["dev_assignments"] = dev_assignments

    return {
        "dev_count": active_count,
        "dev_assignments": dev_assignments,
        "subtasks_assigned": [st["id"] for st in subtasks[:4]],
    }


async def dev_loop_node(
    state: KitchenState,
    subtask_id: str,
    router: ModelRouter,
    pizza_dir: str,
    agent_name: str = "dev",
    max_iterations: int = 5,
) -> SliceResult:
    """
    Autonomous Dev agent agentic loop for a single subtask.

    Loop: read → plan → apply → test → commit, up to max_iterations.
    Stops early if quality_score >= recipe.quality_target and tests pass.

    Args:
        state: Shared KitchenState.
        subtask_id: ID of subtask to work on.
        router: ModelRouter for LLM calls.
        pizza_dir: Root of pizza worktree.
        agent_name: Agent name ("dev", "dev_1", "dev_2", "dev_3"). Routes to correct LLM config.
        max_iterations: Max iterations before giving up.

    Returns:
        SliceResult with files_changed, quality_score, tokens_used, etc.
    """
    # Find subtask
    subtasks = state.get("current_subtasks", [])
    subtask = next((st for st in subtasks if st["id"] == subtask_id), None)
    if not subtask:
        return {
            "subtask_id": subtask_id,
            "success": False,
            "quality_score": 0.0,
            "files_changed": [],
            "git_commits": [],
            "tokens_used": 0,
            "iterations": 0,
        }

    # Agentic loop
    files_changed = []
    commits = []
    quality_score = 0.0
    prev_errors = []
    tokens_used = 0

    for iteration in range(max_iterations):
        # 1. Read context
        code_context = read_files(
            pizza_dir,
            file_patterns=subtask.get("file_scope", ["src/"]),
        )

        # 2. Build prompt
        error_context = (
            f"Previous errors:\n" + "\n".join(prev_errors[:3])
            if prev_errors
            else "No previous errors."
        )

        dev_prompt = f"""Complete this slice:

Slice ID: {subtask['id']}
Description: {subtask.get('description', 'Unknown')}

Current codebase:
{json.dumps({k: v[:500] for k, v in code_context.items()}, indent=2)}

{error_context}

Quality target: {state.get('recipe', {}).get('quality_target', 0.95)}

Implement the slice with tests. Output JSON with code changes."""

        # 3. Plan and apply
        response = await router.call(agent_name, DEV_SYSTEM_PROMPT, dev_prompt)

        try:
            plan_data = json.loads(response)
            changes = plan_data.get("changes", {})
            quality_score = plan_data.get("quality_score", 0.8)

            # Apply changes
            modified = apply_file_changes(pizza_dir, changes)
            files_changed.extend(modified)

            # 4. Run tests
            test_result = run_tests(pizza_dir)

            if test_result.passed and quality_score >= state.get("recipe", {}).get(
                "quality_target", 0.95
            ):
                # Success! Commit and exit loop
                try:
                    commit_hash = git_commit(
                        pizza_dir,
                        f"dev/{subtask_id}: {plan_data.get('summary', 'Complete slice')}",
                    )
                    commits.append(commit_hash)
                except Exception:
                    pass

                break
            else:
                # Test failed or quality too low, capture errors for retry
                prev_errors = test_result.errors[:5]

        except json.JSONDecodeError:
            # Malformed response, retry
            prev_errors = ["LLM response was not valid JSON."]

    # Return slice result
    return {
        "subtask_id": subtask_id,
        "success": len(commits) > 0,
        "quality_score": quality_score,
        "files_changed": list(set(files_changed)),
        "git_commits": commits,
        "tokens_used": tokens_used,
        "iterations": min(iteration + 1, max_iterations),
    }


async def merge_work_node(state: KitchenState, pizza_dir: str) -> dict:
    """
    Merge all Dev agent work into pizza branch.

    Collects SliceResults from all parallel Dev agents and:
    1. Gathers all commits and file changes.
    2. Merges any dev/* branches into pizza branch.
    3. Resolves conflicts (simplified: last-write-wins for now).
    4. Updates KitchenState with final metrics.

    Returns:
        Updated state with slice_results and merged status.
    """
    # In a real orchestration, this would gather results from all N Dev tasks
    # For now, we prepare the state structure

    slice_results = state.get("slice_results", [])

    # Calculate aggregate metrics
    total_tokens = sum(sr.get("tokens_used", 0) for sr in slice_results)
    avg_quality = (
        sum(sr.get("quality_score", 0.0) for sr in slice_results) / len(slice_results)
        if slice_results
        else 0.0
    )
    files_changed = set()
    for sr in slice_results:
        files_changed.update(sr.get("files_changed", []))

    state["tokens_used"] = total_tokens
    state["quality_score"] = avg_quality
    state["slice_results"] = slice_results

    # Calculate wait_to_work ratio (simplified)
    state["wait_to_work_ratio"] = 0.1  # Conservative estimate

    return {
        "merged_slices": len(slice_results),
        "total_files_changed": len(files_changed),
        "avg_quality": avg_quality,
    }
