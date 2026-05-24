"""
Tools — File I/O, git operations, and test runner for PizzaForge.
"""

import os
import json
import subprocess
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, asdict
import aiofiles


@dataclass
class TestResult:
    """Result from running tests."""
    passed: bool
    stdout: str
    stderr: str
    errors: list[str]


def read_files(
    pizza_dir: str,
    file_patterns: list[str] = None,
    exclude_patterns: list[str] = None,
) -> dict[str, str]:
    """
    Read files from a pizza worktree.

    Args:
        pizza_dir: Root of the pizza directory
        file_patterns: Specific files to read (e.g., ["src/api/", "src/models/"])
        exclude_patterns: Patterns to exclude (e.g., ["*.pyc", "__pycache__"])

    Returns:
        Dict mapping file paths to contents.
    """
    if file_patterns is None:
        file_patterns = ["src/", "lib/", "app/"]

    if exclude_patterns is None:
        exclude_patterns = ["*.pyc", "__pycache__", ".git", "node_modules"]

    files = {}
    pizza_path = Path(pizza_dir)

    for pattern in file_patterns:
        for file_path in pizza_path.glob(f"{pattern}**/*"):
            if file_path.is_file():
                # Skip excluded patterns
                if any(exc in str(file_path) for exc in exclude_patterns):
                    continue

                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        rel_path = str(file_path.relative_to(pizza_path))
                        files[rel_path] = f.read()
                except Exception:
                    # Skip binary or unreadable files
                    pass

    return files


def apply_file_changes(
    pizza_dir: str,
    changes: dict[str, str],
) -> list[str]:
    """
    Apply file changes to a pizza directory.

    Args:
        pizza_dir: Root of the pizza directory
        changes: Dict mapping file paths to new contents

    Returns:
        List of files modified.
    """
    modified_files = []
    pizza_path = Path(pizza_dir)

    for file_path, content in changes.items():
        full_path = pizza_path / file_path

        # Create parent directories
        full_path.parent.mkdir(parents=True, exist_ok=True)

        # Write file
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

        modified_files.append(file_path)

    return modified_files


def git_commit(
    pizza_dir: str,
    message: str,
    author: str = "PizzaForge <pizzaforge@boring.dao>",
) -> str:
    """
    Commit changes to the pizza's git branch.

    Args:
        pizza_dir: Root of the pizza directory
        message: Commit message
        author: Author string (name <email>)

    Returns:
        Commit hash (short)
    """
    try:
        # Stage all changes
        subprocess.run(
            ["git", "add", "."],
            cwd=pizza_dir,
            check=True,
            capture_output=True,
        )

        # Commit
        result = subprocess.run(
            [
                "git", "commit",
                "-m", message,
                "--author", author,
                "--allow-empty",
            ],
            cwd=pizza_dir,
            check=True,
            capture_output=True,
            text=True,
        )

        # Extract commit hash
        output = result.stdout
        hash_line = [line for line in output.split("\n") if "[" in line]
        if hash_line:
            # Extract short hash from "[pizza/branch abc1234] message"
            parts = hash_line[0].split()
            if len(parts) > 1:
                return parts[1].strip("[]")

        return "unknown"

    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Git commit failed: {e.stderr}")


def run_tests(pizza_dir: str, test_cmd: str = "pytest") -> TestResult:
    """
    Run tests in the pizza directory.

    Args:
        pizza_dir: Root of the pizza directory
        test_cmd: Test command (pytest, npm test, etc.)

    Returns:
        TestResult with pass/fail and output.
    """
    try:
        result = subprocess.run(
            test_cmd.split(),
            cwd=pizza_dir,
            capture_output=True,
            text=True,
            timeout=30,
        )

        passed = result.returncode == 0
        errors = []

        if not passed:
            # Extract error lines
            for line in result.stderr.split("\n"):
                if "error" in line.lower() or "failed" in line.lower():
                    errors.append(line)

        return TestResult(
            passed=passed,
            stdout=result.stdout,
            stderr=result.stderr,
            errors=errors,
        )

    except subprocess.TimeoutExpired:
        return TestResult(
            passed=False,
            stdout="",
            stderr="Test timeout (30s)",
            errors=["Test timeout"],
        )
    except Exception as e:
        return TestResult(
            passed=False,
            stdout="",
            stderr=str(e),
            errors=[str(e)],
        )


async def read_file_async(file_path: str) -> str:
    """Read a file asynchronously."""
    async with aiofiles.open(file_path, "r") as f:
        return await f.read()


async def write_file_async(file_path: str, content: str) -> None:
    """Write a file asynchronously."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    async with aiofiles.open(file_path, "w") as f:
        await f.write(content)


def load_json(file_path: str) -> dict:
    """Load JSON from file."""
    with open(file_path, "r") as f:
        return json.load(f)


def save_json(file_path: str, data: dict) -> None:
    """Save dict as JSON to file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)
