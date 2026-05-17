"""
Ninja Turtle Assignment Optimizer — Skill-based agent assignment for parallel slices.

Leonardo (leader, architecture) → Complex design patterns, refactoring
Donatello (tech, backend) → Business logic, APIs, databases
Raphael (QA, hardening) → Tests, security, edge cases
Michelangelo (frontend, polish) → UI, styling, user experience

Analyzes task complexity and assigns turtles for maximum efficiency.
"""

from typing import Dict, List, Tuple
from enum import Enum


class TurtleSkill(Enum):
    """Core competency of each Ninja Turtle."""
    LEONARDO = {
        "name": "Leonardo",
        "specialty": "architecture",
        "skills": ["design_patterns", "refactoring", "system_design", "optimization"],
        "efficiency_bonus": 1.2,  # 20% faster on complex architecture
    }
    DONATELLO = {
        "name": "Donatello",
        "specialty": "backend",
        "skills": ["business_logic", "apis", "databases", "performance"],
        "efficiency_bonus": 1.15,
    }
    RAPHAEL = {
        "name": "Raphael",
        "specialty": "qa",
        "skills": ["testing", "security", "edge_cases", "hardening"],
        "efficiency_bonus": 1.1,
    }
    MICHELANGELO = {
        "name": "Michelangelo",
        "specialty": "frontend",
        "skills": ["ui", "styling", "ux", "user_experience"],
        "efficiency_bonus": 1.15,
    }


def analyze_task_complexity(
    task_description: str,
    file_scope: List[str],
    estimated_tokens: int,
) -> Dict[str, float]:
    """
    Analyze task complexity across architecture, backend, qa, and frontend dimensions.

    Returns: {
        "architecture_complexity": 0-1,
        "backend_complexity": 0-1,
        "qa_complexity": 0-1,
        "frontend_complexity": 0-1,
    }
    """
    # Simple heuristic analysis (would be ML in production)
    architecture_score = 0.0
    backend_score = 0.0
    qa_score = 0.0
    frontend_score = 0.0

    # Check file scope patterns
    for scope in file_scope:
        if any(x in scope.lower() for x in ["arch", "design", "pattern", "refactor"]):
            architecture_score += 0.3
        if any(x in scope.lower() for x in ["api", "service", "db", "backend", "business"]):
            backend_score += 0.3
        if any(x in scope.lower() for x in ["test", "spec", "qa", "security"]):
            qa_score += 0.3
        if any(x in scope.lower() for x in ["ui", "component", "view", "frontend"]):
            frontend_score += 0.3

    # Check task description keywords
    task_lower = task_description.lower()
    if any(x in task_lower for x in ["refactor", "redesign", "optimize", "pattern"]):
        architecture_score = min(1.0, architecture_score + 0.4)
    if any(x in task_lower for x in ["implement", "api", "database", "logic"]):
        backend_score = min(1.0, backend_score + 0.4)
    if any(x in task_lower for x in ["test", "security", "edge case", "harden"]):
        qa_score = min(1.0, qa_score + 0.4)
    if any(x in task_lower for x in ["ui", "button", "design", "layout", "responsive"]):
        frontend_score = min(1.0, frontend_score + 0.4)

    # Scale by estimated tokens (larger tasks need more expertise)
    scale_factor = min(1.0, estimated_tokens / 50000)  # Cap at 50K
    architecture_score = min(1.0, architecture_score * (1 + scale_factor * 0.3))
    backend_score = min(1.0, backend_score * (1 + scale_factor * 0.3))
    qa_score = min(1.0, qa_score * (1 + scale_factor * 0.3))
    frontend_score = min(1.0, frontend_score * (1 + scale_factor * 0.3))

    # Normalize to probabilities
    total = architecture_score + backend_score + qa_score + frontend_score
    if total > 0:
        return {
            "architecture_complexity": architecture_score / total,
            "backend_complexity": backend_score / total,
            "qa_complexity": qa_score / total,
            "frontend_complexity": frontend_score / total,
        }
    else:
        return {
            "architecture_complexity": 0.25,
            "backend_complexity": 0.25,
            "qa_complexity": 0.25,
            "frontend_complexity": 0.25,
        }


def assign_turtles_to_slices(
    subtasks: List[dict],
    available_turtles: List[str] = None,
) -> Dict[str, str]:
    """
    Assign Ninja Turtles to subtasks based on complexity analysis.

    Returns: {subtask_id: turtle_name}
    """
    if available_turtles is None:
        available_turtles = ["leonardo", "donatello", "raphael", "michelangelo"]

    assignments = {}
    turtle_workload = {t: 0 for t in available_turtles}

    for subtask in subtasks:
        task_id = subtask.get("id", "unknown")
        description = subtask.get("description", "")
        file_scope = subtask.get("file_scope", [])
        estimated_tokens = subtask.get("estimated_tokens", 10000)

        # Analyze complexity
        complexity = analyze_task_complexity(description, file_scope, estimated_tokens)

        # Match to best turtle
        best_turtle = None
        best_score = 0

        for turtle in available_turtles:
            turtle_name = turtle.lower()
            score = 0

            if "leo" in turtle_name:  # Leonardo
                score = complexity["architecture_complexity"]
            elif "don" in turtle_name:  # Donatello
                score = complexity["backend_complexity"]
            elif "raph" in turtle_name:  # Raphael
                score = complexity["qa_complexity"]
            elif "mike" in turtle_name:  # Michelangelo
                score = complexity["frontend_complexity"]

            # Prefer less busy turtle (load balancing)
            load_penalty = turtle_workload[turtle] * 0.1
            adjusted_score = score - load_penalty

            if adjusted_score > best_score:
                best_score = adjusted_score
                best_turtle = turtle

        if best_turtle:
            assignments[task_id] = best_turtle
            turtle_workload[best_turtle] += estimated_tokens
        else:
            # Fallback: assign to least busy turtle
            least_busy = min(available_turtles, key=lambda t: turtle_workload[t])
            assignments[task_id] = least_busy
            turtle_workload[least_busy] += estimated_tokens

    return assignments


def estimate_parallel_time(
    assignments: Dict[str, str],
    subtasks: List[dict],
) -> Tuple[float, Dict[str, List[str]]]:
    """
    Estimate time to complete all slices in parallel.

    Returns: (estimated_seconds, turtle_assignments)
    """
    # Group slices by assigned turtle
    turtle_groups = {}
    for subtask in subtasks:
        task_id = subtask.get("id", "unknown")
        turtle = assignments.get(task_id, "leonardo")

        if turtle not in turtle_groups:
            turtle_groups[turtle] = []
        turtle_groups[turtle].append({
            "id": task_id,
            "estimated_time": subtask.get("estimated_time", 300),
        })

    # Calculate max time (bottleneck turtle)
    max_time = 0
    for turtle, slices in turtle_groups.items():
        turtle_time = sum(s.get("estimated_time", 300) for s in slices)
        max_time = max(max_time, turtle_time)

    return max_time, turtle_groups


def print_assignment_report(assignments: Dict[str, str], subtasks: List[dict]):
    """Print human-readable assignment report."""
    print("\n🐢 Ninja Turtle Assignments:")
    print("=" * 60)

    turtle_tasks = {}
    for subtask in subtasks:
        task_id = subtask.get("id", "unknown")
        turtle = assignments.get(task_id, "leonardo")

        if turtle not in turtle_tasks:
            turtle_tasks[turtle] = []
        turtle_tasks[turtle].append({
            "id": task_id,
            "description": subtask.get("description", ""),
        })

    for turtle_name in ["leonardo", "donatello", "raphael", "michelangelo"]:
        tasks = turtle_tasks.get(turtle_name, [])
        emoji = "🟢" if tasks else "⚪"
        print(f"{emoji} {turtle_name.upper():12} ({len(tasks)} slices)")
        for task in tasks:
            print(f"   • {task['id']:20} {task['description'][:40]}")

    print("=" * 60)


if __name__ == "__main__":
    # Test assignment
    test_subtasks = [
        {
            "id": "slice-0",
            "description": "Refactor authentication module for performance",
            "file_scope": ["src/auth/", "src/security/"],
            "estimated_tokens": 15000,
            "estimated_time": 600,
        },
        {
            "id": "slice-1",
            "description": "Implement user database API endpoints",
            "file_scope": ["src/api/", "src/db/"],
            "estimated_tokens": 20000,
            "estimated_time": 900,
        },
        {
            "id": "slice-2",
            "description": "Write security tests and edge cases",
            "file_scope": ["tests/", "src/security/"],
            "estimated_tokens": 12000,
            "estimated_time": 480,
        },
        {
            "id": "slice-3",
            "description": "Build login UI and responsive design",
            "file_scope": ["src/ui/", "src/components/"],
            "estimated_tokens": 10000,
            "estimated_time": 400,
        },
    ]

    assignments = assign_turtles_to_slices(test_subtasks)
    estimated_time, turtle_groups = estimate_parallel_time(assignments, test_subtasks)

    print_assignment_report(assignments, test_subtasks)
    print(f"\n⏱️  Estimated parallel execution time: {estimated_time} seconds")
    print(f"   (vs {sum(s.get('estimated_time', 300) for s in test_subtasks)} seconds sequential)")
